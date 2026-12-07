"""Visa forward-period three-statement / FCFF model. USD millions. Standard library.

Periods are twelve months ending October 19, NOT Visa fiscal years. June reported
BS -> separately labeled estimated stub -> valuation-date opening -> five periods.
"""
import copy
import json
from datetime import date
from math import isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ('cash','escrow','securities','settlement_receivable','receivables',
          'collateral_asset','incentive_assets','prepaid','ppe','goodwill','intangibles','other_assets')
LIABILITIES = ('payables','settlement_payable','collateral_liability','compensation',
               'incentive_liability','accrued_liabilities','debt','litigation_liability','deferred_tax','other_liabilities')
WC_ASSETS = ('receivables','settlement_receivable','incentive_assets','prepaid')
WC_LIABS = ('payables','settlement_payable','compensation','incentive_liability','accrued_liabilities')
SEGMENTS = ('service','processing','international','other')
COSTS = ('personnel','marketing','network','professional','general_admin')
GROWTH_KEYS = ('service_volume_growth','service_yield_growth','transaction_growth',
               'processing_yield_growth','cross_border_growth','international_yield_growth','other_growth')


def load(path=None):
    a=json.loads(Path(path or ROOT/'inputs/model_inputs.json').read_text())
    h=json.loads((ROOT/'data/processed/history.json').read_text())
    return a,h


def close(x,y,message):
    if not isfinite(x) or not isfinite(y) or abs(x-y)>1e-6:
        raise ValueError(f'{message}: actual={x}, expected={y}, gap={x-y}')


def bs_gap(r):
    return sum(r[k] for k in ASSETS)-sum(r[k] for k in LIABILITIES)-r['equity']


def nwc(r):
    # Prepaid includes a fixed restricted settlement cash balance of 1,211.
    # That fixed component cancels in changes; never add it to eligible cash.
    return sum(r[k] for k in WC_ASSETS)-sum(r[k] for k in WC_LIABS)


def validate_history(h):
    f=h['facts']
    for period,bskey in [('FY2025','bs_2025_09_30'),('9M2026','bs_2026_06_30')]:
        b=f[bskey]; totals=f['independent_reported_totals'][period]; r=f[period]
        close(sum(b[k] for k in ASSETS),totals['assets'],period+' filed assets')
        close(sum(b[k] for k in LIABILITIES),totals['liabilities'],period+' filed liabilities')
        close(b['equity'],totals['equity'],period+' filed equity')
        close(bs_gap(b),0,period+' filed BS')
        close(r['revenue']-sum(r[k] for k in COSTS)-r['litigation']-r['da'],totals['ebit'],period+' EBIT')
        close(r['ebit']-r['interest']+r['investment_income'],r['pretax'],period+' pretax')
        close(r['pretax']-r['tax'],totals['net_income'],period+' NI')
        close(sum(f['cfo_components'][period].values()),totals['cfo'],period+' full CFO reconciliation')
    for period,t in f['cash_flow_totals'].items():
        close(t['opening_total_cash']+t['cfo']+t['cfi']+t['cff']+t['fx'],t['closing_total_cash'],period+' restricted-inclusive cash bridge')
        close(sum(f['cfo_components'][period].values()),t['cfo'],period+' CFO components')
    r=f['restricted_cash_reconciliation']
    close(sum(r[k] for k in ('unrestricted','escrow','collateral','other_restricted')),r['total'],'restricted cash definition')
    for key,v in h['ttm_2026_06_30'].items():
        close(v,f['FY2025'][key]+f['9M2026'][key]-f['9M2025'][key],'TTM '+key)
    close(sum(h['ttm_2026_06_30'][k] for k in SEGMENTS)-h['ttm_2026_06_30']['incentives'],h['ttm_2026_06_30']['revenue'],'TTM revenue categories')


