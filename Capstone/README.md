# Portfolio Trust — Valuation & Allocation Studio

OpenAI Codex assisted with software, validation and documentation. Purdue GenAI Studio supports public-source evidence review when enabled.

The analysis and committee decision belong to Aidan Klebenow. Education, not investment advice.

**Built by Aidan Klebenow · Purdue University · FIN 43900 Capstone**

The studio links a corporate valuation to an allocation ceiling and portfolio checks. **Single-Stock Sleeve: Visa (V)** is the supported worked example. The committee decisions address the reference case.

## Committee Decision

I would keep the 55% SGOV / 30% VTI / 15% VXUS allocation and place Visa on the watchlist.

I vote to approve the app for research and screening use only.

[Read all seven decisions](docs/decision-memo.md#committee-decision)

## Start The App

Install Git and Python 3.14. From any folder where you keep projects, enter:

```sh
git clone --branch capstone-v2 https://github.com/aidanklebenow/VISA-Research-NEW.git
cd VISA-Research-NEW/Capstone
```

For a studio branch review, use `--branch capstone-ui` in the clone command.

On Mac, keep the virtual environment outside iCloud Drive and other synced folders:

```sh
python3.14 -m venv "$HOME/.venvs/capstone"
"$HOME/.venvs/capstone/bin/python" -m pip install -r requirements.txt
"$HOME/.venvs/capstone/bin/python" -m streamlit run app.py
```

On Windows PowerShell:

```powershell
$capstoneVenv = Join-Path $env:LOCALAPPDATA "venvs\capstone"
py -3.14 -m venv $capstoneVenv
& "$capstoneVenv\Scripts\python.exe" -m pip install -r requirements.txt
& "$capstoneVenv\Scripts\python.exe" -m streamlit run app.py
```

On Mac, after installation, run `./run_app.sh` from `Capstone/`. It loads the ignored `.env` if present and launches the same app. Open **Ask the AI** for the common-question menu or free-text chat. Questions use the selected provider when credentials are available. The key-free app labels local answers as pre-written fact summaries. Cited evidence cards link to the corresponding views.

Open the Local URL that Streamlit prints, usually http://localhost:8501. Press Ctrl+C in the terminal to stop it. If the port is busy, append `--server.port 8511` to the launch command.

## Studio pages

| Page | What to find |
| --- | --- |
| Overview | Reference-case decision, four live metrics and the decision flow |
| Valuation | Five-year operating pro forma, EV-to-equity bridge, DCF cases, sensitivity and reverse DCF |
| Portfolio | ETF allocation and benchmark, live frontier, and Project 2 stresses applied to the selected case |
| Add a Stock | Proportionally funded Visa trial, allocation comparison, checks and correlations |
| Projections | Five-year illustration using the selected portfolio size, historical return, volatility and withdrawals |
| Ask the AI | Grouped questions, session chat, cited evidence with inline previews, and the guarded source check |
| Committee Decision | Aidan’s seven verbatim decisions |
| Data & Methods | Sources, as-of dates, limits, current test evidence and the locked-record status |

Dark is the default. Change the palette in **Display**. Clearing a number uses its original value and shows an inline note. The shared sidebar lists changes above the tabs and **Reset to Original Inputs** restores the starting case, including display and AI form controls. The portfolio window can use 60, 48 or 36 aligned monthly returns. The projection uses constant illustrative returns, year-end withdrawals and a zero balance floor. Its lognormal display band uses the after-withdrawal balance as the median and widens with historical annual volatility times the square root of elapsed years.

[Dark overview](evidence/screenshots/ui-v4/overview-dark-1440.png) · [Light overview](evidence/screenshots/ui-v4/overview-light-1440.png) · [All page captures](evidence/screenshots/ui-v4/)

## Try The Handoff

1. In **Add a Stock**, click **Preview at $165 comparison price**. The preview sets the trial maximum to **5%** and applies the model's allowed trial weight. Under the original ETF and valuation inputs, the Visa ceiling and trial weight both reach **5.0%**. The conditional mix estimates **7.74%** return and **7.10%** volatility.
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

The v4 pass standardizes control borders in both themes, adds verified source links and units, and marks notable output cells without changing the model. The valuation tables keep definitions on their rows. The dedicated analyst workspace uses fact IDs, evidence cards and a retry guard. The Methods validation section links the actual suite, saved AI guard example and locked-record location. Valuation, optimization, covariance, sizing and projection calculations are unchanged.

## Combined Portfolio

The original ETF allocation remains visible. Funding Visa proportionally from the ETFs lets you compare weights, dollars, historical return and volatility. The reference case uses 60 common monthly returns. Full corporate issuer clearance requires holdings data. Visa is the only stock with a linked valuation and bundled history. [Data card](docs/data-card.md)

## Optional AI

With no keys, the finance app and the saved AI example work. If you need a new credential file, copy `.env.example` to `.env` in the Capstone folder. Enter your own values in the ignored `.env`. From Capstone on Mac, run `set -a; source .env; set +a` before launching. On Windows set the same variables in your PowerShell session. Choose Purdue GenAI Studio or OpenAI API in Ask The Analyst. Purdue Gemini Enterprise chat and Codex CLI can cross-check the manual protocol separately.

## Built On

Aidan Klebenow's Project 1 and Project 2 supply both finance engines. The workflow draws on the questionnaire-to-committee design of [matvix90's MIT AI Robo-Advisor](https://github.com/matvix90/ai-robo-advisor).

[AIDAN TO WRITE] Why I built this

- What the committee needs beyond a stock valuation.
- How the risk calculation makes a trade-off visible.
- How real-estate exposure could extend the analysis.
