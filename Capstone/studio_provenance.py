"""Formulas presented alongside the live valuation outputs."""
import csv
from math import sqrt
from pathlib import Path
from statistics import mean

from portfolio import covariance_matrix
from src.visa_model import COSTS, nwc
from studio_analysis import pro_forma


def dollars(value):
    return f"${value:,.2f}"


def valuation_provenance(visa):
    inputs, value, capital = visa["inputs"], visa["valuation"], visa["wacc"]
    rows = pro_forma(visa)
    growth, roic, wacc = inputs["terminal_growth"], inputs["terminal_roic"], capital["wacc"]
    ev, equity = value["enterprise_value"], value["equity_value"]
    cash, debt = value["excess_cash"], value["debt"]
    securities, claims = value["liquid_securities"], value["other_claims"]
    shares = value["economic_shares"]
    d = dollars
    return {
        "Enterprise value": f"EV = explicit PV + terminal PV = {d(value['explicit_pv'])} + {d(value['terminal_pv'])} = {d(ev)} million. This is the value of the operations.",
        "Less debt principal": f"Debt deduction = −1 × debt principal = −{d(debt)} million. Lenders have a claim before shareholders.",
        "Plus excess cash": f"Excess cash = max(opening cash − cash floor, 0) = max({d(visa['opening']['cash'])} − {d(inputs['cash_floor'])}, 0) = {d(cash)} million. This is cash above the operating reserve.",
        "Plus eligible liquid securities": f"Eligible securities = {d(securities)} million. The bridge adds these assets to operating value.",
        "Less other claims": f"Other claims deduction = −1 × legacy legal claim = −{d(claims)} million. The bridge deducts this claim from shareholder value.",
        "Equity value": f"Equity = EV − debt + excess cash + securities − other claims = {d(ev)} − {d(debt)} + {d(cash)} + {d(securities)} − {d(claims)} = {d(equity)} million. This is the estimated value attributable to shareholders.",
        "Diluted economic shares": f"Diluted shares = shares × (1 + incremental dilution) = {inputs['shares']:,.4f} × (1 + {inputs['incremental_dilution']:.4%}) = {shares:,.4f} million. The denominator includes modeled dilution.",
        "Value per share": f"Value per share = equity ÷ diluted shares = {d(equity)}m ÷ {shares:,.4f}m = {d(value['per_share'])}. This is the modeled value of one Visa share.",
        "Terminal NOPAT": f"Terminal NOPAT = Year 5 NOPAT × (1 + growth) = {d(rows[-1]['NOPAT'])} × (1 + {growth:.2%}) = {d(value['terminal_nopat'])} million. This is the first steady-state year's after-tax operating profit.",
        "Terminal reinvestment rate": f"Reinvestment rate = growth ÷ terminal ROIC = {growth:.2%} ÷ {roic:.2%} = {growth / roic:.2%}. This is the share of after-tax operating profit needed to sustain growth.",
        "Terminal FCFF": f"Terminal FCFF = terminal NOPAT − reinvestment = {d(value['terminal_nopat'])} − {d(value['terminal_reinvestment'])} = {d(value['terminal_fcff'])} million. Growing the Year 5 cash flow mechanically would give {d(rows[-1]['FCFF'] * (1 + growth))} million. The terminal model replaces the final forecast year's investment and working-capital pattern with investment tied to sustainable growth and returns on capital.",
        "Terminal value": f"Terminal value = terminal FCFF ÷ (WACC − growth) = {d(value['terminal_fcff'])} ÷ ({wacc:.4%} − {growth:.2%}) = {d(value['terminal_value'])} million. This is the value of post-forecast cash flows at the end of Year {len(rows)}.",
        "Terminal PV": f"Terminal PV = terminal value ÷ (1 + WACC)^years = {d(value['terminal_value'])} ÷ (1 + {wacc:.4%})^{len(rows)} = {d(value['terminal_pv'])} million. This converts the terminal value into today's dollars.",
        "Terminal PV share": f"Terminal PV share = terminal PV ÷ EV = {d(value['terminal_pv'])} ÷ {d(ev)} = {value['terminal_share']:.2%}. A large share means the long-run assumptions drive much of the estimate.",
        "Risk-free rate": f"Risk-free rate = {capital['risk_free']:.2%}. The reference case uses the dated Treasury yield. A research override is a model assumption.",
        "Equity risk premium": f"Equity risk premium = {capital['erp']:.2%}. The model multiplies it by beta to estimate the extra return shareholders require.",
        "Share dilution": f"Incremental dilution = {inputs['incremental_dilution']:.2%}. The model adds this assumption to the economic share count.",
        "Debt principal": f"Debt principal = {d(debt)} million. The reference case uses the contractual principal as the debt market value proxy.",
        "WACC": f"Cost of equity = {capital['risk_free']:.2%} + {capital['beta']:.2f} × {capital['erp']:.2%} = {capital['cost_equity']:.2%}. After-tax cost of debt = {capital['marginal_cost_debt']:.2%} × (1 − {capital['tax_rate']:.2%}) = {capital['marginal_cost_debt'] * (1-capital['tax_rate']):.2%}. WACC = {capital['equity_weight']:.2%} × {capital['cost_equity']:.4%} + {capital['debt_weight']:.2%} × {capital['marginal_cost_debt'] * (1-capital['tax_rate']):.4%} + {inputs['wacc_shift']:.2%} = {wacc:.2%}. Higher rates reduce the value of future cash.",
    }