def validate_inputs(a):
    def walk(v):
        if isinstance(v,bool): return
        if isinstance(v,(float,int)) and not isfinite(v): raise ValueError('Non-finite input')
        if isinstance(v,dict):
            for x in v.values(): walk(x)
        if isinstance(v,list):
            for x in v: walk(x)
    walk(a)
    for key in GROWTH_KEYS+('incentive_ratio',):
        if len(a[key])!=5: raise ValueError(key+' requires five annual values')
    for key in GROWTH_KEYS:
        if not all(-.5<=v<=.5 for v in a[key]): raise ValueError('Growth outside model domain')
    if not all(0<v<.6 for v in a['incentive_ratio']): raise ValueError('Invalid incentive rate')
    if a['shares']<=0 or a['reference_price']<=0: raise ValueError('Positive shares and market price required')
    age=(date.fromisoformat(a['valuation_date'])-date.fromisoformat(a['historical_date'])).days
    if not 0<=age<=a['max_share_age_days']: raise ValueError('Stale or future share/BS basis; refresh evidence')
    if a['historical_date']!='2026-06-30': raise ValueError('Historical date must match the frozen June 30 filing facts; cannot relabel history')
    cutoff=date.fromisoformat(a['information_cutoff'])
    if not date(2026,10,16)<=cutoff<=date.fromisoformat(a['valuation_date']):
        raise ValueError('Information cutoff incompatible with frozen October 16 market inputs')
    if not date(2026,10,16)==date.fromisoformat(a['price_date'])<=cutoff:
        raise ValueError('Price date must match frozen October 16 observation')
    close(a['shares'],1880,'Frozen as-converted share fact; vary incremental dilution instead')
    close(a['liquid_securities'],1137,'Frozen eligible government debt securities')
    for k in ('tax_rate','capex_ratio','ppe_depreciation_rate','dividend_payout','incremental_dilution'):
        if not 0<=a[k]<1: raise ValueError('Invalid fraction '+k)
    if not 0<=a['terminal_growth']<a['terminal_roic']<=1: raise ValueError('Terminal reinvestment requires 0 <= g < ROIC <= 1')
    if a['cash_floor']<0 or a['liquid_securities']<0 or a['debt_principal']<0 or a['legacy_legal_claim']<0:
        raise ValueError('Negative bridge claim')


