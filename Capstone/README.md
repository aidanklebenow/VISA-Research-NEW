I used OpenAI Codex to build and test the software, Claude to plan, review and independently check my numbers, and Purdue GenAI Studio (gpt-oss:120b) inside the app for source review. The analysis and the decisions are mine. This is education, not investment advice.

# Portfolio Trust — Valuation & Allocation Studio

**Built by Aidan Klebenow · Purdue University · FIN 43900 Capstone**

The studio shows how the proposed portfolio divides an account among funds, how far the historical return estimate clears the target, and how annual withdrawals affect the balance. It also estimates what Visa is worth and sets a limit for researching a direct position. The committee decisions address the published reference case.

## Mandate background

My Lab 13 Project 2 mandate draft specifies a 7.5% net annualized return target over five years, a minimum 10% short-duration Treasury reserve and a 7% single-issuer cap. It asks for the withdrawal schedule. My Project 2 memo supplies the $100,000 opening account and $4,000 annual distribution, taken quarterly, and 10% annual volatility ceiling. It implements the minimum reserve in SGOV. The 7% cap applies on a look-through basis and requires dated fund holdings. [Lab 13 mandate draft](https://github.com/aidanklebenow/VISA-Research-NEW/blob/6062b639d81f38c1ee2f038e6c0f9e2199f46168/lab-13/Lab13_summary.md#7-project-2-client-mandate-draft) · [Project 2 decision memo](https://github.com/aidanklebenow/VISA-Research-NEW/blob/630cd0edd72ea67e226950c3d6a5beb65e4de91a/Project-2/docs/decision-memo.md)

A 10% annual volatility cap fits this client because taking $4,000 a year ($1,000 quarterly) creates sequence-of-returns risk where large early drawdowns permanently impair principal. At 10% volatility, a 1-in-40 bad year (expected return minus two standard deviations) limits the drop to roughly 12.5% (leaving about $83,500 after the $4,000 withdrawal), whereas taking 60/40 risk (11.5% volatility) exposes the client to roughly a 15.9% drop (~$80,150 remaining) for a lower 7.2% expected return.

## Edition A/B boundary

My pre-Capstone baseline consists of my completed Project 1 Visa DCF valuation and Project 2 client ETF portfolio work (each with its own disclosed AI use), while all Capstone-specific AI-assisted development begins with the Capstone application build using OpenAI Codex, Claude, and Purdue's GenAI Studio. I did not create a separate Edition A app during the Nov 19–24 window—when I emailed Dr. Z to check whether Edition A was a separate submission, he replied referencing the prior night's lecture clarifying how the project structure works. Per the Capstone brief ("Edition A and Edition B are yours to keep and compare; neither is submitted"), neither edition is submitted, and this statement documents the exact boundary between my prior baseline work and the AI-assisted Capstone build.

## Committee Decision

I would keep the 55% SGOV / 30% VTI / 15% VXUS allocation and place Visa on the watchlist.

I vote to approve the app for research and screening use only.

I ask the committee to approve the 55% SGOV / 30% VTI / 15% VXUS allocation, the narrowed allocation bands (50%–55% SGOV ceiling) with mandatory return, volatility, and reserve pass checks, keeping the ETF-only mandate with Visa on the watchlist at a 0% ceiling until price reaches $267 or below, approving the app strictly for committee research and screening rather than trading, the quarterly return-shortfall and risk triggers, and collecting underlying ETF holdings data to verify the 7% single-issuer cap.

Visa trading at or below $267 reopens research; portfolio volatility rising above 10% triggers trimming equity exposure within the narrowed Decision 4 bands (shifting toward IEF/LQD up to 5% or SGOV up to its 55% ceiling) and escalating a mandate review to the committee if no compliant mix holds volatility ≤10% and return ≥7.5%, while SGOV falling below 10% triggers an immediate rebalance to restore the mandate's cash reserve floor.

[Read all seven decisions](docs/decision-memo.md#committee-decision)

## Start The App

Install Git and Python 3.14. From any folder where you keep projects, enter:

```sh
git clone --branch capstone-v2 https://github.com/aidanklebenow/VISA-Research-NEW.git
cd VISA-Research-NEW/Capstone
```

### macOS

On Mac, keep the virtual environment outside iCloud Drive and other synced folders:

```sh
python3.14 -m venv "$HOME/.venvs/capstone"
"$HOME/.venvs/capstone/bin/python" -m pip install -r requirements.txt
./run_app.sh
```

### Windows

If Python 3.14 is missing, install it with `winget install Python.Python.3.14` or use the [Python installer](https://www.python.org/downloads/windows/) and tick **Add to PATH**. Open a new PowerShell window and check the installation:

```powershell
py -3.14 --version
```

After cloning, run this in PowerShell from `Capstone`:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\run_app.ps1
```

The Windows runner creates the virtual environment if needed and installs dependencies. Drew Scheiderer’s first independent run on December 10 failed because Python 3.14 was missing and then because PowerShell 5.1 stripped quotes from the inline Python. After fix [`e8e2953`](https://github.com/aidanklebenow/VISA-Research-NEW/commit/e8e29535eaf6a2e8b7615e5ddde3470e45d668a9), on the same Windows 11 laptop at 3:37 PM ET, Run 2 passed in about 10 seconds and displayed $267.46 / 0.0% / 7.50% / 6.80%. [Cold-run record](docs/cold-run-record.md#run-2-after-fix)

From `Capstone/` on Mac, run `./run_app.sh`. The script loads the ignored `.env` when present. Open **Ask AI** at the top right or **Ask the AI** for the full research workspace.

Open the Local URL that Streamlit prints, usually http://localhost:8501. Press Ctrl+C in the terminal to stop it. If the port is busy, append `--server.port 8511` to the launch command.

## Key-free cold clone

Run the installation and launch commands with no `.env` and no provider keys set in the terminal. Every tab uses the bundled valuation inputs and historical reference prices. The research agent displays its setup message, while the guarded Evidence Review can open a saved example. New ticker research requires a connection or a previously downloaded cache entry, labeled with its fetch date.

## Feature tour

- Start in Client view. Switch to Analyst view for the pro forma, valuation bridge, sensitivity grid, frontier and correlations.
- Hover, focus or click underlined numbers for the calculation and source. In Valuation, open **Show the detailed numbers** and try the FCFF or terminal value calculations.
- Use **Scenarios** in the sidebar and **Compare scenarios** above the tabs. **Visa on sale** reproduces the conditional $165 research example.
- In **Add an Investment**, look up a Yahoo Finance ticker, review its historical metrics and compare an eligible USD investment with the original case.
- Open **Ask AI** to request a what-if, a definition or dated ticker evidence. Inspect **How I got this** for the tool calls. Recorded smoke results are in the repository. [Agent evidence](evidence/agent-smoke/purdue-transcript.json)

## Studio pages

| Page | What to find |
| --- | --- |
| Overview | Allocation in dollars, illustrated withdrawal coverage, Visa watchlist conditions and the decision flow |
| Valuation | Five-year operating pro forma, EV-to-equity bridge, DCF cases, sensitivity and reverse DCF |
| Portfolio | ETF allocation and benchmark, live frontier, and Project 2 stresses applied to the selected case |
| Add an Investment | Ticker research, dated cache, session-only fund screen and the proportionally funded Visa trial |
| Projections | Five-year illustration using the selected portfolio size, historical return, volatility and withdrawals |
| Ask the AI | Shared research chat, questions, what-ifs, dated evidence and guarded source review |
| Committee Decision | My seven committee decisions |
| Data & Methods | Sources, as-of dates, limits, current test evidence and the locked-record status |

Dark is the default. Change the palette in **Display**. Clearing a number uses its original value and shows an inline note. The shared sidebar lists changes above the tabs and **Reset to Original Inputs** restores the starting case, including display and AI form controls. The portfolio window can use 60, 48 or 36 aligned monthly returns. The projection uses constant illustrative returns, year-end withdrawals and a zero balance floor. Its lognormal display band uses the after-withdrawal balance as the median and widens with historical annual volatility times the square root of elapsed years.

[Dark overview](evidence/screenshots/ui-v4/overview-dark-1440.png) · [Light overview](evidence/screenshots/ui-v4/overview-light-1440.png) · [All page captures](evidence/screenshots/ui-v4/)

## Try The Handoff

1. In **Add an Investment**, click **Preview at $165 comparison price**. The preview sets the trial maximum to **5%** and applies the model's allowed trial weight. Under the original ETF and valuation inputs, the Visa ceiling and trial weight both reach **5.0%**. The conditional mix estimates **7.74%** return and **7.10%** volatility.
2. To check the scaled ceiling, keep the trial maximum at **5%** and set the comparison price to **$220**. The ceiling falls to **0.9%**.
3. Set the ETF annual return target to **100%** to see the ETF screen veto the positive Visa case.
4. **Back to original** restores the comparison price and trial maximum. **Reset to Original Inputs** restores the full case.

The comparison price changes the valuation-to-portfolio gate and the reverse calculation. The financing assumption used in the source valuation stays fixed. The maximum weight sets an upper bound for further investigation. The combined comparison estimates historical risk for a trial Visa weight. Trade authorization and issuer look-through clearance remain committee decisions.

## Review A Source With AI

Set `GENAI_API_KEY` and `GENAI_MODEL` in the terminal environment before launching. On Mac use `export NAME=value`. In PowerShell use `$env:NAME = "value"`. Use a model ID available in your account. [Purdue API instructions](https://docs.rcac.purdue.edu/services/genai/api/)

If the Mac Python environment reports a certificate verification error connecting to Purdue, run `export SSL_CERT_FILE="$("$HOME/.venvs/capstone/bin/python" -m certifi)"` before launch to use the installed CA bundle with TLS verification enabled.

Enter a dated public source and copy a short excerpt into **AI Evidence Review**. Run the Studio review. If the call is unavailable, copy the exact prompt shown in the app into Purdue GenAI Studio, then paste its JSON response back into the app. Keep the prompt and original response for validation. The app checks the format and exact quote. Compare the mechanism and diligence question with the source before marking the response verified. Advancing to portfolio diligence requires a positive valuation ceiling, passing return, volatility and reserve checks for the selected mix, and verified AI evidence.

## Sources And Files

- `app.py` displays the models. `decision.py` connects them. `evidence_review.py` requests and checks the AI review.
- `src/`, `inputs/` and `data/processed/` hold the reused Project 1 model, assumption register and financial statement facts. The valuation anchor is October 19, 2026 and the Visa reference close is from October 16.
- `portfolio.py`, `model.py` and `data/` carry the Project 2 research snapshot and its October 30, 2026 portfolio model date. The CSV contains historical data with source details in `data/price-sources.json`. The 7.50% return and 6.80% volatility are historical ETF-only estimates. `sleeve.py` estimates historical Visa-inclusive risk from 60 common months. The five-year balance page is illustrative. A forecast, withdrawal clearance and issuer overlap require additional evidence.
- `evidence/base-case.json` shows the executed baseline. `docs/requirements-map.md` connects requirements to files and evidence.

Run verification from this folder with `"$HOME/.venvs/capstone/bin/python" verify.py` on Mac or `& "$capstoneVenv\Scripts\python.exe" verify.py` on Windows. It runs the key-free suite and refreshes [the test record shown in Methods](evidence/test-results.json).

Methods shows the independent recalculation result, source register and filing reconciliation. The running plan records verified rebuild coverage and unresolved items. [Rebuild plan](docs/rebuild-plan.md)

## Combined Portfolio

The original ETF allocation remains visible. Funding Visa proportionally from the ETFs lets you compare weights, dollars, historical return and volatility. The reference case uses 60 common monthly returns. Full corporate issuer clearance requires holdings data. The app fully values only Visa; other tickers can be researched and screened, but not valued. [Data card](docs/data-card.md)

## Optional AI

With no keys, the finance app and the saved AI example work. If you need a new credential file, copy `.env.example` to `.env` in the Capstone folder. Enter your own values in the ignored `.env`. From Capstone on Mac, run `set -a; source .env; set +a` before launching. On Windows set the same variables in your PowerShell session. The agent picker shows providers with configured credentials. Use `GENAI_API_KEY` for Purdue, `OPENAI_API_KEY` for OpenAI or `GEMINI_API_KEY` for Gemini. Set `SEC_USER_AGENT` to an identity with an email address for EDGAR requests. The default Purdue model is `gpt-oss:120b`.

## Built On

My Project 1 and Project 2 supply both finance engines. The workflow draws on the questionnaire-to-committee design of [matvix90's MIT AI Robo-Advisor](https://github.com/matvix90/ai-robo-advisor).

## Why I built this

I built this project to connect bottom-up single-stock valuation (a Visa DCF) directly to top-down portfolio construction so an investment decision is governed by client mandate math rather than gut feel. I wanted to learn how to wrap deterministic financial models in guardrailed AI tools—comparing Purdue-hosted models (`gpt-oss:120b` vs. Gemma), enforcing citation and schema checks, and testing sensitivity under strict provenance rules. It is built for a hypothetical investment committee and conservative withdrawal client evaluating whether a high-quality business belongs in an ETF-anchored portfolio at today's price. What surprised me most was how thin the margin for error actually is—our 55/30/15 mix clears the 7.5% return hurdle by just 0.13 basis points (~$1.33/year on $100,000), and only 11 of 85 mixes inside our original bands even passed.

## Freeze the submission

Commit all final text, transcripts, video links and access confirmations. As the last step before submitting, run `python tools/freeze_manifest.py` from `Capstone/` (use the virtual environment Python). It pins the submission links and hashes the current committed files. Commit and push the two generated Markdown updates, then submit the frozen manifest.
