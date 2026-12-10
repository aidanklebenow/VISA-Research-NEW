"""Scenarios, operating sensitivities, reverse DCF, comparable network definitions."""
import copy
import json
from .visa_model import ROOT, run, scenario_inputs, action


def cases(a,h):
    out={}
    for name in ('low','base','high','downside'):
        out[name]=run(scenario_inputs(a,name),h)
    return out


def sensitivities(a,h,alternate=False):
    # Ranges are scenarios, not confidence intervals. Alternate ranges test ranking.
    specs=[('growth_shift',(-.01,.01) if alternate else (-.02,.02),'pp to activity/other growth each year'),
           ('incentive_shift',(-.02,.02) if alternate else (-.01,.01),'pp of gross revenue each year'),
           ('cash_expense_shift',(-.01,.01),'pp of net revenue across cash expenses'),
           ('capex_ratio',(.03,.05),'capex/net revenue'),('tax_rate',(.18,.24),'normalized tax rate'),
           ('beta',(.75,1.05),'selected levered beta'),('terminal_growth',(.02,.04),'perpetual nominal growth'),
           ('terminal_roic',(.20,.40),'incremental terminal ROIC')]
    rows=[]
    for key,values,units in specs:
        runs=[]
        for v in values:
            b=copy.deepcopy(a);b[key]=v;r=run(b,h);last=r['statements'][-1]
            runs.append((v,r['valuation']['per_share'],last['ebit'],last['fcff']))
        rows.append(dict(driver=key,units=units,low_input=runs[0][0],high_input=runs[1][0],
                         low_value=runs[0][1],high_value=runs[1][1],value_span=abs(runs[1][1]-runs[0][1]),
                         low_final_ebit=runs[0][2],high_final_ebit=runs[1][2],
                         low_final_fcff=runs[0][3],high_final_fcff=runs[1][3],alternate_ranges=alternate))
    return sorted(rows,key=lambda x:x['value_span'],reverse=True)


def reverse_dcf(a,h,price=None):
    target=a['reference_price'] if price is None else price
    lo,hi=-.10,.25
    def f(x):
        b=copy.deepcopy(a);b['growth_shift']=x
        return run(b,h)['valuation']['per_share']
    vlo,vhi=f(lo),f(hi)
    if not vlo<=target<=vhi:
        return dict(status='not bracketed; no implied expectation claimed',target_price=target,bracket=[vlo,vhi])
    for _ in range(70):
        mid=(lo+hi)/2
        if f(mid)<target:lo=mid
        else:hi=mid
    shift=(lo+hi)/2;b=copy.deepcopy(a);b['growth_shift']=shift;r=run(b,h)
    growth=(r['statements'][-1]['revenue']/r['opening']['revenue_runrate'])**.2-1
    return dict(status='solved',target_price=target,uniform_activity_growth_shift=shift,
                implied_net_revenue_cagr=growth,recomputed_price=r['valuation']['per_share'],
                definition='Add shift to service volume, transactions, cross-border and other growth every year; yields, incentives, costs, WACC, terminal and bridge held fixed. Not a unique market forecast.')


def peers(a,h):
    p=json.loads((ROOT/'inputs/peer_inputs.json').read_text());m=p['MA'];t=h['ttm_2026_06_30']
    mt={k:m['FY2025'][k]+m['H12026'][k]-m['H12025'][k] for k in m['FY2025']}
    dilution=a['shares']*(1+a['incremental_dilution'])
    targets=[('V',a['reference_price'],dilution,h['facts']['bs_2026_06_30']['cash'],a['liquid_securities'],a['debt_principal'],a['legacy_legal_claim'],t),
             ('MA',m['price'],m['basic_economic_shares']*(1+m['incremental_dilution']),m['cash'],m['liquid_investments'],m['debt_principal'],m['other_claims'],mt)]
    rows=[]
    for ticker,price,shares,cash,investments,debt,claims,income in targets:
        e=price*shares;excess=max(cash-a['cash_floor'],0)
        ev=e+debt+claims-excess-investments
        row=dict(ticker=ticker,period='TTM 2026-06-30',price_date=p['price_date'],price=price,economic_shares=shares,
                 equity_value=e,debt_principal=debt,other_claims=claims,eligible_cash=excess,liquid_investments=investments,
                 enterprise_value=ev,revenue=income['revenue'],ebit=income['ebit'],da=income['da'],
                 ebitda=income['ebit']+income['da'],net_income=income['net_income'],
                 ev_ebitda=ev/(income['ebit']+income['da']),pe=e/income['net_income'],basis='GAAP; SBC expensed; operating leases expensed')
        rows.append(row)
    v,ma=rows
    adjustments=t['litigation']-.02*t['revenue']
    norm_ebitda=v['ebitda']+adjustments
    norm_ni=v['net_income']+adjustments*(1-a['tax_rate'])
    bridge=-a['debt_principal']-a['legacy_legal_claim']+v['eligible_cash']+a['liquid_securities']
    implied=dict(gaap_ev_multiple_per_share=(ma['ev_ebitda']*v['ebitda']+bridge)/dilution,
                 gaap_pe_per_share=ma['pe']*v['net_income']/dilution,
                 normalized_ev_multiple_per_share=(ma['ev_ebitda']*norm_ebitda+bridge)/dilution,
                 normalized_pe_per_share=ma['pe']*norm_ni/dilution,
                 litigation_adjustment=adjustments,
                 warning='Normalized Visa applied to GAAP MA is a disclosed alternative basis, not the primary like-for-like result. Single peer; never average mechanically with DCF.')
    return dict(rows=rows,implied=implied,policy=p)


def conclusion(c,a):
    b,l,hi=(c[k]['valuation']['per_share'] for k in ('base','low','high'))
    return dict(action=action(a['reference_price'],b,l,hi),base=b,low=l,high=hi,
                downside=c['downside']['valuation']['per_share'],reference_price=a['reference_price'],
                potential_entry=min(.85*b,l/.75),
                ownership='Assistant-proposed rule and interpretation; my adoption or revision pending',
                range_policy='Low/high causal envelope; not a probability confidence interval; downside reported separately')
