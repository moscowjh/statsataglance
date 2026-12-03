"""ESPN public-API client, parameterised by league slug.

Exists so that no site script builds an ESPN URL by hand. The rule matters
because ESPN mirrors the same paths on more than one host and *either* can
fail host-wide: `site.api.espn.com` 403'd for ~4 hours on 2026-08-05 while
`site.web.api.espn.com` served fine, and a spike script that had hardcoded
the dead host produced a false negative that day.

── Host failover (2026-12-03) ──────────────────────────────────────────────

`ESPN_ORIGIN` is a comma-separated, priority-ordered list of origins. The
default is `site.web.api` then `site.api`. A single value still means "no
failover", so pointing it at one host or at the espn-proxy Worker
(`workers/espn-proxy/README.md`) works exactly as before. The env var keeps
the SAME name `sites/wnba/fetch_data.py` reads, so one variable switches every
caller. Plan and reasoning: `statsataglance-docs/espn-failover-plan-2026-12-03.md`
and the backlog entry *ESPN host failover*.

The four rules, all load-bearing:

  1. Sticky per run. Once a host is given up on, every later request in this
     process starts at the next one. A full rebuild is hundreds of calls, and
     re-testing a dead host through the retry backoff on each would take
     hours. The next run starts at the primary again, which is how a
     recovered host gets picked back up.
  2. A 403, or a transient error that survives every retry, moves to the next
     host. A 404 or 400 does NOT: that is about the resource, not the host,
     and is raised to the caller as an `urllib.error.HTTPError`.
  3. Loud. A `FAILOVER:` line when it happens, and `report_failover()` at the
     end of the run prints a summary and, under GitHub Actions, a `::warning::`
     annotation plus a line in the run summary. Quietly riding the backup for
     weeks would hide a dead primary, which is the 2026-08-05 lesson.
  4. Every host failed raises `EspnUnavailable`. Callers turn that into a
     non-zero exit, so nothing is built or deployed.

Both hosts sit behind the same Akamai front, so this is partial insurance,
not redundancy.

Drill: `ESPN_FAILOVER_DRILL=primary` makes the first origin answer 403
without touching the network; `=all` does that for every origin. It is the
"Run workflow" drill in `ivy.yml`, so the real failover path can be
exercised on demand.

Known league slugs: "wnba", "womens-college-basketball", "fiba".

⚠️ `fiba` is thinner than it looks — see `docs/data-sources.md`. As of
2026-08-31 it carries the current women's World Cup and NOTHING else (no
completed games at all across 2023–2025), and at least one team record is
wrong upstream: Mali is served with `abbreviation: "KOR"`, South Korea's
code. **Join ESPN teams on name, never on abbreviation.**
"""

import json
import os
import random
import socket
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

_DEFAULT_ORIGINS = "https://site.web.api.espn.com,https://site.api.espn.com"

ESPN_ORIGINS = [o.strip().rstrip("/") for o in
                os.environ.get("ESPN_ORIGIN", _DEFAULT_ORIGINS).split(",")
                if o.strip()]
#: The primary origin. Kept for callers that only record or display it.
ESPN_ORIGIN = ESPN_ORIGINS[0]

_BASE = "/apis/site/v2/sports/basketball"

# ESPN 403s some default clients. A browser UA is load-bearing on the FIBA
# host in particular, the same lesson the FIBA adapter records.
_UA = "Mozilla/5.0 (compatible; statsataglance/1.0)"

# Transient-failure policy, moved here from sites/wnba/fetch_data.py so every
# caller gets it. ~60s of wall clock per host covers ESPN's short blips:
#   attempt:  0 ---2s--- 1 ---4s--- 2 ---8s--- 3 ---16s--- 4 ---30s--- 5
# Jittered to 50–100% of nominal so parallel requests don't retry in lockstep.
MAX_ATTEMPTS = 6
BASE_BACKOFF = 2.0
MAX_BACKOFF = 30.0
RETRY_STATUS = {429, 500, 502, 503, 504, 520, 521, 522, 523, 524}
# Statuses that say "this host will not serve us": skip straight to the next.
HOST_REFUSED = {403}