def operating_provenance(visa, columns):
    rows = pro_forma(visa)
    wacc = visa["wacc"]["wacc"]
    prior = visa["opening"]["revenue_runrate"]
    formulas = {}
    prior_statement = visa["opening"]
    for year, (row, column) in enumerate(zip(rows, columns), 1):
        d = dollars
        ebit, taxes, revenue = (row[name] for name in ("Operating income", "Taxes", "Revenue"))
        statement = visa["statements"][year - 1]
        expense = sum(statement[key] for key in COSTS)
        formulas.update({
            ("Revenue", column): f"Net revenue = gross revenue − client incentives = {d(statement['gross_revenue'])} − {d(statement['incentives'])} = {d(revenue)} million. This is sales after incentives.",
            ("Operating income", column): f"Operating income = revenue − cash operating expenses − litigation − D&A = {d(revenue)} − {d(expense)} − {d(statement['litigation'])} − {d(row['D&A'])} = {d(ebit)} million. This is operating profit before interest and taxes.",
            ("Taxes", column): f"Operating taxes = max(operating income, 0) × tax rate = max({d(ebit)}, 0) × {visa['inputs']['tax_rate']:.2%} = {d(taxes)} million. These are modeled taxes on operating profit.",
            ("D&A", column): f"D&A = depreciation + amortization = {d(statement['depreciation'])} + {d(statement['amortization'])} = {d(row['D&A'])} million. These charges spread past asset spending over time.",
            ("Capex", column): f"Capital spending = revenue × capital spending ratio = {d(revenue)} × {visa['inputs']['capex_ratio']:.2%} = {d(row['Capex'])} million. This is modeled spending on long-lived assets.",
            ("Change in NWC", column): f"Change in working capital = closing NWC − opening NWC = {d(nwc(statement))} − {d(nwc(prior_statement))} = {d(row['Change in NWC'])} million. A negative change releases cash.",
            ("Growth", column): f"Revenue growth = current revenue ÷ prior revenue − 1 = {d(revenue)} ÷ {d(prior)} − 1 = {row['Growth']:.2%}. This is the year's modeled sales growth.",
            ("Margin", column): f"Operating margin = operating income ÷ revenue = {d(ebit)} ÷ {d(revenue)} = {row['Margin']:.2%}. This is the operating profit earned per dollar of sales.",
            ("NOPAT", column): f"NOPAT = operating income − operating taxes = {d(ebit)} − {d(taxes)} = {d(row['NOPAT'])} million. This is after-tax operating profit.",
            ("FCFF", column): f"FCFF = NOPAT + D&A − capex − change in working capital = {d(row['NOPAT'])} + {d(row['D&A'])} − {d(row['Capex'])} − ({d(row['Change in NWC'])}) = {d(row['FCFF'])} million. This is cash operations generate for all investors.",
            ("Discount factor", column): f"Discount factor = 1 ÷ (1 + WACC)^year = 1 ÷ (1 + {wacc:.4%})^{year} = {row['Discount factor']:.4f}. This scales future cash to today's dollars.",
            ("PV", column): f"Present value = FCFF × discount factor = {d(row['FCFF'])} × {row['Discount factor']:.8f} = {d(row['PV'])} million. This is what the year's free cash flow is worth today.",
        })
        prior = revenue
        prior_statement = statement
    return formulas