def advance(p,a,h,i,fraction,label):
    t=h['ttm_2026_06_30']; anchor=h['facts']['bs_2026_06_30']
    r={k:p[k] for k in ASSETS+LIABILITIES+('equity',)}
    r.update(period=label,year_fraction=fraction)
    shift=a['growth_shift']
    growth={
        'service':(1+a['service_volume_growth'][i]+shift)*(1+a['service_yield_growth'][i])-1,
        'processing':(1+a['transaction_growth'][i]+shift)*(1+a['processing_yield_growth'][i])-1,
        'international':(1+a['cross_border_growth'][i]+shift)*(1+a['international_yield_growth'][i])-1,
        'other':a['other_growth'][i]+shift}
    for k in SEGMENTS:
        if 1+growth[k]<=0: raise ValueError('Invalid segment growth '+k)
        r[k+'_runrate']=p[k+'_runrate']*(1+growth[k])**fraction
        r[k]=r[k+'_runrate']*fraction
    r['gross_revenue']=sum(r[k] for k in SEGMENTS)
    ir=a['incentive_ratio'][i]+a['incentive_shift']
    if not 0<ir<.6: raise ValueError('Incentives outside domain')
    annual_growth = a.get('annual_revenue_growth', {}).get(i)
    if annual_growth is not None:
        adjusted_growth = annual_growth + shift - a['annual_growth_anchor']
        target_gross = p['revenue_runrate'] * (1 + adjusted_growth) * fraction / (1 - ir)
        scale = target_gross / r['gross_revenue']
        for segment in SEGMENTS:
            r[segment] *= scale
            r[segment + '_runrate'] *= scale
        r['gross_revenue'] = sum(r[segment] for segment in SEGMENTS)
    r['incentives']=r['gross_revenue']*ir
    r['revenue']=r['gross_revenue']-r['incentives']
    r['revenue_runrate']=r['revenue']/fraction
    for k in COSTS:
        # All personnel expense, including SBC-equivalent compensation, consumes cash.
        r[k]=r['revenue']*(t[k]/t['revenue']+a['cash_expense_shift']/len(COSTS))
        if r[k]<0: raise ValueError('Negative expense '+k)
    r['litigation']=r['revenue']*a['litigation_ratio']
    r['depreciation']=p['ppe']*a['ppe_depreciation_rate']*fraction
    r['amortization']=a['amortization']*fraction
    r['da']=r['depreciation']+r['amortization']
    margin = a.get('annual_operating_margin', {}).get(i)
    if margin is not None:
        adjusted_margin = margin - (a['cash_expense_shift'] - a['annual_margin_anchor'])
        target_expense = r['revenue'] * (1 - adjusted_margin) - r['litigation'] - r['da']
        if target_expense < 0:
            raise ValueError('Operating margin leaves negative operating expenses.')
        scale = target_expense / sum(r[k] for k in COSTS)
        for k in COSTS:
            r[k] *= scale
    r['ebit']=r['revenue']-sum(r[k] for k in COSTS)-r['litigation']-r['da']
    # Cash debt coupon proxy; WACC uses separately selected marginal debt cost.
    r['interest']=p['debt']*.035*fraction
    r['pretax']=r['ebit']-r['interest']
    r['tax']=max(r['pretax'],0)*a['tax_rate']
    r['unlevered_tax']=max(r['ebit'],0)*a['tax_rate']
    r['net_income']=r['pretax']-r['tax']
    r['capex']=r['revenue']*a['capex_ratio']
    r['ppe']=p['ppe']+r['capex']-r['depreciation']
    r['intangibles']=p['intangibles']-r['amortization']
    # WC stocks match closing annual run-rates, not the stub's partial revenue.
    for k in ('receivables','payables','compensation','accrued_liabilities'):
        r[k]=anchor[k]/t['revenue']*r['revenue_runrate']*a['wc_scale']
    restricted=1211
    r['prepaid']=restricted+(anchor['prepaid']-restricted)/t['revenue']*r['revenue_runrate']*a['wc_scale']
    for k in ('settlement_receivable','settlement_payable'):
        r[k]=anchor[k]/sum(t[x] for x in SEGMENTS)*r['gross_revenue']/fraction*a['wc_scale']
    for k in ('incentive_assets','incentive_liability'):
        r[k]=anchor[k]/t['incentives']*r['incentives']/fraction*a['wc_scale']
    r['change_nwc']=nwc(r)-nwc(p)
    r['incentive_cash_paid']=r['incentives']+(r['incentive_assets']-p['incentive_assets'])-(r['incentive_liability']-p['incentive_liability'])
    r['cfo']=r['net_income']+r['da']-r['change_nwc']
    r['cfi']=-r['capex']
    r['net_borrowing']=0.0  # constant principal, full refinancing; not a forecast of new leverage
    r['dividends']=max(r['net_income'],0)*a['dividend_payout']
    r['buybacks']=0.0  # avoid unsupported future share-reduction benefit
    r['cff']=-r['dividends']
    r['opening_cash']=p['cash']
    r['cash']=p['cash']+r['cfo']+r['cfi']+r['cff']
    r['equity']=p['equity']+r['net_income']-r['dividends']
    r['fcfe']=r['cfo']-r['capex']+r['net_borrowing']
    r['fcff']=r['ebit']-r['unlevered_tax']+r['da']-r['capex']-r['change_nwc']
    r['assets']=sum(r[k] for k in ASSETS)
    r['liabilities']=sum(r[k] for k in LIABILITIES)
    return r


