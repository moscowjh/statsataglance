#!/usr/bin/env python3
"""fetch_data.py — pull everything the Ivy site needs from ESPN.

One side per run: women's by default (ESPN NCAAW), men's with IVY_GENDER=men
(ESPN men's college basketball). See config.py. Writes raw ESPN JSON under
`sites/ivy/data/` (women's) or `sites/ivy/data/men/` (men's), both gitignored
by the repo-wide `sites/*/data/` rule. The build script reads only these files,
so a build never touches the network.

What is fetched, and why each piece:

    teams/{id}                  every Ivy team AND every opponent: colours,
                                conference group (D-I vs not), record
    teams/{id}/schedule         every Ivy team (this season + last, for
                                head-to-head) and every opponent (this season,
                                for records and recent form)
    teams/{id}/roster           every team in the program: number, position,
                                class, height, hometown
    summary?event=              every COMPLETED game of every team above —
                                the box scores that season averages, tale of
                                the tape and the Ivy box-score pages are
                                computed from. Cached on disk forever: a final
                                box score does not change.

URL rule (docs/data-sources.md): nothing here builds an ESPN URL. Every
request goes through `sag.adapters.espn.get()`, which owns the host list,
retries and failover (`ESPN_ORIGIN`).

Fail loud (2026-12-03, statsataglance-docs/espn-failover-plan-2026-12-03.md).
Before this, every error was swallowed and the script always exited 0, so a
full ESPN outage would have deployed a site with no teams. Now data is split:

    REQUIRED     each Ivy team's info, roster and this-season schedule, and
                 the box score of every completed game on an Ivy schedule.
                 Any of these missing -> exit 1, so the workflow never
                 reaches the deploy step and yesterday's site stays up.
    BEST-EFFORT  opponents' info, rosters and schedules, last season's Ivy
                 schedules, and box scores of opponent-only games. Failures
                 are listed at the end; one bad non-conference opponent must
                 not keep the whole site stale.

`ALLOW_PARTIAL=1` (the "allow_partial" box on Run workflow) downgrades a
required failure to a warning, for the day a gap beats not shipping.

Men's only: each Ivy team's info must name the Ivy League's ESPN group
(IVY_GROUP_ID), or the run fails. The ids were verified for women's in
November; this keeps a wrong men's id from building a page for the wrong
school. Women's skips the check, so its behaviour is unchanged.

Usage:
    .venv/bin/python sites/ivy/fetch_data.py
    IVY_GENDER=men .venv/bin/python sites/ivy/fetch_data.py
"""

import json
import os
import sys
import time
import urllib.error
from concurrent.futures import ThreadPoolExecutor

from sag.adapters import espn

from config import (ESPN_LEAGUE, GENDER, IVY, IVY_GROUP_ID, IVY_TEAMS, MEN,
                    PREV_SEASON)

RAW = IVY.data_dir / "raw"
DIRS = {k: RAW / k for k in ("teams", "schedules", "rosters", "summaries")}

# What failed, by tier. Appended from worker threads (list.append is atomic).
FAILED = {"required": [], "best_effort": []}


def get(path, what, required):
    """One ESPN read. Returns the payload, or None after recording why."""
    try:
        return espn.get(path)
    except urllib.error.HTTPError as e:
        why = f"HTTP {e.code}"
    except espn.EspnUnavailable:
        why = "all ESPN hosts failed"
    except Exception as e:  # noqa: BLE001 — recorded, and fatal if required
        why = f"{type(e).__name__}: {e}"
    FAILED["required" if required else "best_effort"].append(f"{what}: {why}")
    sys.stderr.write(f"  ! {what}: {why}\n")
    return None


def save(path, payload):
    path.write_text(json.dumps(payload))


def pmap(fn, items, workers=8):
    with ThreadPoolExecutor(workers) as ex:
        return list(ex.map(fn, items))


def completed_ids(schedule):
    out = []
    for ev in (schedule or {}).get("events") or []:
        comp = (ev.get("competitions") or [{}])[0]
        st = ((comp.get("status") or {}).get("type") or {})
        if st.get("completed"):
            out.append(ev["id"])
    return out


