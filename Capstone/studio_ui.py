"""Shared presentation primitives for the studio."""
from html import escape

import re
import plotly.graph_objects as go
import streamlit as st

from studio_sources import SOURCES, VIEWS, view_attribution

TITLE = "Portfolio Trust — Valuation & Allocation Studio"
DISCLOSURE = 'I used OpenAI Codex to build and test the software, Claude to plan, review and independently check my numbers, and Purdue GenAI Studio (gpt-oss:120b) inside the app for source review. The analysis and the decisions are mine. This is education, not investment advice.'
SUBTITLE = "Built by Aidan Klebenow · Purdue University · FIN 43900 Capstone"
PAGES = ("Overview", "Valuation", "Portfolio", "Add an Investment", "Projections",
         "Ask the AI", "Committee", "Methods")
FUNDS = {
    "SGOV": "Short-term U.S. Treasury bills",
    "IEF": "Intermediate U.S. Treasuries",
    "LQD": "Investment-grade corporate bonds",
    "VTI": "Broad U.S. stocks",
    "VXUS": "Broad international stocks",
    "V": "Visa common stock",
}
PALETTES = {
    "Dark": dict(bg="#171715", surface="#22211e", text="#f4eee2",
                 muted="#bdb4a4", gold="#d1ad64", line="#454037", soft="#30291d",
                 good="#a5c5a8", bad="#eba7a0"),
    "Light": dict(bg="#fbf8ef", surface="#fffdf6", text="#27241f",
                  muted="#61594d", gold="#89601e", line="#dfd5c2", soft="#f3ead7",
                  good="#306642", bad="#9b362e"),
}