def check_period(p,r,a):
    close(sum(r[k] for k in SEGMENTS),r['gross_revenue'],r['period']+' revenue categories')
    close(r['gross_revenue']-r['incentives'],r['revenue'],r['period']+' net revenue')
    close(r['revenue']-sum(r[k] for k in COSTS)-r['litigation']-r['da'],r['ebit'],r['period']+' EBIT bridge')
    close(r['ebit']-r['interest'],r['pretax'],r['period']+' pretax bridge')
    close(r['pretax']-r['tax'],r['net_income'],r['period']+' income taxes')
    close(r['tax'],max(r['pretax'],0)*a['tax_rate'],r['period']+' normalized tax policy')
    close(r['unlevered_tax'],max(r['ebit'],0)*a['tax_rate'],r['period']+' unlevered cash tax')
    close(r['cfo'],r['net_income']+r['da']-r['change_nwc'],r['period']+' CFO bridge')
    close(r['cfi'],-r['capex'],r['period']+' CFI bridge')
    close(r['cff'],-r['dividends'],r['period']+' CFF bridge')
    close(r['fcfe'],r['cfo']-r['capex']+r['net_borrowing'],r['period']+' FCFE bridge')
    close(bs_gap(r),0,r['period']+' BS articulation')
    close(r['cash']-p['cash'],r['cfo']+r['cfi']+r['cff'],r['period']+' cash bridge')
    close(r['equity'],p['equity']+r['net_income']-r['dividends'],r['period']+' equity')
    close(r['ppe'],p['ppe']+r['capex']-r['depreciation'],r['period']+' PPE')
    close(r['intangibles'],p['intangibles']-r['amortization'],r['period']+' intangibles')
    close(r['debt'],p['debt'],r['period']+' debt')
    close(r['collateral_asset'],r['collateral_liability'],r['period']+' collateral')
    close(r['change_nwc'],nwc(r)-nwc(p),r['period']+' NWC')
    close(r['fcff'],r['ebit']-r['unlevered_tax']+r['da']-r['capex']-r['change_nwc'],r['period']+' FCFF linked to statements')
    tax_shield=r['unlevered_tax']-r['tax']
    close(r['fcff'],r['fcfe']-r['net_borrowing']+r['interest']-tax_shield,r['period']+' independent FCFE-to-FCFF bridge')
    close(r['incentive_cash_paid'],r['incentives']+r['incentive_assets']-p['incentive_assets']-r['incentive_liability']+p['incentive_liability'],r['period']+' incentive cash timing')
    if any(not isfinite(v) for v in r.values() if isinstance(v,(int,float))): raise ValueError('Non-finite statements')
    if any(r[k]<-1e-6 for k in ASSETS+LIABILITIES): raise ValueError('Negative asset/liability')
    if r['cash']<a['cash_floor']: raise ValueError('Liquidity below required cash floor; valuation refused')


def opening(a,h):
    p=copy.deepcopy(h['facts']['bs_2026_06_30'])
    for k in SEGMENTS: p[k+'_runrate']=h['ttm_2026_06_30'][k]
    p['revenue_runrate']=h['ttm_2026_06_30']['revenue']
    days=(date.fromisoformat(a['valuation_date'])-date.fromisoformat(a['historical_date'])).days
    if days==0: return p,None
    # Freeze the estimated opening in all scenarios; changes only affect future operations.
    base=copy.deepcopy(a);base.update(growth_shift=0,incentive_shift=0,cash_expense_shift=0,wc_scale=1)
    base.pop('annual_revenue_growth', None)
    base.pop('annual_operating_margin', None)
    stub=advance(p,base,h,0,days/365.25,'ESTIMATED STUB '+a['historical_date']+' to '+a['valuation_date'])
    check_period(p,stub,base)
    return stub,stub


def cost_of_capital(a):
    economic_shares=a['shares']*(1+a['incremental_dilution'])
    market_equity=a['reference_price']*economic_shares
    debt=a['debt_principal']
    debt_weight=debt/(market_equity+debt)
    ke=a['risk_free']+a['beta']*a['erp']
    kd=a['risk_free']+a['credit_spread']
    wacc=(1-debt_weight)*ke+debt_weight*kd*(1-a['tax_rate'])+a['wacc_shift']
    return dict(risk_free=a['risk_free'],beta=a['beta'],erp=a['erp'],cost_equity=ke,
                marginal_cost_debt=kd,tax_rate=a['tax_rate'],market_equity=market_equity,
                debt_market_proxy=debt,debt_weight=debt_weight,equity_weight=1-debt_weight,wacc=wacc,
                economic_shares=economic_shares)


