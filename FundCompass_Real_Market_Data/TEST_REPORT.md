# Test report
Actual network retrieval:
- TigZig scheme master: HTTP 200; 38,628 raw records.
- TigZig scheme details: HTTP 200; 11,547 records.
- TigZig historical NAVs: 15 batches, 747/747 scheme records received.
- Full automatic refresh (public endpoints for files, cached actual histories): succeeded.
- Independent sample: MFapi.in scheme 120716 returned NAV 180.80880 on 2026-12-16, matching TigZig 180.8088 on same date.
- Data consolidated into 747 current supported schemes; 657 accepted AUM; 706 current benchmark mappings agree.
- 8 Node tests passed, 0 failed: data validation, real returns and rank, matched period peers, strict TRI mode, leap year, invalid data rejection, filters/CSV, UI renderer smoke (all horizons, highlight, mode switch, failed refresh retention). Python compiled and JSON schema/arithmetic validated.
- The ZIP contains no fictional market snapshot, and no underlying raw master/history dumps.
- Actual-browser layout/CSV download interaction not verified in this environment; the limited DOM smoke harness is not a real browser.
- Netlify/GitHub jobs not actually deployed. Schedule and rights gate included.
- No TRI history licensed or obtained, so all benchmark-comparison horizons initially unavailable; no claim of actual benchmark excess returns.