def style(theme):
    p = PALETTES[theme]
    variables = ";".join(f"--studio-{name}:{value}" for name, value in p.items())
    st.html(f"<style>:root {{{variables}; color-scheme:{theme.lower()}}}</style>")
    st.html("""<style>
    [data-testid="stDialog"] [role="dialog"] {
        background:var(--studio-bg)!important;color:var(--studio-text);
        border:1px solid var(--studio-line);box-shadow:0 16px 48px #0005;
        max-width:calc(100vw - 24px);max-height:100dvh;overflow-y:auto
    }
    [data-testid="stDialog"] [role="dialog"] > div {background:var(--studio-bg)}
    [data-testid="stDialog"] :is(p, label, h2, h3, textarea, input, summary) {color:var(--studio-text)}
    [data-testid="stDialog"] :is(button, [data-baseweb="select"] > div,
      [data-baseweb="textarea"], [data-testid="stTextAreaRootElement"], details,
      [data-testid="stChatMessage"]) {
        background:var(--studio-surface);color:var(--studio-text);border-color:var(--studio-line)
    }
    [data-testid="stDialog"] :is(p, pre, code) {overflow-wrap:anywhere;white-space:pre-wrap}
    [data-testid="stDialog"] a {color:var(--studio-gold)}
    [data-testid="stDialog"] [data-baseweb="select"] > div,
    [data-testid="stDialog"] [data-baseweb="textarea"] > div,
    [data-testid="stDialog"] textarea {
        background:var(--studio-surface)!important;border-color:var(--studio-line)!important
    }
    [data-testid="stDialog"] :is([data-baseweb="select"],[data-baseweb="textarea"]) *,
    [data-testid="stDialog"] :is(summary,pre,code,[data-testid="stChatMessage"] p) {
        color:var(--studio-text)!important;-webkit-text-fill-color:var(--studio-text)!important;opacity:1!important
    }
    [data-testid="stDialog"] :is(input,textarea)::placeholder {
        color:var(--studio-muted)!important;-webkit-text-fill-color:var(--studio-muted)!important;opacity:1!important
    }
    [data-testid="stDialog"] :is(summary,pre,code) {background:var(--studio-surface)!important}
    [data-baseweb="popover"] :is([role="listbox"],[role="option"]) {
        background:var(--studio-surface)!important;color:var(--studio-text)!important;
        -webkit-text-fill-color:var(--studio-text)!important
    }
    [data-baseweb="popover"] [role="option"]:is(:hover,[aria-selected="true"]) {background:var(--studio-soft)!important}

    [data-testid="stDialog"] [data-testid="stAlert"] [data-baseweb="notification"],
    .agent-key-notice {background:var(--studio-surface);color:var(--studio-text);
        border:1px solid var(--studio-line);border-radius:8px;padding:.7rem 1rem}
    :is(.agent-answer,.agent-detail) h4 {font:600 1.08rem Georgia,serif;margin:0 0 .3rem;color:var(--studio-text)}
    :is(.agent-answer,.agent-detail) p {font-size:.92rem;line-height:1.55;margin:0;color:var(--studio-text)}
    .agent-number {color:var(--studio-gold)!important;-webkit-text-fill-color:var(--studio-gold)!important;font-weight:750}
    .agent-user-bubble {
        background:var(--studio-soft);color:var(--studio-text);
        -webkit-text-fill-color:var(--studio-text);
        border:1px solid var(--studio-line);border-radius:.75rem;
        padding:.6rem .85rem;white-space:pre-wrap;overflow-wrap:anywhere
    }
    .agent-provenance,.agent-source {color:var(--studio-muted);font-size:.78rem}
    .agent-provenance {display:block;margin:0 0 .35rem}
    .agent-source:is(:target,:focus) {outline:2px solid var(--studio-gold);outline-offset:3px;border-radius:2px}
    .agent-detail sup {vertical-align:super;font-size:.73em;line-height:0}
    .agent-citation {
        margin-inline-start:.18em;color:var(--studio-gold);
        -webkit-text-fill-color:var(--studio-gold);text-decoration:underline
    }
    .studio-chart-price {text-align:right;margin:.15rem .55rem .35rem;color:var(--studio-muted)}
    .stApp,[data-testid="stHeader"] {background:var(--studio-bg);color:var(--studio-text)}
    .stApp [data-testid="stSidebar"] {background:var(--studio-surface);border-right:1px solid var(--studio-line)}
    .stApp :is(h1,h2,h3,p,li,label,small,summary,th,td,input,textarea) {color:var(--studio-text)}
    .stApp :is(h1,h2,h3) {font-family:Georgia,"Times New Roman",serif;font-weight:500;letter-spacing:-.025em}
    .stApp h1 {font-size:clamp(2.05rem,4vw,3.45rem);line-height:1.08;padding:0}
    .stApp h2 {font-size:clamp(1.55rem,2.5vw,2.15rem);padding:0}
    .stApp h3 {font-size:1.35rem;padding:0}
    .stApp, .stApp [data-testid="stSidebar"] {font-family:Inter,"Segoe UI",system-ui,sans-serif}
    .stApp [data-testid="stCaptionContainer"] p {color:var(--studio-muted);font-size:.84rem}
    .stApp a {color:var(--studio-gold)}
    .stApp :is([data-testid="stMainBlockContainer"],[data-testid="stSidebarContent"]) {min-width:0}
    .stApp [data-testid="stMainBlockContainer"] {max-width:1440px;padding-top:3.3rem;padding-bottom:3rem}
    .stApp :is([data-testid="stMetric"],[data-testid="stExpander"] details) {
        background:var(--studio-surface);border:1px solid var(--studio-line);border-radius:12px
    }
    .stApp :is(.st-key-overview_analyst_card,.st-key-ai_analyst_card) {
        background:var(--studio-surface);border-radius:12px
    }
    .stApp [data-testid="stMetric"] {padding:1rem 1.1rem;min-height:110px}
    .stApp [data-testid="stMetricValue"] {font-size:clamp(1.35rem,2vw,2rem);font-variant-numeric:tabular-nums}
    .stApp [data-testid="stMetricValue"],.stApp [data-testid="stMetricValue"] > div {color:var(--studio-gold)}
    .stApp [data-testid="stMetricLabel"] p {font-size:.83rem;font-weight:600}
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .number-kpi)
      > [data-testid="stElementContainer"]:has([data-testid="stMetric"]) {display:none}
    .number-kpi {min-height:110px; padding:.85rem 1rem; border-radius:10px;
      border:1px solid var(--studio-line); background:var(--studio-surface)}
    .number-kpi strong {font-size:.83rem; display:block}
    .number-kpi .number-note {font-size:clamp(1.35rem,2vw,2rem);color:var(--studio-gold);
      font-variant-numeric:tabular-nums; display:block; margin:.18rem 0 .35rem}
    .number-kpi span {display:block; font-size:.82rem; color:var(--studio-muted)}
    .stApp :is(button,summary,[data-testid="stCodeBlock"] pre) {
        background:var(--studio-surface);color:var(--studio-text);border-color:var(--studio-line)
    }
    .stApp :is([data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="textarea"],
        [data-baseweb="select"] > div) {
        background:var(--studio-surface);color:var(--studio-text)
    }
    .stApp :is([data-baseweb="input"],[data-baseweb="textarea"],[data-baseweb="select"] > div) {
        border:1px solid var(--studio-line);border-radius:8px;min-height:40px;box-shadow:none
    }
    .stApp :is([data-baseweb="input"],[data-baseweb="textarea"],[data-baseweb="select"] > div):focus-within {
        border-color:var(--studio-gold)
    }
    .stApp :is([data-baseweb="input"],[data-baseweb="textarea"],[data-baseweb="select"]) :is(input,textarea),
    .stApp [data-baseweb="input"] [data-baseweb="base-input"],
    .stApp [data-baseweb="select"] [data-baseweb="input"] {
        background:transparent;border:0;box-shadow:none;color:var(--studio-text);min-height:0
    }
    .stApp :is([data-baseweb="input"],[data-baseweb="select"]) :is(button,[role="button"]) {
        background:transparent;color:var(--studio-muted);box-shadow:none
    }
    .stApp :is([data-baseweb="input"],[data-baseweb="select"]) :is(button,[role="button"]):hover {
        color:var(--studio-gold);background:transparent
    }
    .stApp [data-baseweb="select"] :is(svg,[data-baseweb="tag"] > div) {
        background:transparent;color:var(--studio-muted)
    }
    .stApp [data-baseweb="tag"] {
        background:var(--studio-soft);color:var(--studio-text);border:1px solid var(--studio-line)
    }
    .stApp [data-testid="stNumberInput"] [data-baseweb="input"] button[aria-label*="clear" i] {
        color:var(--studio-muted);background:transparent;border:0
    }
    /* Streamlit's current fields use React Aria. Style the frame once and leave its controls clear. */
    .stApp :is([data-testid="stNumberInputContainer"],
        [data-testid="stTextInputRootElement"],[data-testid="stTextAreaRootElement"],
        [data-testid="stTextInput"] .react-aria-TextField > div:has(> input),
        [data-testid="stSelectbox"] .react-aria-ComboBox > div:has(> input),
        [data-testid="stMultiSelect"] .react-aria-ComboBox > [role="group"],
        [data-testid="stChatInput"] > div:has(textarea)) {
        background:var(--studio-surface);color:var(--studio-text);
        border:1px solid var(--studio-line);border-radius:8px;min-height:40px;box-shadow:none
    }
    .stApp :is([data-testid="stNumberInputContainer"],[data-testid="stTextInputRootElement"],
        [data-testid="stTextAreaRootElement"],[data-testid="stTextInput"] .react-aria-TextField > div:has(> input),
        [data-testid="stSelectbox"] .react-aria-ComboBox > div:has(> input),
        [data-testid="stMultiSelect"] .react-aria-ComboBox > [role="group"],
        [data-testid="stChatInput"] > div:has(textarea)):focus-within {
        border-color:var(--studio-gold)
    }
    .stApp :is([data-testid="stNumberInputContainer"],[data-testid="stTextInput"],
        [data-testid="stTextArea"],[data-testid="stSelectbox"],[data-testid="stMultiSelect"],
        [data-testid="stChatInput"]) :is(input,textarea) {
        background:transparent;color:var(--studio-text);border:0;box-shadow:none
    }
    .stApp :is(input,textarea)::placeholder {color:var(--studio-muted)}
    .stApp :is([data-testid="stNumberInputContainer"],[data-testid="stTextInputRootElement"],
        [data-testid="stSelectbox"] .react-aria-ComboBox,
        [data-testid="stMultiSelect"] .react-aria-ComboBox,
        [data-testid="stChatInput"] > div) button {
        background:transparent;color:var(--studio-muted);border:0;box-shadow:none
    }
    .stApp :is([data-testid="stNumberInputContainer"],[data-testid="stTextInputRootElement"],
        [data-testid="stSelectbox"] .react-aria-ComboBox,
        [data-testid="stMultiSelect"] .react-aria-ComboBox,
        [data-testid="stChatInput"] > div) button:hover {color:var(--studio-gold);background:transparent}
    .stApp [data-testid="stMultiSelectTagsContainer"] > [role="group"] > span {
        background:var(--studio-soft);color:var(--studio-text)
    }
    .react-aria-Popover :is([role="listbox"],[role="option"]) {background:var(--studio-surface);color:var(--studio-text)}
    .react-aria-Popover [role="option"]:is(:hover,[data-focused]) {background:var(--studio-soft);color:var(--studio-gold)}
    .stApp [data-baseweb="popover"] :is([role="listbox"],[role="option"]) {
        background:var(--studio-surface);color:var(--studio-text)
    }
    .stApp button:hover, .stApp [data-baseweb="popover"] [role="option"]:hover {background:var(--studio-soft);color:var(--studio-gold)}
    [data-testid="stDialog"] [data-testid="stSelectbox"] :is(.react-aria-ComboBox, [role="group"], div:has(> input)),
    [data-testid="stDialog"] [data-testid="stSelectbox"] input,
    [data-testid="stDialog"] [data-testid="stTextArea"] :is(.react-aria-TextField, textarea) {
        background:var(--studio-surface)!important;color:var(--studio-text)!important;
        -webkit-text-fill-color:var(--studio-text)!important;opacity:1!important
    }
    .react-aria-Popover :is([role="listbox"],[role="option"]) {
        background:var(--studio-surface)!important;color:var(--studio-text)!important;
        -webkit-text-fill-color:var(--studio-text)!important
    }
    .react-aria-Popover [role="option"] * {color:inherit!important;-webkit-text-fill-color:currentColor!important}
    .react-aria-Popover [role="option"]:is(:hover,[data-focused],[aria-selected="true"]) {
        background:var(--studio-soft)!important
    }
    [data-testid="stSelectboxVirtualDropdown"],
    [data-testid="stSelectboxVirtualDropdown"] [role="option"] {
        background:var(--studio-surface)!important;color:var(--studio-text)!important;
        -webkit-text-fill-color:var(--studio-text)!important;opacity:1!important
    }
    [data-testid="stSelectboxVirtualDropdown"] [role="option"] * {
        color:inherit!important;-webkit-text-fill-color:currentColor!important
    }
    [data-testid="stSelectboxVirtualDropdown"] [role="option"]:is(:hover,[aria-selected="true"]) {
        background:var(--studio-soft)!important
    }
    .stApp [data-testid="stTooltipIcon"] button[aria-label^="Help for"] {
        display:inline-grid;place-items:center;width:1.25rem;height:1.25rem;padding:0;
        border:0;border-radius:50%;background:transparent;color:var(--studio-gold)
    }
    .stApp [data-testid="stTooltipIcon"] button[aria-label^="Help for"] svg {display:none}
    .stApp [data-testid="stTooltipIcon"] button[aria-label^="Help for"]::before {content:"ⓘ";font:600 1rem/1 system-ui,sans-serif}
    .stApp [data-testid="stTooltipIcon"] button[aria-label^="Help for"]:is(:hover,:focus-visible),
    .studio-table abbr:is(:hover,:focus-visible) {background:var(--studio-soft);color:var(--studio-gold)}
    .stApp [data-testid="stAlert"] {border-left:2px solid var(--studio-gold)}
    .stApp [data-baseweb="notification"], .stApp [data-testid="stAlertContainer"] {background:var(--studio-soft);color:var(--studio-text)}
    .stApp [data-testid="stCodeBlock"],.stApp [data-testid="stCodeBlock"] :is(pre,code) {
        background:var(--studio-surface)!important;color:var(--studio-text)!important
    }
    .stApp [role="tablist"] {gap:.15rem;overflow-x:auto;border-bottom:1px solid var(--studio-line)}
    .stApp [role="tab"] {background:transparent;padding:.55rem .48rem;white-space:nowrap}
    .stApp [role="tab"][aria-selected="true"] p {color:var(--studio-gold);font-weight:700}
    .stApp [data-testid="stTabContent"] {padding-top:1rem}
    .stApp [class*="st-key-guide-"]:has(.studio-guide-question) {
        border:1px solid var(--studio-line);border-left:4px solid var(--studio-gold);
        border-radius:12px;background:var(--studio-surface);padding:.35rem .9rem .5rem 1rem;
        gap:0;box-shadow:0 8px 24px #0001;
    }
    .stApp [class*="st-key-guide-"]:has(.studio-guide-question),
    .stApp [data-testid="stHtml"]:has(.studio-guide-row) {width:100%;min-width:0}
    .studio-guide-row {display:grid;width:100%;grid-template-columns:140px minmax(0,1fr);
        align-items:center;gap:.65rem;padding:.52rem 0}
    .studio-guide-label {display:flex;align-items:center;gap:.55rem;white-space:nowrap;
        color:var(--studio-muted);font-size:.68rem;font-weight:700;letter-spacing:.065em;text-transform:uppercase}
    .studio-guide-label > svg {flex:0 0 1.75rem;width:1.75rem;height:1.75rem;padding:.24rem;
        color:var(--studio-gold);background:var(--studio-soft);border-radius:8px}
    .studio-guide-content {min-width:0}
    .studio-guide-row p {margin:0;font-size:.89rem;line-height:1.35}
    .studio-guide-question p {font:500 clamp(1.15rem,1.48vw,1.55rem)/1.18 Georgia,serif}
    .stApp [class*="st-key-guide-action-"] > [data-testid="stElementContainer"]:has(.studio-guide-try) {
        flex:1 1 0;min-width:0
    }
    @media(min-width:1100px) {.studio-guide-question p {white-space:nowrap}}
    @media(max-width:600px) {.studio-guide-row {grid-template-columns:minmax(0,1fr);gap:.25rem}}
    .studio-guide-now, .stApp [class*="st-key-guide-action-"],
    .stApp [class*="st-key-guide-tools-"] {border-top:1px solid var(--studio-line)}
    .studio-guide-chips {display:flex;flex-wrap:wrap;gap:.3rem .42rem;margin:.32rem 0 .26rem}
    .studio-guide-chips strong {color:var(--studio-gold);background:var(--studio-soft);
        border:1px solid var(--studio-line);border-radius:100px;padding:.17rem .58rem;
        font-size:.82rem;line-height:1.35;white-space:nowrap;font-variant-numeric:tabular-nums}
    .stApp [class*="st-key-guide-try-"] button {min-height:1.85rem;width:1.9rem;
        border-radius:50%;padding:0;color:var(--studio-gold);background:var(--studio-soft)}
    .stApp [class*="st-key-guide-try-"] button p {color:inherit;font-weight:700}
    .stApp [class*="st-key-guide-tools-"] {padding:.2rem 0 0 2.35rem}
    .stApp [class*="st-key-guide-tools-"] button {min-height:1.75rem;padding:.15rem .5rem}
    .stApp [class*="st-key-guide-tools-"] button p {color:var(--studio-muted);font-size:.77rem}
    .stApp .st-key-top_ask_ai {width:fit-content!important;margin-left:auto}
    .stApp .st-key-top_ask_ai button {
        display:flex;align-items:center;gap:.55rem;padding:.16rem .35rem .16rem .16rem;
        background:transparent;border:1px solid transparent;border-radius:100px;
        color:var(--studio-gold);font-weight:700;white-space:nowrap;min-height:3rem;
    }
    .stApp .st-key-top_ask_ai button p {color:inherit}
    .stApp .st-key-top_ask_ai button:hover {border-color:var(--studio-line);background:var(--studio-soft)}
    .stApp .st-key-top_ask_ai button:focus-visible {outline:2px solid var(--studio-gold);outline-offset:2px}
    .stApp .st-key-top_ask_ai button::before {
        content:"";display:block;flex:0 0 2.55rem;width:2.55rem;height:2.55rem;border-radius:50%;
        border:1px solid #d1ad64;box-shadow:0 0 .65rem #d1ad6459;
        background:#24211b center / 1.65rem no-repeat url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32' fill='none' stroke='%23d1ad64' stroke-width='1.65' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='7' y='10' width='18' height='14' rx='4'/%3E%3Cpath d='M16 10V6m-9 9H4v5h3m18-5h3v5h-3M11 27h10'/%3E%3Ccircle cx='16' cy='4.7' r='1.1'/%3E%3Cpath d='M11 17h2l2-2 2 4 2-2h2'/%3E%3C/svg%3E");
        animation:studio-assistant-glow 5s ease-in-out infinite;
    }
    @keyframes studio-assistant-glow {
        0%, 70%, 100% {transform:translateY(0);box-shadow:0 0 .65rem #d1ad6459}
        35% {transform:translateY(-2px);box-shadow:0 0 .95rem #d1ad6480}
    }
    @media (prefers-reduced-motion: reduce) {
        .stApp .st-key-top_ask_ai button::before {animation:none}
    }
    .studio-hero {border-bottom:1px solid var(--studio-line);padding:.35rem 0 .85rem;margin-bottom:.15rem}
    .studio-hero p {margin:.65rem 0 0;color:var(--studio-muted);font-size:.88rem}
    .studio-hero h1 {max-width:950px}
    .studio-hero h1 span {display:block;font-size:.63em;letter-spacing:-.01em;color:var(--studio-gold);margin-top:.18rem}
    .studio-flow {display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:.65rem;margin:.5rem 0}
    .studio-flow div {padding:.85rem;border:1px solid var(--studio-line);border-radius:10px;background:var(--studio-surface)}
    .studio-flow strong {color:var(--studio-gold);display:block;font-size:.88rem}
    .studio-flow span {font-size:.8rem;color:var(--studio-muted)}
    .studio-status {margin:.2rem 0;font-size:.86rem;color:var(--studio-muted)}
    .studio-status .pass {color:var(--studio-good)} .studio-status .fail {color:var(--studio-bad)}
    .studio-table {border:1px solid var(--studio-line);border-radius:10px;overflow-x:auto}
    .studio-table table {width:100%;border-collapse:collapse;background:var(--studio-surface);font-size:.86rem}
    .studio-table th,.studio-table td {text-align:left;padding:.55rem .7rem;border-bottom:1px solid var(--studio-line)}
    .studio-table th {background:var(--studio-soft);font-weight:650}
    .studio-table tr:last-child td {border-bottom:0}
    .studio-table td:not(:first-child) {font-variant-numeric:tabular-nums}
    .studio-table abbr {text-decoration:none;color:var(--studio-gold);cursor:help;margin-left:.2rem}
    .studio-table abbr:focus-visible {outline:1px solid var(--studio-gold)}
    .studio-table td.studio-notable {box-shadow:inset 0 0 0 1px var(--studio-gold)}
    .studio-table .studio-flag {color:var(--studio-gold);margin-left:.3rem;white-space:nowrap}
    .studio-table .studio-row-help {margin:0 .35rem 0 0}
    .studio-table .studio-group {text-align:center}
    .stApp footer {display:none}
    @media(max-width:640px) {
        .stApp [data-testid="stMainBlockContainer"] {padding:3.15rem 1rem 2rem}
        .stApp [data-testid="stMetric"] {min-height:90px;padding:.75rem}
    }
    </style>""")