POPOVER_SCRIPT = r"""
<style>
.number-note { border: 0; padding: 0; color: inherit; background: transparent;
  font: inherit; text-align: inherit; text-decoration: underline dotted;
  text-underline-offset: .22em; cursor: help; }
#number-provenance { position: fixed; z-index: 100000; max-width: min(440px, calc(100vw - 16px));
  max-height: calc(100vh - 16px); overflow: auto; padding: 12px 16px; border-radius: 8px;
  border: 1px solid #ad8334; background: #26241f; color: #fff8eb;
  box-shadow: 0 4px 20px #0005; pointer-events: none; white-space: pre-line; font: 14px/1.45 system-ui; }
#number-provenance.is-pinned { pointer-events: auto; }
#number-provenance a { display: block; margin-top: 6px; color: #f4ce82; }
</style>
<script>
if (!window.capstoneNumberNotes) {
  window.capstoneNumberNotes = true;
  const notes = '.number-note';
  let active, pinned;
  function hide() {
    if (active) active.removeAttribute('aria-describedby');
    document.getElementById('number-provenance')?.remove();
    active = pinned = null;
  }
  function show(button) {
    if (active !== button) hide();
    active = button;
    let panel = document.getElementById('number-provenance');
    if (!panel) {
      panel = document.createElement('div');
      panel.id = 'number-provenance';
      panel.setAttribute('role', 'tooltip');
      panel.textContent = button.dataset.formula;
      if (button.dataset.sourceUrl) {
        const link = document.createElement('a');
        link.href = button.dataset.sourceUrl;
        link.textContent = button.dataset.source;
        link.target = '_blank';
        link.rel = 'noopener';
        panel.append(link);
      } else {
        panel.append(document.createTextNode('\n' + button.dataset.source));
      }
      document.body.append(panel);
      button.setAttribute('aria-describedby', panel.id);
    }
    const rect = button.getBoundingClientRect();
    panel.style.left = Math.max(8, Math.min(rect.left, innerWidth - panel.offsetWidth - 8)) + 'px';
    panel.style.top = Math.max(8, Math.min(
      rect.bottom + panel.offsetHeight + 16 <= innerHeight ? rect.bottom + 8 : rect.top - panel.offsetHeight - 8,
      innerHeight - panel.offsetHeight - 8)) + 'px';
  }
  document.addEventListener('pointerover', e => {
    const button = e.target.closest(notes);
    if (button && !pinned && e.pointerType !== 'touch') show(button);
  });
  document.addEventListener('pointerout', e => {
    const button = e.target.closest(notes);
    if (button && !pinned && active === button && document.activeElement !== button) hide();
  });
  document.addEventListener('focusin', e => {
    const button = e.target.closest(notes);
    if (button) show(button);
    else if (!e.target.closest('#number-provenance')) hide();
  });
  document.addEventListener('click', e => {
    const button = e.target.closest(notes);
    if (button && pinned === button) hide();
    else if (button) {
      show(button);
      pinned = button;
      document.getElementById('number-provenance').classList.add('is-pinned');
    }
    else if (!e.target.closest('#number-provenance')) hide();
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') hide(); });
  window.addEventListener('scroll', e => {
    if (e.target.closest?.('#number-provenance')) return;
    if (active?.isConnected && active.getClientRects().length && (pinned || active.matches(':hover, :focus'))) show(active);
    else if (active) hide();
  }, true);
  window.addEventListener('resize', () => { if (active) show(active); });
}
</script>
"""


def projection_provenance(rows, mix, inputs):
    annual, volatility = mix["expected_return"], mix["volatility"]
    formulas = {}
    d = dollars
    for row in rows:
        year = row["Year"]
        start, gain, withdrawal, end = (
            d(row[name]) for name in ("Starting balance", "Return dollars", "Withdrawals", "Ending balance")
        )
        formulas.update({
            (year, "Starting balance"): f"Starting balance = {start}. This is the {'initial account balance' if year == 1 else 'previous year’s ending balance'}.",
            (year, "Return dollars"): f"Return dollars = starting balance × annual return = {start} × {annual:.5%} = {gain}. This illustrates how much the portfolio earns before the withdrawal.",
            (year, "Withdrawals"): f"Withdrawal = min(scheduled withdrawal, max(0, starting balance + return)) = min({d(inputs['withdrawal'])}, max(0, {start} + {gain})) = {withdrawal}. Withdrawals are limited to the available balance.",
            (year, "Ending balance"): f"Ending balance = max(0, starting balance + return − withdrawal) = max(0, {start} + {gain} − {withdrawal}) = {end}. This is the central illustration after paying the withdrawal.",
            (year, "Low"): f"Lower illustration = ending balance × exp(−volatility × √year) = {end} × exp(−{volatility:.5%} × √{year}) = {d(row['Low'])}. This shows the lower edge of the illustrative range.",
            (year, "High"): f"Upper illustration = ending balance × exp(volatility × √year) = {end} × exp({volatility:.5%} × √{year}) = {d(row['High'])}. This shows the upper edge of the illustrative range.",
        })
    return formulas


