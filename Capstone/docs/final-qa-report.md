# Final Capstone QA report

December 10, 2026. Chrome checked the recording build on macOS, using the app on port 8501 for the live Purdue runs and a separate key-free checkout for the cold run. The code and browser evidence snapshot is `4ded975`. The release report and test record are committed after that snapshot.

| Part | Status | Result |
| --- | --- | --- |
| A · Recording UI | Complete | All eight guides kept full width with single-line labels and questions at 1280, 1440 and 1920 px. The animated header control remained in the header and respected reduced motion. Both panel themes and the compact answer format were checked in Chrome. |
| B · Windows cold run | Launcher fixed. Independent Run 2 pending. | Run 1 failed before the app opened. Fix `e8e2953` moved inline Python into a launcher file. The portable launcher started Streamlit on macOS and its two tests passed. PowerShell 5.1 is unavailable on this machine. |
| C · App QA | Complete | Tested the eight tabs in both views and both themes, 10 preset changes and resets, 10 number popovers, the two football-field layouts, SCHD add/remove/reset, AAPL screening, the allocation bands, seven exact decisions, Methods links, and seven distinct live prompts. The key-free macOS clone rendered all eight tabs and showed the setup message in Ask AI. |
| D · Submission prep | Artifacts ready. Exact Brightspace wording unavailable. | Manifest and video paths are ready. The transcript files contain only the requested placeholders. The evidence map uses the supplied points because the exact Decision-ready descriptors were unavailable in the accessible course files. |
| E · Release | Verified | All 66 tests passed with provider keys unset. The recording app is launched with `./run_app.sh` on localhost:8501. |

[Final Chrome captures](../evidence/screenshots/final-qa/) · [Live replies and citations](../evidence/agent-final-check.md) · [Test results](../evidence/test-results.json) · [Windows cold-run record](cold-run-record.md) · [Rubric evidence map](rubric-self-check.md)

## Bugs found and fixed

- Guide cards used narrow layout tracks. A fixed label column now leaves the rest of the width for the question, chips and takeaway.
- The Ask AI select field and its dropdown used different styling systems. Both now follow the active theme. A single configured provider appears as plain text.
- The agent repeated evidence panels and showed raw tool arguments. Replies now use Answer, In depth, one Sources expander and the education note. Both paragraphs use the numerical evidence guard.
- Finishing a reply could hit an uninitialized variable. Repaired replies preserve supported material, and the committee and valuation replies distinguish renewed research from authorization to trade.
- A guide prompt could inherit empty text after a prior AI question. It now initializes the text area with the active tab’s question, with a regression test.
- PowerShell 5.1 stripped quotes from the inline Windows launcher. The runner now invokes `run_app.py` directly.

## Recording checks

The original Overview shows **$267.46 / 0.0% / 7.50% / 6.80%**. **Visa on sale** immediately sets the trial to **5% / $5,000** and the original-case action resets it to zero. Analyst Portfolio shows **85 inside / 11 pass** for the prior bands and **26 inside / 11 pass / 15 fail** for the approved bands, with a **+0.133 bp** return cushion. The tests cover the reference **8.74%** WACC and the locked **$226.91 / 9.73%** run.

All three transcript placeholders produced the expected missing-timestamp and opening-disclosure findings. The repository secret scan returned zero matches. The manifest freeze and submission await the author.

## Five live Answer paragraphs

Purdue GenAI Studio · `gpt-oss:120b`. [Full replies, including In depth](../evidence/agent-final-check.md)

### Why is so much in SGOV?

> SGOV makes up the bulk of the portfolio. It provides cash for the scheduled $4,000 withdrawal and reduces reliance on selling stocks.

### Why is the Visa ceiling 0%?

> Visa's comparison price is above what the model says a share is worth, so the price screen blocks a trial. The selected trial limit is also zero, a separate input from the price screen.

### Explain my portfolio like I'm new to investing.

> Your portfolio starts with $100,000, split 55% into a Treasury‑bill fund, 30% into a US‑stock fund, and 15% into an international‑stock fund. It aims for about 7.5% annual return and expects modest volatility of 6.8%. It plans a $4,000 yearly withdrawal and projects a five‑year ending balance between $103,368.78 and $140,092.10.

### How sensitive is Visa's value to WACC and g?

> Visa’s modeled share price rises when WACC falls and/or terminal growth (g) rises, and falls when WACC rises and/or g falls. Dropping WACC from 10.7% to 6.7% while keeping g at 2% raises Visa’s value per share from $183.63 to $347.48.

### What would change the committee's decision?

> The committee would review the ETF mandate if rebalancing cannot produce a mix that meets its return and risk limits. A lower Visa price reopens research, and an actual purchase still needs a separate mandate amendment.

## Author handoff, in order

1. Confirm the Run 1 time and have Drew record the Windows Run 2.
2. Reset the app and record the three videos using the opening disclosure, face on screen, and duration limits. Upload the videos as unlisted or public.
3. Paste and check the three corrected transcripts. Write the launch post.
4. Put the video links and runtimes in the manifest. Confirm logged-out access to the repository, videos, transcripts and launch post.
5. Commit the final material, run the manifest freezer as the last packaging step, and commit and push its output.
6. Submit the same Markdown and transcript files in Brightspace and keep the receipt.
