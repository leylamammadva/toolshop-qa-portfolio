# Bug reports and observations

Every report below was **reproduced** with a clean client and evidence from a real response. Suspected defects that did not survive reproduction are listed under "Rejected" so that the reasoning is visible.

## Severity and priority

| Severity | Meaning |
|---|---|
| Critical | Data of other users exposed or changed, or the business function is unusable. |
| High | A security control is missing or a main journey gives wrong results. |
| Medium | A defect with limited impact or a workaround. |
| Low | Cosmetic or misleading behaviour with no data impact. |

Severity is judged **as if the application were in production**. Toolshop is a practice application and some behaviour (for example open write endpoints) may be intentional for learners; the reports say what was observed, not what the authors intended.

## Index

| ID | Title | Severity | Area |
|---|---|---|---|
| [BUG-001](BUG-001.md) | Registration accepts an e-mail address without "@" | Medium | Validation |
| [BUG-002](BUG-002.md) | The same cart can be turned into several invoices | High | Checkout |
| [BUG-003](BUG-003.md) | Catalogue write endpoints do not check authentication or role | High | Authorization |
| [BUG-004](BUG-004.md) | Password reset reveals which e-mail addresses are registered | Medium | Authentication |
| [BUG-005](BUG-005.md) | The web application answers over plain HTTP instead of redirecting | Medium | Transport |
| [BUG-006](BUG-006.md) | Security response headers are missing | Medium | Transport |
| [BUG-007](BUG-007.md) | The API discloses the web server name and version | Low | Information disclosure |
| [BUG-008](BUG-008.md) | Validation errors are reported as 404 without a JSON Accept header | Low | API design |
| [OBS-001](OBS-001.md) | Access token is stored in localStorage | Info | Session handling |
| [OBS-002](OBS-002.md) | One transient 500 on product search (not reproducible) | Info | Reliability |
| [OBS-003](OBS-003.md) | The shared demo account was found locked (HTTP 423) | Info | Authentication |
| [DATA-QUALITY-01](DATA-QUALITY-01.md) | Products with a price of 0 or below were present | Info | Data |

## Rejected after investigation

| Suspicion | Why it was rejected |
|---|---|
| "Cart returns 404 for quantity 0 / -1 / abc" | Only happens without `Accept: application/json`; with the header the answer is a correct 422. Reported as the much smaller BUG-008 instead of a cart defect. |
| "Product detail differs from the list" | Another tester edited the product between the two calls. The test now re-reads before failing. |
| "Search for a nonsense word returns 500" | Not reproducible in six repeats (see OBS-002). |
| "UI search shows 48 results for 'hammer'" | The count was read before the request finished; the final count (6) matches the API. |