def main():
    for d in DIRS.values():
        d.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    print(f"side: {GENDER} ({ESPN_LEAGUE}) → {IVY.data_dir}")

    # 1. Ivy schedules, both seasons.
    ivy_ids = list(IVY_TEAMS)
    sched = {}

    def fetch_sched(args):
        tid, season = args
        required = tid in IVY_TEAMS and season == IVY.season
        payload = get(espn.schedule_path(ESPN_LEAGUE, tid, season),
                      f"schedule {tid} {season}", required)
        if payload is not None:
            save(DIRS["schedules"] / f"{tid}_{season}.json", payload)
        return (tid, season), payload

    for key, payload in pmap(fetch_sched, [(t, s) for t in ivy_ids
                                           for s in (IVY.season, PREV_SEASON)]):
        sched[key] = payload
    print(f"ivy schedules: {len(sched)}")

    # 2. Opponents seen this season.
    teams = set(ivy_ids)
    for t in ivy_ids:
        for ev in (sched.get((t, IVY.season)) or {}).get("events") or []:
            for c in ev["competitions"][0]["competitors"]:
                teams.add(c["team"]["id"])
    opps = sorted(teams - set(ivy_ids))
    print(f"opponents: {len(opps)}")

    for key, payload in pmap(fetch_sched, [(t, IVY.season) for t in opps]):
        sched[key] = payload

    # 3. Team info + rosters for everyone.
    def fetch_team(tid):
        required = tid in IVY_TEAMS
        info = get(espn.team_path(ESPN_LEAGUE, tid), f"team {tid}", required)
        if info is not None and MEN and required:
            t = info.get("team") or {}
            grp = (t.get("groups") or {}).get("id")
            print(f"  men's {IVY_TEAMS[tid]}: id {tid} = {t.get('displayName')!r}, "
                  f"group {grp}")
            if grp != IVY_GROUP_ID or IVY_TEAMS[tid] not in (t.get("displayName") or ""):
                FAILED["required"].append(
                    f"team {tid}: expected {IVY_TEAMS[tid]} in Ivy group "
                    f"{IVY_GROUP_ID}, ESPN says {t.get('displayName')!r} in group {grp}")
        if info is not None:
            save(DIRS["teams"] / f"{tid}.json", info)
        roster = get(espn.roster_path(ESPN_LEAGUE, tid), f"roster {tid}",
                     required)
        if roster is not None:
            save(DIRS["rosters"] / f"{tid}.json", roster)
        return tid, info is not None, roster is not None

    res = pmap(fetch_team, sorted(teams))
    print(f"teams: {sum(r[1] for r in res)}/{len(res)} info, "
          f"{sum(r[2] for r in res)}/{len(res)} rosters")

    # 4. Summaries for every completed game of every team (this season), and
    #    for every Ivy game of either season that has not been cached.
    want, ivy_games = set(), set()
    for (tid, season), payload in sched.items():
        if season == IVY.season:
            ids = completed_ids(payload)
            want.update(ids)
            if tid in IVY_TEAMS:
                ivy_games.update(ids)
    todo = [e for e in sorted(want)
            if not (DIRS["summaries"] / f"{e}.json").exists()]

    def fetch_summary(eid):
        payload = get(espn.summary_path(ESPN_LEAGUE, eid), f"summary {eid}",
                      eid in ivy_games)
        if payload is None:
            return eid, False
        # Only cache a summary the feed itself calls final; anything else is
        # re-fetched next run.
        st = (((payload.get("header") or {}).get("competitions") or [{}])[0]
              .get("status") or {}).get("type") or {}
        if st.get("completed"):
            # Drop the heavy parts the build never reads.
            for k in ("plays", "news", "videos", "winprobability",
                      "pickcenter", "odds", "againstTheSpread", "ticketsInfo"):
                payload.pop(k, None)
            save(DIRS["summaries"] / f"{eid}.json", payload)
        return eid, True

    res = pmap(fetch_summary, todo)
    print(f"summaries: {len(want)} completed games, {len(todo)} fetched, "
          f"{sum(1 for r in res if not r[1])} failed")

    # A required Ivy file can also be missing because its fetch never ran
    # (e.g. an Ivy schedule failed, so its games were never discovered).
    reported = {f.split(":")[0] for f in FAILED["required"]}
    for tid in IVY_TEAMS:
        for d, name, label in (
                ("teams", f"{tid}.json", f"team {tid}"),
                ("rosters", f"{tid}.json", f"roster {tid}"),
                ("schedules", f"{tid}_{IVY.season}.json",
                 f"schedule {tid} {IVY.season}")):
            if label not in reported and not (DIRS[d] / name).exists():
                FAILED["required"].append(f"{label}: no file written")

    state = espn.failover_state()
    save(IVY.data_dir / "fetch_meta.json", {
        "fetched_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "origin": state["active"],      # None: every host failed
        "failovers": state["failovers"],
        "teams": len(teams),
        "best_effort_failures": len(FAILED["best_effort"]),
    })
    print(f"done in {time.time() - t0:.0f}s")
    espn.report_failover()
    return finish(all_hosts_failed=state["active"] is None)


def finish(all_hosts_failed=False):
    """Exit status: 1 if required data is missing, unless ALLOW_PARTIAL=1.
    ALLOW_PARTIAL is for a gap, not an outage: if every ESPN host failed
    there is nothing worth deploying, so it does not override that."""
    req, opt = FAILED["required"], FAILED["best_effort"]
    if opt:
        print(f"\nbest-effort failures ({len(opt)}, not fatal):")
        for f in opt:
            print(f"  - {f}")
    if not req:
        return 0
    print(f"\nREQUIRED data missing ({len(req)}):")
    for f in sorted(set(req)):
        print(f"  - {f}")
    if os.environ.get("ALLOW_PARTIAL") == "1" and not all_hosts_failed:
        print("::warning title=Ivy fetch incomplete::ALLOW_PARTIAL=1, "
              f"building anyway with {len(set(req))} required item(s) missing")
        return 0
    why = ("every ESPN host failed" if all_hosts_failed
           else f"{len(set(req))} required item(s) missing")
    print(f"::error title=Ivy fetch incomplete::{why}; not building, "
          "the live site is unchanged")
    return 1


if __name__ == "__main__":
    sys.exit(main())