def hero():
    brand, product = TITLE.split(" — ", 1)
    st.html(f'<header class="studio-hero"><h1 aria-label="{escape(TITLE)}">{escape(brand)}'
            f' <span>{escape(product)}</span></h1><p>{escape(SUBTITLE)}</p>'
            '<p>All values in U.S. dollars (USD)</p></header>')


def pct(value):
    return f"{value:.1%}" if value is not None else "—"


def literal_currency(text):
    """Keep dollar amounts literal in Streamlit Markdown surfaces."""
    return text.replace("$", r"\$")


def money(value):
    if value is None:
        return "—"
    return ("−" if value < 0 else "") + f"${abs(value):,.0f}"


def share(value):
    return f"${value:,.2f}" if value is not None else "—"


def number_note(value, formula, source_key):
    sources = () if isinstance(source_key, tuple) else VIEWS.get(source_key, ("", ()))[1]
    if isinstance(source_key, tuple):
        source, url = source_key
    elif sources:
        _, provider, url, date, _ = SOURCES[sources[0]]
        source = f"{provider} · {date}"
    else:
        url = ""
        source = "Model assumption — see Methods"
    return (f'<button type="button" class="number-note" data-formula="{escape(formula)}" '
            f'data-source="{escape(source)}" data-source-url="{escape(url)}">{escape(str(value))}</button>')