def discount(flows,wacc,g,terminal_fcff):
    if not all(isfinite(v) for v in flows+[wacc,g,terminal_fcff]): raise ValueError('Non-finite DCF')
    if not 0<=g<wacc<1 or terminal_fcff<=0: raise ValueError('Require 0 <= g < WACC < 1 and positive sustainable terminal FCFF')
    explicit=sum(v/(1+wacc)**(i+1) for i,v in enumerate(flows))
    tv=terminal_fcff/(wacc-g)
    terminal_pv=tv/(1+wacc)**len(flows)
    return dict(explicit_pv=explicit,terminal_value=tv,terminal_pv=terminal_pv,enterprise_value=explicit+terminal_pv)


def value(rows,p,a,h):
    prev=p
    for r in rows: check_period(prev,r,a);prev=r
    if len(rows)!=5: raise ValueError('Five forward annual periods required')
    c=cost_of_capital(a);g=a['terminal_growth']
    last=rows[-1]
    terminal_nopat=(last['ebit']-last['unlevered_tax'])*(1+g)
    reinvestment=terminal_nopat*g/a['terminal_roic']
    tvflow=terminal_nopat-reinvestment
    v=discount([r['fcff'] for r in rows],c['wacc'],g,tvflow)
    excess_cash=max(p['cash']-a['cash_floor'],0)
    equity=v['enterprise_value']+excess_cash+a['liquid_securities']-a['debt_principal']-a['legacy_legal_claim']
    if equity<=0: raise ValueError('Non-positive equity value; per-share conclusion unavailable')
    v.update(terminal_nopat=terminal_nopat,terminal_reinvestment=reinvestment,terminal_fcff=tvflow,
             terminal_share=v['terminal_pv']/v['enterprise_value'],excess_cash=excess_cash,
             liquid_securities=a['liquid_securities'],debt=a['debt_principal'],other_claims=a['legacy_legal_claim'],
             equity_value=equity,per_share=equity/c['economic_shares'],economic_shares=c['economic_shares'])
    close(v['equity_value'],v['enterprise_value']+v['excess_cash']+v['liquid_securities']-v['debt']-v['other_claims'],'EV equity bridge')
    return v,c


def run(a=None,h=None):
    if a is None: a,h=load()
    elif h is None: _,h=load()
    validate_inputs(a);validate_history(h)
    p,stub=opening(a,h);prev=p;rows=[]
    for i in range(5):
        end=date.fromisoformat(a['valuation_date']).replace(year=date.fromisoformat(a['valuation_date']).year+i+1)
        r=advance(prev,a,h,i,1,'12M ending '+end.isoformat())
        rows.append(r);prev=r
    if a.get('break_cash'): rows[0]['cash']+=100
    v,c=value(rows,p,a,h)
    return dict(inputs=a,history=h,opening=p,stub=stub,statements=rows,valuation=v,wacc=c)


def scenario_inputs(a,name):
    b=copy.deepcopy(a)
    if name=='low': b.update(growth_shift=-.03,incentive_shift=.015,cash_expense_shift=.015,wacc_shift=.01,terminal_growth=.025,terminal_roic=.25)
    elif name=='high': b.update(growth_shift=.02,incentive_shift=-.005,cash_expense_shift=-.005,wacc_shift=-.0075,terminal_growth=.035,terminal_roic=.35)
    elif name=='downside': b.update(growth_shift=-.07,incentive_shift=.025,cash_expense_shift=.025,wacc_shift=.015,terminal_growth=.02,terminal_roic=.20)
    elif name!='base': raise ValueError('Unknown scenario')
    return b


def action(price,base,low,high):
    # Explicit assistant-proposed decision rule; Aidan owns adoption/revision.
    if price<=.85*base and low/price>=.75: return 'INITIATE (conditional)'
    if price>high: return 'DO NOT INITIATE at reference price'
    return 'WATCH / DEFER'


if __name__=='__main__':
    r=run();print(json.dumps(r['valuation'],indent=2))
