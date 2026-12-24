# Stats at a Glance

A small toolkit for publishing fast, static sports-stats sites. Each site is a set of
plain HTML pages, rebuilt on a schedule from public data. There's no database, no
server, no JavaScript framework and no ads. Built to be checked on a phone, courtside.

**Where it stands.** An early, working toolkit: it runs the three sites below today,
but adding a new one still means reading the code. Making it a framework that anyone
can fork to publish a site for their own league is the goal.

## Sites

| Site | What it covers | Status |
|---|---|---|
| [wnba.statsataglance.com](https://wnba.statsataglance.com) | WNBA: games and box scores, standings, leaders, efficiency, team and player pages | Live. Offseason; daily builds resume with the 2027 season |
| [wwc.statsataglance.com](https://wwc.statsataglance.com) | 2026 FIBA Women's Basketball World Cup (Berlin, Sept 4–13), with links from players' pages to their WNBA pages | Tournament complete; kept as a record |
| [ivyofftheglass.com](https://ivyofftheglass.com) | Ivy off the Glass, Ivy League women's and men's basketball: a game program for every game, box scores, schedules and team pages | New for the 2026–27 season |

## What it does

Every site runs through the same five steps:

1. **Fetch.** Per-source adapters pull from public feeds: ESPN's API (WNBA, NCAA
   women's) and FIBA game pages.
2. **Compute.** Python (pandas) turns box scores into standings, leaders, Four Factors,
   per-game and season totals.
3. **Render.** Pages are baked to static HTML with shared page chrome and SEO
   (sitemaps, metadata). Each page is self-contained, with inline CSS and plain JS.
4. **Validate.** Each site checks its own output. For example, the WNBA leader boards
   are compared with stats.wnba.com every day.
5. **Publish.** GitHub Actions builds and deploys each site to its own Cloudflare
   Worker. Sites are independent, so one failing build can't block another.

The WNBA site can also post a daily stat to Bluesky. It only posts after its
validation passes.

## Principles

- **Speed is the product.** Every change is weighed against load time.
- **Plain-text look.** Monospace font, dark background, sticky columns, swipe to
  scroll. Inspired by [plaintextsports.com](https://plaintextsports.com).
- **Sites share building blocks, not a template.** Each site keeps only the page
  types it needs.

## Repo layout

    core/      shared library (`sag`): data adapters, page chrome, SEO
    sites/     one directory per site: config, fetch, build, validate, deploy
      wnba/
      wwc/
      ivy/
    workers/   shared Cloudflare infrastructure (scheduling, analytics, proxy)
    docs/      engineering docs: build internals, data-source capabilities

## Adding a site

Create `sites/<name>/` with a `config.py` (a `LeagueConfig`), fetch and build scripts,
a `wrangler.toml`, and a workflow in `.github/workflows/`. Put shared logic in
`core/`. After any `core/` change, run `sites/wnba/golden_check.py` to confirm the
existing sites still build byte-for-byte the same.

## License

The code is licensed under Apache 2.0 (see `LICENSE`). Each site's own content is not
covered: its `public/`, `reference/` and `data/` folders (built pages, icons and images,
editorial text, and data files). Stats are facts and nobody owns them; the data comes
from ESPN and FIBA under their own terms. Forks are welcome; please publish under your
own name, not Stats at a Glance or statsataglance.com.

Sports statistics aren't copyrightable under US law (*NBA v. Motorola*, 2nd Cir. 1997).
