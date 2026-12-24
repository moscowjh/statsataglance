"""Ivy League basketball site configuration: women's, and men's in preview.

ONE SITE, TWO SIDES (added 2026-12-09). Every script in sites/ivy/ builds one
side per run, chosen by the IVY_GENDER environment variable:

    IVY_GENDER unset or "women"   the live women's site, at the root (/)
    IVY_GENDER="men"              the men's side, under /men/

The women's side is the default and its output is byte-for-byte what it was
before men's existed: every value below that differs by side is chosen so
that the women's value is the old literal. The men's side keeps its fetched
data in sites/ivy/data/men/ and its editorial files in reference/men/, so the
two can never read each other's files. Both build into the same public/
directory; the women's build clears public/ first, so it must run BEFORE the
men's build.

MEN'S IS LIVE (joint launch with the redesign, 2026-12-17): ivy.yml builds
both sides on every run, MEN_PUBLIC is True, the men's build writes its own
sitemap at /men/sitemap.xml (listed in the women's robots.txt), and the
Women's | Men's switch shows on both sides.

The third LeagueConfig and the first NCAAW consumer of `core/`. Like WWC it
diverges from the shared tokens on exactly one: `--accent`.

Accent — ivy green, #5FC98E. Not WNBA amber (#f5a623), not WWC cyan
(#35D0FF). The league is named for the plant, so the colour is the one piece of
identity no school owns: every member has its own colours (Columbia blue,
Princeton orange, Harvard crimson, Yale blue, Dartmouth green, Brown brown,
Cornell red, Penn red-and-blue), and picking any of them would read as taking a
side on a site meant for all eight. This green is light enough to hold
contrast on the shared near-black ground (~9:1 against #0f0f0f), and it sits
far enough from Dartmouth's forest green (#005730) that nobody mistakes it for
a school colour. Because the accent is green, this site does NOT colour wins
green / losses red — wins are carried by weight, losses by --muted — so the
accent never has to mean two things.
"""

import os
from pathlib import Path

from sag.config import LeagueConfig

GENDER = os.environ.get("IVY_GENDER", "").strip().lower() or "women"
if GENDER not in ("women", "men"):
    raise SystemExit(f"IVY_GENDER must be 'women' or 'men', not {GENDER!r}")
MEN = GENDER == "men"

_SITE_DIR = Path(__file__).resolve().parent

IVY = LeagueConfig(
    slug="ivy",
    # The ESPN season key for 2026-27 is "2027"; the display label is separate.
    season="2027",
    site_dir=_SITE_DIR,
    display_name="Ivy MBB" if MEN else "Ivy WBB",
    # The main address since 2026-12-24: ivy-hoops.statsataglance.com 301s
    # here (path and query kept) via a Redirect Rule in the statsataglance.com
    # zone. Canonicals, sitemaps and share links all follow this value.
    base_url="https://ivyofftheglass.com",
    cf_analytics_token=None,
    jersey_prefix="#",
    accent="#5FC98E",
    # Men's data lives in its own directory so neither side can read the
    # other's box scores (the ESPN event ids never collide, but schedules
    # and rosters are keyed by team id, which both sides share).
    data_dir_override=(_SITE_DIR / "data" / "men") if MEN else None,
)

#: LAUNCH SWITCH. True = public: allow-all robots.txt with a Sitemap line,
#: sitemap.xml, no noindex, no "prototype" tag. False = private preview (all
#: crawlers blocked, every page noindex). Public since the Ivy soft launch;
#: the other half of launch was deleting the Cloudflare Access app.
#: Men's has its own switch, on since the men's launch (2026-12-17). While
#: False every men's page is noindex and the men's build writes no sitemap.
MEN_PUBLIC = True
PUBLIC = MEN_PUBLIC if MEN else True

