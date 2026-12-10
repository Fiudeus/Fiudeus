# Running and editing the profile

The profile has four terminal windows: home, fastfetch, toolbox and achievements. The toolbox uses Unicode outline panels and lists 27 technologies across seven categories. Native GitHub pins and the contribution graph display projects and activity.

A centered row of Telegram, Discord and VK contact badges separates home from fastfetch. Eight terminal block samples of the banner colors separate fastfetch from toolbox. A row of Kaggle and Codeforces badges precedes achievements. GitHub scales the window images and displays the separators at their native size.

Every README row uses the same paragraph wrapper. GitHub's bottom paragraph margins give each separator equal space above and below.

## Local use

Python 3.11+ is required. From the repository root on Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m scripts.generate
.\.venv\Scripts\python.exe -m scripts.validate
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe -m http.server 8000 --bind 127.0.0.1
```

Open [the preview](http://127.0.0.1:8000/previews/index.html), or open `previews/index.html` directly. Ctrl+C stops the local server. On Linux/macOS use `python3 -m venv .venv` and `.venv/bin/python`.

Default generation reads the frozen pair `data/github.json` (public statistics) and `data/release.json` (Moscow date and selected theme). The wall clock is used only for an explicit refresh. Explicit refresh:

```powershell
.\.venv\Scripts\python.exe -m scripts.generate --refresh
```

Optional `GH_TOKEN` or `GITHUB_TOKEN` raises API limits and enables verified GraphQL commit contributions. Never put credentials in TOML or Git. Missing optional metrics display `n/a` or `unavailable`; they are not replaced with fabricated zeroes. Native TLS certificate and hostname verification stay enabled. Actions supplies its built-in token automatically.

Other useful modes:

```powershell
.\.venv\Scripts\python.exe -m scripts.generate --static --out .local/static-preview
.\.venv\Scripts\python.exe -m scripts.generate --out .local/another-preview
.\.venv\Scripts\python.exe -m scripts.generate --config config.toml --snapshot data/github.json --out .local/another-preview
```

## Themes and calendar rotation

The cycle starts on **2026-12-10** in **Europe/Moscow**. In order, the four days display
`classic-dark`, `classic-light`, `aperture-dark`, and `aperture-light`. The next day
starts again at Classic Dark. The generator indexes `rotation.order` by the calendar
day difference from `rotation.epoch` modulo its length. Reruns, skipped runs, and
dates before the epoch all use this same calculation.

```powershell
python -m scripts.generate --date 2026-12-13 --out .local/dated
python -m scripts.generate --theme aperture-dark --out .local/forced
python -m scripts.generate --snapshot .local/dated/data/github.json --release .local/dated/data/release.json --out .local/replay
```

Open the output directory's `previews/index.html`. Choose a theme, **Compare all themes**,
or a Moscow calendar date. Layout, motion and toolbox style can be selected independently.
The comparison page displays all three toolbox styles. Both pages work from disk. For example,
`index.html?theme=all&layout=compact&motion=still` and `index.html?date=2026-12-12`.
The four desktop windows use 900px SVGs in the README. Compact variants are for preview.
A forced release carries `preview: true` and fails the publication check. Date, theme and
static CLI previews default to `.local/preview`. Their flags cannot be combined with refresh.

Every palette has the same schema in `config.toml`, including eight banner stops,
an accessible banner description and a reference to the shared window appearance.
To add a theme, define its palette, assign its appearance and add its ID to the rotation.
Preview options, SVG variants and publishable paths derive from the trusted configuration.
A planned change to the calendar also requires updating the checked-in release to match.

## Content and visual choices

Edit text, commands, complete stack, learning topics and palettes in `config.toml`. Window captions are under `[windows]`; `terminal.banner_spacing` controls desktop FIGlet spacing. `profile.banner_font` selects an existing pyfiglet font. The eight-color banner ramp assigns a solid ANSI foreground to each character. `profile.activity_label` names the actual public-event timestamp at the top of the opening terminal; it is not a login/presence indicator.

`toolbox.style = "panels"` is the selected default. The `tree` and `badges` alternatives remain available in the local preview selector and [comparison page](../previews/toolbox-variants.html). The selector previews without editing configuration. Every variant retains the same full stack. Currently Learning preserves the original five topics and adds the user's Deep learning and Mathematics.

All four README windows use the 900px, 92-cell composition with 15px text and 23px row pitch. This keeps the lettering the same size across windows as GitHub scales them to the column width. The local viewer offers 540px compact layouts alongside its default desktop mode. The generator checks cell bounds before writing output.

Badge labels, account names, HTTPS destinations and accent tokens live under `[contacts.*]`. The SVGs show service names, with usernames in accessible descriptions and link titles. `assets/contacts/` contains the Simple Icons marks, their immutable source URLs, CC0 text and SHA-256 checksums. The badges use the proportions of [Nyankomintsu's UQ badge](https://github.com/Nyankomintsu/Nyankomintsu/blob/main/assets/badge-uq-light.svg). Each badge is 28px high with 7px corners, a colored leading segment and 13px bold outlines. Edit `themes.*.banner` to update the lettering and the palette separator together.

Edit achievements in order under `[[achievements]]`. Each entry has a `title` and a `status`, with optional `details` lines. The wide scene right-aligns statuses, and the compact scene shows each status above its title.

## Architecture

| Source | Responsibility |
| --- | --- |
| `scripts/generate.py` | Config/snapshot CLI, profile SVGs, comparison assets, README, HTML and text exports |
| `scripts/svg.py` | Escaped SVG, definition reuse, CSS registry, static/reduced-motion fallback |
| `scripts/terminal.py` | Unicode text cells, local font outlines, connected symbols, ANSI backgrounds, two-cell logo slots |
| `scripts/icons.py` | Checksummed original logo assets, theme-colored vector symbols and inline PNG luminance mask |
| `scripts/badges.py` | Local contact logos, reference-proportioned badges and terminal samples of actual banner inks |
| `scripts/toolbox.py` | Tree, console badges and Unicode outline panels using the same complete inventory |
| `scripts/art.py` | Existing FIGlet lettering through pyfiglet |
| `scripts/motion.py` | One-shot typing, output reveal and cursors |
| `scripts/themes.py` | Theme schema, calendar rotation and release validation |
| `scripts/artifacts.py` | Exact publication paths derived from the source checkout |
| `scripts/preview.html` | Standalone viewer template for both generated pages |
| `scripts/scenes.py` | Shared window framing and four compositions |
| `scripts/github_stats.py` | Verified TLS, bounded public acquisition, pagination, scoped metrics and atomic snapshots |
| `scripts/validate.py` | XML, references, cell bounds, image budgets and README/comparison resource checks |
| `scripts/render.mjs` | Optional sharp PNG rendering |
| `scripts/browser-qa.mjs` | Optional Playwright/sharp source selection, motion, bounds, scaled frame visibility and preview controls |

JetBrains Mono Regular/Bold v2.304 is vendored with OFL and hashes. Only used glyphs are outlined once per SVG and placed with `use`. `wcwidth` determines text width; NFC normalization preserves combining anchors. Unsupported glyphs and controls fail with useful errors.

Logos are copied from the user's actual original badges, with source URLs/checksums under `assets/icons`. Matplotlib uses the existing repository SVG. Java, subsequently added by the user, uses Devicon v2.17.0's coffee-cup mark with its MIT license vendored locally. XGBoost had no badge icon, so no substitute is shown. SVG geometry is retained and paints adapt to the foreground/background of the current terminal cell. Seaborn retains its original PNG bytes, embedded as a data URI and tinted through an SVG luminance mask. Matplotlib's plotting background takes the cell background. No blue/green/orange brand colors break the palette. No runtime font/icon request or CDN is required. Logo slots occupy two cells; a live-terminal equivalent requires inline graphics support. Surrounding layout is ordinary text/pseudographics. Plain-text exports under `previews/text/` replace private icon markers with matching-width spaces and retain every name.

## Statistics

The genuine schema-2 JSON snapshot records UTC fetch time, exact rolling dates, language bytes per admitted repository and public-event provenance. The period excludes the previous anniversary and includes today, so it can contain 365 or 366 days. Language volume is taken from the current default branches and is not limited to that year.

- Repositories: public account count, including forks.
- Stars: owned public non-forks, excluding configured repositories.
- Followers/following/account age: public user metadata.
- Languages: GitHub Linguist bytes in owned public non-forks, excluding the profile and LuminaRead; all code in those repositories, not personally authored lines or skill. The chart says how many repositories were included, shows one decimal place and groups the remaining languages as `other` without renormalizing the leading languages. `language_repositories` preserves the exact per-repository inputs; load/save verifies that their sum equals the aggregate.
- PRs/issues: authored public items created within the period, from complete search results.
- Activity/streak: actual public-visible daily contributions. The best streak is explicitly within the displayed year. Today may remain unfinished.
- Commits: authenticated `totalCommitContributions` only when authenticated daily counts agree with the tokenless public calendar. Otherwise unavailable; contribution totals and commit-search counts are not substituted.
- Last public activity: the latest valid timestamp from the general tokenless `/users/{login}/events/public` feed, across push, PR, issue, review, star and other event types. Only the configured user's public events are admitted. Bots/other actors, private entries, malformed/future timestamps and events before account creation are excluded. Only the timestamp and its source are cached. GitHub exposes up to 300 recent events within 30 days, with possible delays from 30 seconds to six hours. An empty/failed feed stays unavailable; it is never replaced by build time or described as online status.

Required metadata/language failures stop refresh. Optional unavailable metrics stay null with provenance. Complete calendar, language sums, timestamp, count and login validation precede an atomic temporary-file replacement. Retries, pagination, response size and total requests are bounded. No private repository details are saved. See [the language audit](STATISTICS.md) for the initial byte breakdown and metric definitions.

## Motion and QA

The opening command types once, then the output and the next prompt appear. The resting cursor blinks every 1.25 seconds. `prefers-reduced-motion: reduce` disables every animation, and `--static` emits complete static images. The generator writes eight dedicated still home variants across four themes and two widths. README selects the wide still image for the published theme when reduced motion is enabled. The generator writes 64 profile SVGs and 24 toolbox alternatives. README references 11 images across its regular and reduced-motion states. Stats, achievements and separators are static.

Optional rendering tools:

```powershell
npm ci --prefix scripts/qa
$env:PROFILE_NODE_MODULES = "$PWD/scripts/qa/node_modules"
& "$env:PROFILE_NODE_MODULES/.bin/playwright.cmd" install chromium
node scripts/render.mjs
node scripts/browser-qa.mjs
```

Use `PROFILE_BROWSER` to select an installed Chromium or Edge executable. Browser QA uses a temporary loopback server and checks uniform window scaling, native 28px separators, link targets and overflow at 900px, 600px, 493px and 375px in both themes and motion modes. Still-image comparisons require identical pixels at integer DPR and allow one unit of per-channel rounding at fractional DPR. Raster checks cover all seven toolbox frames across 40 theme, layout and scale combinations. Both commands write local output under the ignored `previews/qa/` directory.

## Automation and GitHub limits

The workflow tests and compares deterministic offline output on pushes/PRs. Schedule (03:17 UTC / 06:17 Moscow time) and manual dispatch refresh into temporary artifacts. Hosted schedules use the default branch and may be delayed.

The build validates the exact artifact, replays its saved snapshot and release offline, and runs browser and raster QA before upload. After a successful scheduled or manual build, the publishing job can update 97 allowlisted files on the default branch of `Fiudeus/Fiudeus` using the built-in `GITHUB_TOKEN`. The job checks the source commit and uses a fast-forward push. Pull requests and ordinary pushes validate and build artifacts.

README SVGs are images: prompts and window buttons are not interactive. GitHub cannot execute the generator or local preview JS. The generated README links one theme for every visitor. The published release stays visible until the next successful refresh, including the hours before the scheduled morning run. Image caches and scheduled-run delays may delay visible updates. Public activity is a dated snapshot, never a live presence indicator. Native pins and the native contribution graph remain separate GitHub UI.

Visual inspiration: [Nyankomintsu](https://github.com/Nyankomintsu). FIGlet lettering via pyfiglet; independent SVG implementation. Font and icon sources/licenses are bundled under `assets/`.