def kpi(label, value, help_text, column=st, *, formula=None, source=None):
    if formula and value != "—":
        panel = column.container()
        panel.metric(label, value, help=formula)
        panel.html(f'<div class="number-kpi"><strong>{escape(label)}</strong>'
                   f'{number_note(value, formula, source or label)}<span>{escape(help_text)}</span></div>')
    else:
        column.metric(label, value, help=help_text)
    if source:
        column.caption(f"Source: [{source[0]}]({source[1]})")
    else:
        column.caption(view_attribution(label, limit=1))


def table_markup(rows, help_by_column, *, key, link_column=None, row_help=None, flags=None, group_title=None, formulas=None, source_key=None):
    columns = tuple(rows[0])
    escaped_group = escape(group_title) if group_title else None

    def tooltip(description, symbol="ⓘ", css_class=""):
        note = escape(description)
        return f'<abbr class="{css_class}" title="{note}" aria-label="{note}" tabindex="0">{symbol}</abbr>'

    def header(name):
        note = "" if row_help is not None else " " + tooltip(help_by_column[name])
        return f'<th scope="col">{escape(name)}{note}</th>'

    headers = "".join(header(name) for name in columns)
    if escaped_group:
        headers = (f'<tr><th></th><th class="studio-group" colspan="{len(columns)-1}" '
                   f'scope="colgroup">{escaped_group}</th></tr><tr>{headers}</tr>')
    else:
        headers = f"<tr>{headers}</tr>"

    def cell(row, name):
        raw = row[name]
        value = escape(str(raw))
        formula = (formulas or {}).get((row[columns[0]], name))
        if name == link_column:
            value = f'<a href="{value}" target="_blank" rel="noopener">Open source</a>'
        if name == columns[0] and row_help is not None:
            description = row_help.get(raw, row_help.get("*", ""))
            icon = tooltip(description, css_class="studio-row-help") if description else ""
            if formula:
                value = number_note(raw, formula, source_key or key)
            return f'<th scope="row">{icon}{value}</th>'
        flag = (flags or {}).get((row[columns[0]], name))
        if formula or re.fullmatch(r"[+−-]?\$?[+−-]?[0-9,.]+(?:%|m shares)?", str(raw)):
            label = row[columns[0]] if name != columns[0] and row_help is not None else name
            description = (row_help or {}).get(label, help_by_column.get(name, ""))
            note = formula or f"{label} = {raw}. {description}"
            source = label if label in VIEWS else source_key or key
            value = number_note(raw, f"{note} {flag or ''}".strip(), source)
        if flag:
            value += tooltip(flag, symbol="◇" if raw != "Invalid" else "×", css_class="studio-flag")
            css = "studio-notable" if raw != "Invalid" else "studio-invalid"
            return f'<td class="{css}" title="{escape(flag)}">{value}</td>'
        return f"<td>{value}</td>"

    body = "".join("<tr>" + "".join(cell(row, name) for name in columns) + "</tr>" for row in rows)
    label = escape(key.replace("-", " "))
    return (f"<div class='studio-table' tabindex='0' role='region' aria-label='{label}'>"
            f"<table><thead>{headers}</thead><tbody>{body}</tbody></table></div>")