#: STAGING (added 2026-12-09). IVY_STAGING=1 is set by ivy.yml only when
#: "Run workflow" is pressed with target "staging", which deploys to the
#: private ivy-hoops-staging Worker (wrangler.staging.toml), never to the
#: live site. A staging build is never indexable (robots Disallow, every page
#: noindex) and shows the Women's | Men's switch on both sides, as the joint
#: launch will. Unset, nothing here changes: production output is unchanged.
STAGING = os.environ.get("IVY_STAGING", "").strip() == "1"
if STAGING:
    PUBLIC = False

#: REDESIGN (added 2026-12-10): the newspaper look, now Ivy off the Glass (report_style.py:
#: #: cream paper, green Baskerville nameplate, pill Women's | Men's switch,
#: four factors in the box score). Staging only until the joint launch,
#: live since 2026-12-17.
REDESIGN = True

#: NAMEPLATE (Jason, 2026-12-20): "crest" is the launch nameplate, with the
#: backboard engraving in a ring between Ivy and Glass. "plain" is the italic
#: nameplate alone, kept in reserve; switching back is this one line.
NAMEPLATE = "crest"

#: The brand, in titles, og:site_name and the nameplate's label.
BRAND = "Ivy off the Glass"

#: Where this side lives on the site: "" for women's (the root), "/men".
URL_PREFIX = "/men" if MEN else ""

#: The Women's | Men's switch in the masthead, on both sides since the joint
#: launch (2026-12-17).
GENDER_SWITCH = True

#: Editorial Markdown (see build_ivy_pages.py): reference/ for women's,
#: reference/men/ for men's.
REFERENCE_DIR = _SITE_DIR / "reference" / "men" if MEN else _SITE_DIR / "reference"

#: Words that differ by side. Curly apostrophes, as the pages print them.
GENDER_WORD = "Men’s" if MEN else "Women’s"          # "Ivy League Women’s Basketball"
GENDER_WORD_LC = "men’s" if MEN else "women’s"       # "women’s basketball"
SHORT_TAG = "MBB" if MEN else "WBB"                   # "This Week in Ivy WBB"
PRONOUN = "he" if MEN else "she"                      # "five and she’s out"

#: Regulation periods: NCAA women play four 10-minute quarters, men two
#: 20-minute halves. Line-score columns past this are overtimes.
REG_PERIODS = 2 if MEN else 4

#: ESPN league slug and the Ivy League's ESPN conference group id.
ESPN_LEAGUE = "mens-college-basketball" if MEN else "womens-college-basketball"
#: The same id on both sides (ESPN numbers conferences once for all of
#: college basketball); the men's fetch checks it against each team.
IVY_GROUP_ID = "12"
#: ESPN's Division I parent group. Non-D-I opponents carry parent "52".
D1_PARENT_GROUP = "50"

SEASON_LABEL = "2026–27"
#: Previous ESPN season key, fetched for Ivy teams only, for head-to-head.
PREV_SEASON = "2026"

#: The eight members, keyed by ESPN team id (verified 2026-11-10 against
#: /teams/{id}: every one carries groups.id == "12"). ESPN numbers a school
#: once across sports, so the men's side uses the same ids; fetch_data.py
#: checks each men's team's conference group on every men's run.
IVY_TEAMS = {
    "225": "Brown",
    "171": "Columbia",
    "172": "Cornell",
    "159": "Dartmouth",
    "108": "Harvard",
    "219": "Penn",
    "163": "Princeton",
    "43": "Yale",
}

#: Display timezone. Every Ivy campus is on Eastern time.
TZ = "America/New_York"

#: Display-name overrides for opponents whose ESPN short name is ambiguous.
#: 2598 is ESPN's "Saint Francis Red Wolves" — Saint Francis University in
#: Loretto, Pa., which moved to Division III for 2026-27 (Jason, from the
#: school's athletics site, 2026-11-11). Not St. Francis Brooklyn.
SHORT_NAME_OVERRIDES = {
    "2598": "Saint Francis (Pa.)",
}
