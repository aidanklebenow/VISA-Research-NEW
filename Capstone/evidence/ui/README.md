# Studio browser evidence

Captured December 6, 2026, from a GitHub clone of `capstone-ui` outside iCloud with provider variables unset and no local `.env`. Each pair shows the original reference case at a 1,440-pixel browser width.

| Page | Dark | Light |
| --- | --- | --- |
| Overview | [Dark](overview-dark.png) | [Light](overview-light.png) |
| Valuation | [Dark](valuation-dark.png) | [Light](valuation-light.png) |
| Portfolio | [Dark](portfolio-dark.png) | [Light](portfolio-light.png) |
| Add a Stock | [Dark](add-a-stock-dark.png) | [Light](add-a-stock-light.png) |
| Projections | [Dark](projections-dark.png) | [Light](projections-light.png) |
| AI Analyst | [Dark](ai-analyst-dark.png) | [Light](ai-analyst-light.png) |
| Committee Decision | [Dark](committee-decision-dark.png) | [Light](committee-decision-light.png) |
| Data & Methods | [Dark](data-methods-dark.png) | [Light](data-methods-light.png) |

The first browser pass checked every tab and theme. A second GitHub clone passed all 19 tests and the desktop browser checks. Chrome verified the published $165 and 5% Visa trial, both balance illustrations, and Reset returning to the reference case, Dark and Overview. A fresh 414-pixel browser session rendered all eight pages in both themes with no horizontal page overflow. Wide tables and the tab strip have local horizontal scrolling.

Screenshots are from the reference case. The published trial was checked separately and used only the comparison price and trial weight controls. The four reserved prediction inputs and the committee memo were preserved byte for byte.
