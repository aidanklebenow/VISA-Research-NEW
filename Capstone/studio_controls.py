"""The original case and editable research assumptions."""
import streamlit as st

from help_text import help_for
from studio_analysis import pro_forma
from studio_ui import FUNDS, literal_currency, money, pct, share
from studio_scenarios import ORIGINAL, PRESETS, original_settings, describe_change




def reset():
    revision = st.session_state.get("studio_revision", 0)
    st.session_state.clear()
    st.session_state["studio_revision"] = revision + 1


def go_to_tab(tab, anchor=None):
    st.session_state["studio_revision"] = st.session_state.get("studio_revision", 0) + 1
    st.session_state["studio_tab_target"] = tab
    st.session_state["studio_scroll_target"] = anchor


def apply_preset(name=None):
    name = name or st.session_state["scenario_name"]
    fields = set(original_settings())
    fields.update(("cash_expense_shift", "terminal_growth", "funds", "sleeve", "select_preview_weight"))
    fields.update(f"{kind}_{year}" for kind in ("growth", "margin") for year in range(1, 6))
    fields.update(f"limit_{ticker}" for ticker in tuple(FUNDS)[:-1])
    for key in fields - {"appearance"}:
        st.session_state.pop(key, None)
    st.session_state.update(PRESETS[name].changes)
    if name == "Visa on sale":
        st.session_state["select_preview_weight"] = True
    if not st.session_state.get("scenario_name") == name:
        st.session_state["scenario_name"] = name


def controls(visa):
    original = ORIGINAL
    changes = []
    def number(label, key, *, help_key=None, low=0., high=None, step=1., default=None,
               format_string=None, formatter=str):
        initial = float(original[key] if default is None else default)
        st.session_state.setdefault(key, initial)
        current = st.number_input(label, min_value=low, max_value=high,
                                  value=None, step=step,
                                  format=format_string, key=key, help=help_for(help_key or key, f"{initial:.2f}%"))
        if current is None:
            st.caption(f"Blank — using original value {formatter(initial)}")
            return initial
        if current != initial:
            changes.append(f"{label} {formatter(initial)} → {formatter(current)}")
        return current

    with st.sidebar:
        scenario = st.selectbox("Scenarios", tuple(PRESETS), key="scenario_name",
                                on_change=apply_preset)
        preset = PRESETS[scenario]
        with st.container(border=True):
            st.write(preset.for_client)
            for key, value in preset.changes.items():
                st.caption(literal_currency(describe_change(key, original_settings()[key], value)))
            st.write(preset.watch)
            if scenario == "Rates up 1%":
                st.markdown("[Locked risk-free-rate test](https://github.com/aidanklebenow/VISA-Research-NEW/blob/capstone-v3/Capstone/lab/prediction.md)")
        st.header("Model Inputs", help="Shared research inputs for the valuation, allocation, risk and projection pages.")
        st.caption("These inputs drive every page. Reset restores the original case.")
        st.button("Reset to Original Inputs", on_click=reset,
                  help="Restore the published valuation, allocation, presentation and AI form defaults.")
        with st.expander("Original case"):
            starting = f"{money(original['portfolio_size'])} starting portfolio · {money(original['withdrawal'])}/year withdrawals"
            st.write(literal_currency(starting))
            st.write("55% SGOV / 30% VTI / 15% VXUS · 60 monthly returns")
            st.write(literal_currency(f"{share(original['price'])} Visa reference price · 0.0% direct Visa"))

        with st.expander("Client & Mandate", expanded=True):
            size = number("Portfolio size ($)", "portfolio_size",
                          low=1., step=1000., format_string="%.0f", formatter=money)
            withdrawal = number("Annual withdrawal ($)", "withdrawal",
                                step=100., format_string="%.0f", formatter=money)
        def as_pct(value):
            return pct(value / 100 if value is not None else None)

        with st.expander("Visa Valuation"):
            price = number("Visa comparison price ($ per share)", "price",
                           low=.01, step=10., format_string="%.2f", formatter=share)
            overrides = {}
            assumptions = visa["inputs"]
            for field, label in (
                ("growth_shift", "Revenue growth shift (%)"),
                ("cash_expense_shift", "Cash expense ratio shift (%)"),
                ("wacc_shift", "WACC shift (%)"),
                ("terminal_growth", "Terminal growth (%)"),
            ):
                current = number(label, field, default=assumptions[field] * 100,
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
                    growth = number(f"Y{year} growth (%)", f"growth_{year}", help_key="annual_growth",
                                    low=-40., high=45., default=growth_default, step=.5,
                                    format_string="%.2f", formatter=as_pct)
                with cols[1]:
                    margin_default = round(row["Margin"] * 100, 2)
                    margin = number(f"Y{year} margin (%)", f"margin_{year}", help_key="annual_margin",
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
                             high=100., formatter=as_pct)
            discount = number("Minimum discount to base value (%)", "discount",
                              high=50., formatter=as_pct)

        with st.expander("Portfolio"):
            target = number("ETF annual return target (%)", "target",
                            high=100., step=.5, formatter=as_pct)
            volatility_limit = number("Volatility limit (%)", "volatility_limit",
                                      low=.1, high=100., step=.5, formatter=as_pct)
            reserve = number("SGOV minimum (%)", "reserve",
                             high=100., step=5., formatter=as_pct)
            window = st.selectbox("History window (months)", (60, 48, 36), key="history_months",
                                  help=help_for("history_months"))
            if window != original["history_months"]:
                changes.append(f"History window: {window} months")
            funds = tuple(FUNDS)[:-1]
            included = st.multiselect("Eligible funds", funds, default=funds, key="funds",
                                      help=help_for("funds"))
            if set(included) != set(funds):
                changes.append("Eligible funds: " + (", ".join(included) or "none"))
            limits = {}
            for fund in funds:
                value = number(f"{fund} cap (%)", f"limit_{fund}", help_key="fund_cap",
                               high=100., default=100., step=5., formatter=as_pct)
                limits[fund] = value / 100 if fund in included else 0.

        with st.expander("Display"):
            theme = st.radio("Appearance", ("Light", "Dark"), index=1, key="appearance", horizontal=True,
                             help=help_for("appearance"))

    return dict(size=size, withdrawal=withdrawal, price=price, maximum=maximum, discount=discount,
                overrides=overrides, target=target, volatility_limit=volatility_limit, reserve=reserve,
                history_months=window, fund_limits=limits if any(v != 1 for v in limits.values()) else None,
                theme=theme, changes=changes, scenario=scenario)
