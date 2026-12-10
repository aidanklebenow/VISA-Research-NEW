"""Evaluate the committee bands using the existing five-point portfolio grid."""
from model import Settings
from portfolio import (
    covariance_matrix,
    expected_return,
    grid_allocations,
    meets_objective,
    portfolio_volatility,
)

PRIOR_BANDS = {"SGOV": (.50, .65), "VTI": (.25, .45), "VXUS": (0, .15),
         "IEF": (0, .10), "LQD": (0, .10)}

APPROVED_BANDS = {"SGOV": (.50, .55), "VTI": (.30, .45), "VXUS": (0, .15),
                  "IEF": (0, .05), "LQD": (0, .05)}


def band_check(estimates, bands=PRIOR_BANDS):
    """Screen the current historical estimates against the selected Decision 4 bands."""
    settings = Settings()
    vehicles = estimates["vehicles"]
    tickers = [vehicle[0] for vehicle in vehicles]
    limits = [bands[ticker] for ticker in tickers]
    covariance = covariance_matrix(vehicles, estimates["correlations"])
    sgov = tickers.index("SGOV")
    passing = []
    inside = 0
    max_sgov = None
    for weights in grid_allocations(len(tickers)):
        annual_return = expected_return(weights, vehicles)
        reaches_target = meets_objective(annual_return, settings.target)
        if reaches_target:
            max_sgov = weights[sgov] if max_sgov is None else max(max_sgov, weights[sgov])
        if all(low <= weight <= high for weight, (low, high) in zip(weights, limits)):
            inside += 1
            if (reaches_target and weights[sgov] >= settings.reserve
                    and portfolio_volatility(weights, covariance) <= settings.volatility_limit + 1e-12):
                passing.append(weights)

    ranges = {ticker: (min(column), max(column))
              for ticker, column in zip(tickers, zip(*passing))}
    recommended = {"SGOV": .55, "VTI": .30, "VXUS": .15}
    reference_return = expected_return([recommended.get(name, 0) for name in tickers], vehicles)
    return inside, len(passing), ranges, (reference_return - settings.target) * 10_000, max_sgov


def shortfall_status(annual_return):
    cushion = annual_return - Settings.target
    if not meets_objective(annual_return, Settings.target):
        return "Below"
    if cushion <= .0025 + 1e-12:
        return "Within 25 bp"
    return "Above"