class EspnUnavailable(RuntimeError):
    """Every configured ESPN origin failed for this run."""


# ── Per-run failover state ──────────────────────────────────────────────────
_lock = threading.Lock()
_active = 0                 # index into ESPN_ORIGINS; only ever moves forward
_failovers = []             # (utc time, from origin, reason)
_served = {}                # origin -> successful responses


def _drill_refuses(i):
    drill = os.environ.get("ESPN_FAILOVER_DRILL", "").strip().lower()
    return (drill == "primary" and i == 0) or drill == "all"


def _give_up_on(i, reason):
    global _active
    with _lock:
        if _active != i:            # another thread already moved past it
            return
        _active = i + 1
        when = time.strftime("%H:%M:%S", time.gmtime())
        _failovers.append((when, ESPN_ORIGINS[i], reason))
    nxt = (ESPN_ORIGINS[i + 1] if i + 1 < len(ESPN_ORIGINS)
           else "nothing left to try")
    print(f"FAILOVER: {_host(ESPN_ORIGINS[i])} {reason}; "
          f"rest of this run uses {_host(nxt)}", file=sys.stderr, flush=True)


def _host(origin):
    return urllib.parse.urlsplit(origin).netloc or origin


def _backoff(attempt):
    nominal = min(BASE_BACKOFF * (2 ** attempt), MAX_BACKOFF)
    return nominal * (0.5 + random.random() / 2)


def _fetch_once(url, timeout):
    req = urllib.request.Request(url, headers={"User-Agent": _UA})
    proxy_key = os.environ.get("ESPN_PROXY_KEY")
    if proxy_key:           # the espn-proxy Worker's shared secret
        req.add_header("X-Proxy-Key", proxy_key)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def _try_origin(i, path, timeout):
    """GET from one origin with the transient-retry policy.

    Returns the payload, or a reason string if this host should be given up
    on. Raises HTTPError for statuses that are about the resource (404, 400).
    """
    origin = ESPN_ORIGINS[i]
    if _drill_refuses(i):
        return "HTTP 403 (drill)"
    label = path.split("?")[0].rsplit("/", 1)[-1]
    for attempt in range(MAX_ATTEMPTS):
        try:
            payload = _fetch_once(origin + path, timeout)
            with _lock:
                _served[origin] = _served.get(origin, 0) + 1
            return payload
        except urllib.error.HTTPError as e:
            if e.code in HOST_REFUSED:
                return f"HTTP {e.code}"
            if e.code not in RETRY_STATUS:
                raise                   # 404 and friends: a real error
            reason = f"HTTP {e.code}"
        except (urllib.error.URLError, socket.timeout, TimeoutError,
                ConnectionError, ValueError) as e:
            # ValueError covers a truncated/HTML body json can't parse.
            reason = type(e).__name__
        if attempt == MAX_ATTEMPTS - 1:
            return f"{reason} after {MAX_ATTEMPTS} attempts"
        if _active > i:                 # another thread already gave up here
            return reason
        delay = _backoff(attempt)
        print(f"RETRY: {label} on {_host(origin)} {reason}, attempt "
              f"{attempt + 1}/{MAX_ATTEMPTS}, sleeping {delay:.1f}s",
              file=sys.stderr, flush=True)
        time.sleep(delay)


def get(path, params=None, timeout=25):
    """GET JSON for an ESPN path (starting with "/apis/..."), with retries and
    sticky host failover. Raises EspnUnavailable when every origin has failed,
    and urllib.error.HTTPError for 404/400-type answers."""
    if params:
        path = f"{path}{'&' if '?' in path else '?'}{urllib.parse.urlencode(params)}"
    while True:
        i = _active
        if i >= len(ESPN_ORIGINS):
            raise EspnUnavailable(
                "every ESPN origin failed this run: "
                + ", ".join(_host(o) for o in ESPN_ORIGINS))
        result = _try_origin(i, path, timeout)
        if not isinstance(result, str):
            return result
        _give_up_on(i, result)