def table(rows, help_by_column, *, key, link_column=None, row_help=None, flags=None, group_title=None, source_key=None, formulas=None):
    if not rows:
        st.caption("No rows for this case.")
        return
    st.html(table_markup(rows, help_by_column, key=key, link_column=link_column, row_help=row_help,
                         flags=flags, group_title=group_title, formulas=formulas, source_key=source_key))
    st.caption(f"Source: [{source_key[0]}]({source_key[1]})" if isinstance(source_key, tuple)
               else view_attribution(source_key or key))
    if flags is not None:
        st.caption("Gold outline = notable value — hover for why.")


def status(label, passed):
    state = "Pass" if passed else "Fail"
    st.html(f'<div class="studio-status"><strong class="{state.lower()}">{state}</strong> · {escape(label)}</div>')


CHART_GUIDES = {
    "visa-cases": "Compare the modeled share prices with the dotted comparison-price line.",
    "allocation-donut": "Each slice shows one fund's share and the corresponding dollars.",
    "frontier": "Move right for more risk and up for greater estimated return. Labeled points show the current mixes.",
    "sleeve-path": "Move right as the direct Visa position rises. The lines show how return and volatility change.",
    "projection-chart": "Follow the line for the central balance and the shaded area for the model's illustrative range.",
}


def chart(figure, theme, key, *, height=275, x_title=None, y_title=None,
          x_nonnegative=False, y_nonnegative=False, source_key=None, show_attribution=True):
    p = PALETTES[theme]
    figure.update_layout(
        template="none", height=height, margin=dict(l=8, r=12, b=16, t=16),
        paper_bgcolor=p["surface"], plot_bgcolor=p["surface"],
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color=p["text"]),
        hoverlabel=dict(bgcolor=p["surface"], bordercolor=p["line"], font_color=p["text"]),
        legend=dict(orientation="h", x=0, y=1.05), autosize=True,
    )
    figure.update_xaxes(title_text=x_title, showgrid=False, zeroline=False, automargin=True,
                        tickfont_color=p["muted"], rangemode="tozero" if x_nonnegative else "normal")
    figure.update_yaxes(title_text=y_title, showgrid=False, zeroline=False, automargin=True,
                        tickfont_color=p["muted"], rangemode="tozero" if y_nonnegative else "normal")
    if key in CHART_GUIDES:
        st.caption("How to read this chart. " + CHART_GUIDES[key])
    _, ids = VIEWS.get(source_key or key, ("", ()))
    if ids:
        _, provider, _, as_of, _ = SOURCES[ids[0]]
        for trace in figure.data:
            if trace.hovertemplate:
                detail = f"<br>Source: {provider} · {as_of}"
                template = trace.hovertemplate
                marker = template.find("<extra>")
                trace.hovertemplate = (template[:marker] + detail + template[marker:]
                                       if marker >= 0 else template + detail)
    st.plotly_chart(figure, theme=None, width="stretch", key=key,
                    config={"displayModeBar": False, "responsive": True, "scrollZoom": False})
    if show_attribution:
        st.caption(view_attribution(source_key or key))


def line(x, y, name, theme, *, secondary=False, hovertemplate=None):
    p = PALETTES[theme]
    return go.Scatter(x=x, y=y, name=name, mode="lines+markers", marker_size=5,
                      line=dict(color=p["muted"] if secondary else p["gold"],
                                width=2, dash="dash" if secondary else "solid"),
                      hovertemplate=hovertemplate)
