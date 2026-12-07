"""The original case and editable research assumptions."""
import streamlit as st

from studio_analysis import pro_forma
from studio_ui import FUNDS, money, pct, share


ORIGINAL = {
    "portfolio_size": 100000.0, "withdrawal": 4000.0, "target": 7.5, "volatility_limit": 10.0,
    "reserve": 10.0, "price": 402.61, "maximum": 0.0, "discount": 0.0,
    "history_months": 60, "appearance": "Dark",
}


def reset():
    revision = st.session_state.get("studio_revision", 0)
    st.session_state.clear()
    st.session_state["studio_revision"] = revision + 1


def controls(visa):
    original = ORIGINAL
    changes = []

    def number(label, key, help_text, *, low=0., high=None, step=1., default=None,
               format_string=None, formatter=str):
        initial = float(original[key] if default is None else default)
        current = st.number_input(label, min_value=low, max_value=high, value=initial, step=step,
                                  format=format_string, key=key, help=help_text)
        if current != initial:
            changes.append(f"{label}: {formatter(current)}")
        return current

    with st.sidebar:
        st.header("Model Inputs", help="Shared research inputs for the valuation, allocation, risk and projection pages.")
        st.caption("These inputs drive every page. Reset restores the original case.")
        st.button("Reset to Original Inputs", on_click=reset,
                  help="Restore the published valuation, allocation, presentation and AI form defaults.")
        with st.expander("Original case"):
            st.write(f"{money(original['portfolio_size'])} starting portfolio · {money(original['withdrawal'])}/year withdrawals")
            st.write("55% SGOV / 30% VTI / 15% VXUS · 60 monthly returns")
            st.write(f"{share(original['price'])} Visa reference price · 0.0% direct Visa")

        with st.expander("Client & Mandate", expanded=True):
            size = number("Portfolio size ($)", "portfolio_size",
                          "Starting portfolio value. Changes dollar allocations and yearly balances; percentage weights stay the same.",
                          low=1., step=1000., format_string="%.0f", formatter=money)
            withdrawal = number("Annual withdrawal ($)", "withdrawal",
                                "Cash withdrawn each year in the illustration. Changes projected balances and does not enter the optimizer.",
                                step=100., format_string="%.0f", formatter=money)
        def as_pct(value):
            return pct(value / 100)

        with st.expander("Visa Valuation"):
            price = number("Visa comparison price ($ per share)", "price",
                           "Visa share price you are testing. Raising it shrinks the discount to modeled value, can lower the ceiling, and changes the growth implied by price. The financing-price assumption stays fixed.",
                           low=.01, step=10., format_string="%.2f", formatter=share)
            overrides = {}
            assumptions = visa["inputs"]
            for field, label, info in (
                ("growth_shift", "Revenue growth shift (%)", "Adds percentage points to activity and other growth in every year. Updates cash flows, DCF, sensitivity, and the Visa ceiling."),
                ("cash_expense_shift", "Cash expense ratio shift (%)", "Adds percentage points to the cash operating expense ratio in every year. Updates operating income, cash flow and modeled value."),
                ("wacc_shift", "WACC shift (%)", "Adds percentage points to the discount rate. Higher rates lower the present value of positive cash flows and may close the Visa ceiling."),
                ("terminal_growth", "Terminal growth (%)", "Annual growth after Year 5. Changes terminal cash flow and DCF; it must remain below WACC."),
            ):
                current = number(label, field, info, default=assumptions[field] * 100,
                                 low=0. if field == "terminal_growth" else -10.,
                                 high=15. if field == "terminal_growth" else 10.,
                                 step=.5, format_string="%.2f", formatter=as_pct)
                if current != assumptions[field] * 100:
                    overrides[field] = current / 100
            st.caption("Optional annual overrides. A changed year uses the entered net revenue growth or operating margin.")
            annual_growth, annual_margin = {}, {}
            for index, row in enumerate(pro_forma(visa)):
                year = index + 1
                cols = st.columns(2)
                with cols[0]:
                    growth_default = round(row["Growth"] * 100, 2)
                    growth = number(f"Y{year} growth (%)", f"growth_{year}",
                                    "Net revenue growth versus the prior annual run rate. Overrides this year when edited and flows through cash flows, the valuation and sleeve eligibility.",
                                    low=-40., high=45., default=growth_default, step=.5,
                                    format_string="%.2f", formatter=as_pct)
                with cols[1]:
                    margin_default = round(row["Margin"] * 100, 2)
                    margin = number(f"Y{year} margin (%)", f"margin_{year}",
                                    "Operating income divided by net revenue. Overrides this year when edited and changes operating income, cash flow, valuation and sleeve eligibility.",
                                    low=0., high=90., default=margin_default, step=.5,
                                    format_string="%.2f", formatter=as_pct)
                if growth != growth_default:
                    annual_growth[index] = growth / 100
                if margin != margin_default:
                    annual_margin[index] = margin / 100
            if annual_growth:
                overrides.update(annual_revenue_growth=annual_growth,
                                 annual_growth_anchor=overrides.get("growth_shift", assumptions["growth_shift"]))
            if annual_margin:
                overrides.update(annual_operating_margin=annual_margin,
                                 annual_margin_anchor=overrides.get("cash_expense_shift", assumptions["cash_expense_shift"]))

        with st.expander("Stock Sleeve"):
            maximum = number("Trial maximum direct weight (%)", "maximum",
                             "Maximum direct Visa weight for research. The valuation rule and 7% ceiling can lower it before the trial slider becomes available.",
                             high=100., formatter=as_pct)
            discount = number("Minimum discount to base value (%)", "discount",
                              "Required gap below base value. A higher requirement can shut the Visa ceiling and remove direct Visa from the trial portfolio.",
                              high=50., formatter=as_pct)

        with st.expander("Portfolio"):
            target = number("ETF annual return target (%)", "target",
                            "Minimum annual historical-return estimate for the search. Raising it can change the mix or leave no eligible portfolio.",
                            high=100., step=.5, formatter=as_pct)
            volatility_limit = number("Volatility limit (%)", "volatility_limit",
                                      "Maximum historical annual standard deviation. A tighter limit can block the recommendation and Visa ceiling.",
                                      low=.1, high=100., step=.5, formatter=as_pct)
            reserve = number("SGOV minimum (%)", "reserve",
                             "Minimum share in short-term Treasury bills. Raising it can change the mix, risk or feasibility.",
                             high=100., step=5., formatter=as_pct)
            window = st.selectbox("History window (months)", (60, 48, 36), key="history_months",
                                  help="Select the number of bundled monthly returns to use. Updates ETF and Visa estimates, correlations, risk and the illustration.")
            if window != original["history_months"]:
                changes.append(f"History window: {window} months")
            funds = tuple(FUNDS)[:-1]
            included = st.multiselect("Eligible funds", funds, default=funds, key="funds",
                                      help="Remove an ETF to force its weight to zero in the search. The 60/40 comparator keeps its fixed weights.")
            if set(included) != set(funds):
                changes.append("Eligible funds: " + (", ".join(included) or "none"))
            limits = {}
            for fund in funds:
                value = number(f"{fund} cap (%)", f"limit_{fund}",
                               f"Largest individual weight the search allows for {fund}. Tight caps can change the allocation or make the 5-point grid infeasible.",
                               high=100., default=100., step=5., formatter=as_pct)
                limits[fund] = value / 100 if fund in included else 0.

        with st.expander("Display"):
            theme = st.radio("Appearance", ("Light", "Dark"), index=1, key="appearance", horizontal=True,
                             help="Choose a light or dark palette for every page and chart. Appearance does not change any calculation.")

    return dict(size=size, withdrawal=withdrawal, price=price, maximum=maximum, discount=discount,
                overrides=overrides, target=target, volatility_limit=volatility_limit, reserve=reserve,
                history_months=window, fund_limits=limits if any(v != 1 for v in limits.values()) else None,
                theme=theme, changes=changes)