def fetch_json(url, timeout=25):
    """Fetch a full ESPN URL. A URL on any configured origin is routed through
    `get()`, so it gets retries and failover; anything else (e.g. the FIBA
    host) is fetched once, as before."""
    for origin in ESPN_ORIGINS:
        if url.startswith(origin + "/"):
            return get(url[len(origin):], timeout=timeout)
    return _fetch_once(url, timeout)


def failover_state():
    """What happened this run, for metadata files and summaries."""
    with _lock:
        active = (ESPN_ORIGINS[_active] if _active < len(ESPN_ORIGINS)
                  else None)
        return {"origins": list(ESPN_ORIGINS), "active": active,
                "failovers": [{"at_utc": t, "origin": o, "reason": r}
                              for t, o, r in _failovers],
                "served": dict(_served)}


def report_failover():
    """Print the end-of-run summary. Under GitHub Actions a failover also
    becomes a ::warning:: on the run page and a line in the run summary, so
    it is visible from a phone without opening the logs. Returns True if any
    failover happened."""
    st = failover_state()
    served = ", ".join(f"{_host(o)} {n}" for o, n in st["served"].items()) \
        or "none"
    if not st["failovers"]:
        print(f"ESPN: no failover; responses served by {served}")
        return False
    lines = [f"{_host(f['origin'])} given up at {f['at_utc']} UTC "
             f"({f['reason']})" for f in st["failovers"]]
    msg = ("ESPN host failover this run: " + "; ".join(lines)
           + f". Responses served: {served}.")
    print("=" * 72 + f"\n{msg}\n" + "=" * 72)
    if os.environ.get("GITHUB_ACTIONS") == "true":
        print(f"::warning title=ESPN host failover::{msg}")
        summary = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary:
            with open(summary, "a") as fh:
                fh.write(f"### ⚠️ ESPN host failover\n\n{msg}\n\n")
    return True


# ── Path builders ───────────────────────────────────────────────────────────
# Callers pass these to get(). The *_url forms below exist for callers that
# still hold full URLs (fetch_json routes them through failover anyway).

def scoreboard_path(league, dates=None):
    """`dates` is ESPN's own format: "YYYYMMDD" or "YYYYMMDD-YYYYMMDD"."""
    path = f"{_BASE}/{league}/scoreboard"
    return f"{path}?dates={dates}" if dates else path


def summary_path(league, event_id):
    return f"{_BASE}/{league}/summary?event={event_id}"


def team_path(league, team_id):
    return f"{_BASE}/{league}/teams/{team_id}"


def schedule_path(league, team_id, season):
    return f"{_BASE}/{league}/teams/{team_id}/schedule?season={season}"


def roster_path(league, team_id):
    return f"{_BASE}/{league}/teams/{team_id}/roster"


def scoreboard_url(league, dates=None):
    return ESPN_ORIGIN + scoreboard_path(league, dates)


def summary_url(league, event_id):
    return ESPN_ORIGIN + summary_path(league, event_id)


def parse_scoreboard(payload):
    """Scoreboard JSON -> one flat dict per game.

    `completed` is the only trustworthy signal that the scores are final;
    a scheduled game carries score 0 for both sides, which is a real number
    and would otherwise read as a 0-0 result.
    """
    out = []
    for ev in payload.get("events") or []:
        comps = ev.get("competitions") or [{}]
        status = (ev.get("status") or {}).get("type") or {}
        teams = []
        for c in comps[0].get("competitors") or []:
            t = c.get("team") or {}
            teams.append({
                "name": t.get("displayName"),
                # Kept for display/debugging only. NOT a join key — see the
                # Mali/KOR note in the module docstring.
                "abbreviation": t.get("abbreviation"),
                "score": _int(c.get("score")),
                "home_away": c.get("homeAway"),
            })
        out.append({
            "event_id": ev.get("id"),
            "date_utc": ev.get("date"),
            "name": ev.get("name"),
            "completed": bool(status.get("completed")),
            "state": status.get("state"),
            "teams": teams,
        })
    return out


def _int(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None
