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

Default generation is offline and deterministic from `data/github.json`. Explicit refresh:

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

## Content and visual choices

Edit text, commands, complete stack, learning topics and palettes in `config.toml`. Window captions are under `[windows]`; `terminal.banner_spacing` controls desktop FIGlet spacing. `profile.banner_font` selects an existing pyfiglet font. The lavender/pink/red banner ramp assigns a solid ANSI foreground to each character. `profile.activity_label` names the actual public-event timestamp at the top of the opening terminal; it is not a login/presence indicator.

`toolbox.style = "panels"` is the selected default. The `tree` and `badges` alternatives remain available in the local preview selector and [comparison page](../previews/toolbox-variants.html). The selector previews without editing configuration. Every variant retains the same full stack. Currently Learning preserves the original five topics and adds the user's Deep learning and Mathematics.

The README uses the 900px, 92-cell composition with 15px text and 23px row pitch. At a viewport width of 660px or less, the achievements window switches to a 540px, 40-cell layout. Its 21px text and separate lines for statuses and titles keep the entries legible after scaling. The local viewer defaults to desktop. Its compact and auto modes also offer 540px, 54-cell versions of the first three windows. The generator checks cell bounds before writing output.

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

The opening command types once, then the output and the next prompt appear. The resting cursor blinks every 1.25 seconds. `prefers-reduced-motion: reduce` disables every animation, and `--static` emits complete static images. The generator writes four dedicated still home variants across two themes and two widths. The README uses the two wide variants, and the local viewer can use either width. The generator writes 32 profile SVGs, 12 toolbox comparison SVGs and seven other files. The README references 24 of those SVGs. Stats, achievements and separators are static.

Optional rendering tools:

```powershell
npm install --no-save --prefix .local/node sharp playwright
$env:PROFILE_NODE_MODULES = "$PWD/.local/node/node_modules"
npx --prefix .local/node playwright install chromium
node scripts/render.mjs
node scripts/browser-qa.mjs
```

Use `PROFILE_BROWSER` to select an installed Chromium or Edge executable. Browser QA uses a temporary loopback server and checks image selection, native 28px separators, link targets and overflow at 900px/DPR 1, 600px/DPR 1.5 and 375px/DPR 1, in both themes and motion modes. Still-image comparisons require identical pixels at integer DPR and allow one unit of per-channel rounding at fractional DPR. Raster checks cover all seven toolbox frames across 20 theme, layout and scale combinations. Both commands write local output under the ignored `previews/qa/` directory.

## Automation and GitHub limits

The workflow tests and compares deterministic offline output on pushes/PRs. Schedule (03:17 UTC) and manual dispatch refresh into temporary artifacts. Hosted schedules use the default branch and may be delayed.

After a successful scheduled or manual build, the publishing job can update 52 allowlisted generated files on the default branch of `Fiudeus/Fiudeus` using the built-in `GITHUB_TOKEN`. The job checks the source commit and uses a fast-forward push. Pull requests and ordinary pushes validate and build artifacts.

README SVGs are images: prompts and window buttons are not interactive. GitHub cannot execute the generator or local preview JS. Theme selection uses picture/prefers-color-scheme; browser preference can differ from a manually selected GitHub theme. Image caches and scheduled-run delays may delay visible updates. Public activity is a dated snapshot, never a live presence indicator. Native pins and the native contribution graph remain separate GitHub UI.

Visual inspiration: [Nyankomintsu](https://github.com/Nyankomintsu). FIGlet lettering via pyfiglet; independent SVG implementation. Font and icon sources/licenses are bundled under `assets/`.
