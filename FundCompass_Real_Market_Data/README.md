# FundCompass — Real Data Edition

**Snapshot retrieved 17 December 2026. No fictional schemes or returns.**
The private research snapshot includes 747 active open-ended direct-growth schemes in the supported equity and conservatively filtered index categories. Current market data was retrieved from TigZig's documented AMFI-derived APIs. The common NAV valuation date is 2026-12-16; daily whole-scheme AUM report date is 2026-12-15 (not month-end, average AUM or SIP flows). All NAV histories were fetched successfully. One independent MFapi.in exact-code NAV check matched the final observation.

## Important: two separate comparisons
- **Category peers** (default): actual fund return minus the median actual return of at least three AUM-eligible schemes in the same category and with the identical start and end dates. This is a descriptive within-category comparison, NOT benchmark excess return or alpha. Sectoral/thematic and index groups include diverse strategies and are not risk-equivalent; broad peer comparisons should not be interpreted as relative risk-adjusted quality.
- **Own benchmark (TRI)**: only plots if the current benchmark name in AMFI daily performance metadata matches the scheme's filed first-tier benchmark, the exact authorized TRI series exists on common dates and scheme-specific benchmark continuity is reviewed. No price-index or ETF proxies. Current data has 706 agreeing benchmark names; historical TRI data was not included. Thus this view initially has zero points. The optional TRI feed format is described below.

The previous demo was removed. AUM is scheme-level, total of all plans; suspected duplicate fund identities, marked AUM values, missing data and divergent AUM dates are excluded from plotting. 657 schemes have accepted AUM. NAV histories comprise real published values; nonpositive observations and one-day jumps/drops of 2x are rejected for the affected horizon. This detects some unit splits and anomalies, not all corporate actions. Survivorship bias, category changes and scheme restructurings remain risks; the latest scheme universe is not a historical universe. A fund with insufficient tenure remains searchable, with unavailable horizons shown explicitly. 3M/6M are cumulative; 1Y/3Y/5Y use actual days and CAGR. Small gaps cannot exceed seven days.

## Start locally now
Extract; from the folder containing index.html run:
```sh
python3 -m http.server 8080
```
Open http://localhost:8080. Browser code is dependency-free. No npm install/build needed. Default chart compares actual category-peer returns; select the own-benchmark switch to see strict TRI availability. Select up to six funds, click table values to change horizon, use category filters and export CSV/SVG. Reload checks the current deployed snapshot. The snapshot contains facts and computed returns, not a copy of the entire raw upstream database.

## Public hosting / authorization gate
Free to download does not necessarily mean licensed to republish. AMFI's website terms restrict use/public display, and NSE Indices' disclaimer and BSE Indices' terms restrict use/distribution of index data. TigZig provides a public, no-auth API but disclaims liability and does not explicitly grant a public redistribution license for the underlying AMFI material. The included data is for personal/local review; **do not upload the snapshot or source data to a public Git repository or publicly deploy it until you have confirmed rights**. No license was obtained as part of this task. The Netlify build includes an explicit rights confirmation gate. Do not bypass by dragging the root folder into a public Netlify Drop deployment.

For a permitted public deployment:
1. Obtain applicable data use / redistribution permission from relevant data owners; confirm provider terms for your intended audience and derived data.
2. Create a private GitHub repository, upload the extracted files (including hidden .github folder). Enable Actions.
3. In repository Settings → Secrets and variables → Actions → Variables, set `DATA_RIGHTS_CONFIRMED=true` **only after confirming permissions**. Allow workflows to write to the repository; protect main appropriately.
4. Import the repository into Netlify. In Netlify build environment set `DATA_RIGHTS_CONFIRMED=true` after confirming the rights. Netlify's config stages index.html/assets/data to dist and publishes only that folder; no frontend build or npm.
5. Run GitHub Actions → FundCompass market refresh → Run workflow. After successfully validating and committing, Netlify automatically redeploys via Git integration. The workflow is scheduled weekdays at 08:40 and 23:40 IST. Check workflow notifications for failures and the on-site data timestamps.
6. A refresh failure leaves the old snapshot unchanged. Site displays data-staleness warnings after seven days. Git history retains old versions. GitHub scheduling is not guaranteed to be exact; the job can be delayed and may require enabling Actions for your repository.

The pipeline implementation and actual network retrieval have been tested in this environment. No GitHub workflow or Netlify deployment has been activated for you. Public-hosted access and automated deployment remain unverified.

## Refresh locally (personal research)
```sh
python3 scripts/refresh.py
node scripts/validate.cjs data/market.json
node --test tests/*.test.cjs
```
Python uses documented public endpoints, bulk groups up to 50 schemes, caching, timeout, retry/backoff, date/lookback checks, and validation. Raw NAV cache is private and excluded from git. The refresh script selects the modal current actual NAV date and AUM date, validates dates/coverage before atomic write, retains previous file on failure, and will not use guessed benchmark returns. The GitHub workflow additionally validates candidate against previous published snapshot to reject large coverage regressions. Do not send secrets to the browser.

## Optional authorized TRI feed
An operator can add a normalized HTTPS JSON feed that they have the right to use and distribute. It must contain:
- rightsConfirmed: true (publisher-confirmed permission)
- source: authoritative HTTPS source reference (not a private/token-bearing URL)
- series: map of exact standardized benchmark name to map of ISO date to positive TRI value
- reviewedSchemes: map of exact scheme code to {benchmark: exact benchmark name, comparableFrom: ISO earliest verified date after checking benchmark changes, restructurings and mergers}.

Supply the file to `python3 scripts/refresh.py --tri /path/to/authorized-tri.json`. For the automated job set secret TRI_FEED_URL and optionally TRI_FEED_TOKEN. The feed must already contain genuine TRI observations and reviewed mapping information, never a price-only index or guessed mapping. It is not automatically acquired from NSE or BSE, given the rights limitation. A missing/unreviewed series results in N/A. The workflow will reject removing an existing approved TRI source. Benchmark name matching is a cross-check of current AMFI disclosure fields, not independent proof of historical benchmark continuity.

## Sources and terms
- TigZig NAV API docs: https://www.tigzig.com/apis/mf-nav
- Data dictionary: https://www.tigzig.com/mfpro/data-dictionary
- Terms: https://www.tigzig.com/terms
- Scheme master: https://api.tigzig.com/mf/v1/download/amfi_nav_master_latest.csv
- Scheme AUM and filed benchmark details: https://api.tigzig.com/mf/v1/download/scheme_details_latest.csv.gz
- NAV histories: https://api.tigzig.com/mf/v1/nav
- MFapi.in: https://www.mfapi.in/docs/
- AMFI website terms: https://www.amfiindia.com/terms-of-use
- NSE index licensing disclaimer: https://www.niftyindices.com/disclaimer
- BSE Indices terms: https://www.bseindices.com/terms-of-use

Educational research; no guarantee of provider accuracy, freshness or coverage. Past returns are not recommendations.