def allocation_provenance(mix, estimates, size):
    vehicles = estimates["vehicles"]
    formulas = {}
    terms = []
    for (ticker, annual, _), weight in zip(vehicles, mix["weights"]):
        terms.append(f"{weight:.2%} × {annual:.5%}")
        formulas[ticker, "Weight"] = (
            f"Portfolio weight = assigned dollars ÷ account size = {dollars(size * weight)} "
            f"÷ {dollars(size)} = {weight:.2%}. The optimizer tests allocations on its five-point weight grid."
        )
        formulas[ticker, "Allocation"] = (
            f"Dollars in {ticker} = account size × fund weight = {dollars(size)} × {weight:.2%} "
            f"= {dollars(size * weight)}. This is the amount assigned to the holding."
        )
    formulas["Annual return", "Estimate"] = (
        f"Portfolio return = sum of weights × fund returns = {' + '.join(terms)} = "
        f"{mix['expected_return']:.5%}. This is the annualized average from the selected history."
    )
    covariance = covariance_matrix(vehicles, estimates["correlations"])
    risk_terms = [
        f"{left:.2%} × {right:.2%} × {covariance[i][j]:.7f}"
        for i, left in enumerate(mix["weights"]) for j, right in enumerate(mix["weights"])
        if left and right
    ]
    formulas["Annual volatility", "Estimate"] = (
        f"Annual volatility = √(sum of weight pairs × annual covariances) = "
        f"√({' + '.join(risk_terms)}) = {mix['volatility']:.5%}. "
        "This estimates the historical size of year-to-year fluctuations."
    )
    reserve_terms = [f"{weight:.2%}" for (ticker, _, _), weight in zip(vehicles, mix["weights"])
                     if ticker == "SGOV"]
    formulas["SGOV reserve", "Estimate"] = (
        f"Treasury bill reserve = SGOV weight = {' + '.join(reserve_terms) or '0%'} "
        f"= {mix['reserve_weight']:.2%}. This is the share assigned to the short-term Treasury reserve."
    )
    return formulas


def ceiling_provenance(result, inputs):
    price, base, low, high, cap = (result[key] for key in ("price", "value", "low", "high", "cap"))
    limit = min(inputs["maximum"] / 100, .07)
    hurdle = base * (1 - inputs["discount"] / 100)
    if not result["portfolio_passes"]:
        return f"Visa ceiling = 0.00% because the ETF screen failed at the {inputs['target']:.2f}% return target."
    if price >= high or price >= hurdle:
        return (f"Visa ceiling = 0.00%. The {dollars(price)} comparison price reaches or exceeds "
                f"the high value {dollars(high)} or the adjusted base hurdle {dollars(hurdle)}.")
    if price < low:
        return (f"Visa ceiling = min(trial maximum, issuer cap) = min({inputs['maximum']:.2f}%, 7.00%) "
                f"= {cap:.2%}. The comparison price {dollars(price)} is below the low case {dollars(low)}.")
    return (f"Visa ceiling = trial limit × (1 − price ÷ base) = {limit:.2%} × "
            f"(1 − {dollars(price)} ÷ {dollars(base)}) = {cap:.2%}. "
            "This is the maximum direct Visa weight eligible for further research.")


def correlation_provenance(history_months):
    path = Path(__file__).resolve().parent / "data/prices-with-visa.csv"
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.reader(file)
        names = next(reader)[1:]
        prices = [[float(value) for value in row[1:]] for row in reader][-history_months - 1:]
    returns = [[end / beginning - 1 for beginning, end in zip(first, second)]
               for first, second in zip(prices, prices[1:])]
    centered = []
    for column in zip(*returns):
        average = mean(column)
        centered.append([value - average for value in column])
    formulas = {}
    for name, left in zip(names, centered):
        left_squares = sum(value * value for value in left)
        for other, right in zip(names, centered):
            right_squares = sum(value * value for value in right)
            products = sum(a * b for a, b in zip(left, right))
            coefficient = products / sqrt(left_squares * right_squares)
            formulas[name, other] = (
                f"Correlation of {name} and {other} = sum of paired return deviations ÷ "
                f"√(left squared deviations × right squared deviations) = {products:.7f} ÷ "
                f"√({left_squares:.7f} × {right_squares:.7f}) = {coefficient:.3f}. "
                "Values near one indicate that both assets tended to move together."
            )
    return formulas
