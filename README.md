# What Channel Tonight

A small static directory that answers "what channel is the game on tonight?" for the NFL, NBA, NHL, MLB, FBS college football and the NASCAR Cup Series. It has a nightly hub, league pages, and one evergreen page per team. Each game shows its start time (ET), national and local broadcasters, and legal streaming options.

## Build

```bash
pip install -r requirements.txt
python build.py            # fetch ESPN public scoreboard JSON + rebuild dist/
python build.py --offline  # rebuild from the last snapshot only
```

Safety rules:
- Each league and day request falls back to the last good cached copy in `data/cache/`.
- The site builds into `.tmp_dist/` and only replaces `dist/` when validation passes: every NFL/NBA/NHL/MLB team page exists, no page is thin, and no `None` values leak into a page.
- If the API is completely down and there's no cache, the build aborts and `dist/` is left untouched.

## Tonight page (/tonight/)

`tonight.py` + `templates/tonight.html` + `static/tonight.js`. Server-built HTML lists every game today (ET) for NFL, college football, NBA, men's college basketball (Top 25 or national TV), NHL, MLB, MLS, Premier League, Champions League and NASCAR, with Yesterday/Tomorrow tabs. The "My services" filter (saved in localStorage) uses the conservative channel map in `tonight.py`: "y" only for national channels a service carries nationwide; local, regional, unknown or market-dependent channels show as "Check your provider". Live/Final tags and unofficial scores are fetched in the browser from ESPN's public scoreboard JSON (it sends `Access-Control-Allow-Origin: *`) every 90 seconds while the tab is visible. The 2:20 AM ET cron rebuild rolls the page to the new day.

## Configure

| File | What it holds |
|---|---|
| `config.yaml` | `SITE_NAME`, `SITE_URL`, `GOATCOUNTER_CODE` (analytics slot), leagues, and the date window |
| `affiliates.yaml` | Streaming service → URL. `/go/<service>/` redirects here, so put real affiliate links in this file. |
| `networks.yaml` | Broadcaster name → type (broadcast, cable, regional, OTA, team app) and the legal services that carry it |
| `leagues_notes.yaml` | In-market vs. out-of-market explainer for each league |
| `featured.yaml` | The "Popular" links, title overrides, and extra notes for featured teams |
| `content/guides/*.md` | Markdown guides with YAML front matter, built to `/guides/<slug>/` |

You can also set `SITE_URL` and `GOATCOUNTER_CODE` as GitHub repo variables. The workflow passes them to the build.

## Search engine pings (IndexNow)

After each deploy, the workflow runs `python indexnow.py --wait`. It submits new or changed pages (compared by content hash, ignoring build timestamps) to IndexNow, which is used by Bing, Yandex and others. The key lives in `config.yaml` (`INDEXNOW_KEY`), and the build publishes it as `/<key>.txt`. See [INDEXNOW.md](INDEXNOW.md). To submit by hand: `python indexnow.py --urls <url>` or `python indexnow.py --all`.

## Click tracking

Every affiliate link points at `/go/<service>/` with `rel="sponsored nofollow"`. These are noindex redirect pages. When GoatCounter is enabled they count the visit and then redirect, so each `/go/...` path shows up as a click count.

## Deploy

`.github/workflows/build.yml` runs at 10:00 and 21:00 UTC, on every push to `main`, and on manual dispatch. It builds the site and force-pushes `dist/` to the `gh-pages` branch, which GitHub Pages serves. If the build fails, nothing is pushed and the live site stays on the last good build.

Data source: ESPN's public (undocumented) scoreboard API. Listings can change, so the site tells readers to confirm with their provider. Only legal, licensed services are listed.
