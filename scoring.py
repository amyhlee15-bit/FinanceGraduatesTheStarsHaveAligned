"""Fit-score engine for "The Stars Have Aligned".

Every factor becomes a 0-100 score among the counties that have a value
(best county = 100). The fit score is the weighted average of those scores,
using only the factors a county has.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

THRUST = {"Very important": 3, "Somewhat important": 2, "A little important": 1, "Not important": 0}

# key -> label, column(s), direction ("lower", "higher", "target"), unit
FACTORS = {
    "fuel":       {"label": "Rent and home price", "short": "Rent and home price"},
    "col":        {"label": "Cost of living",   "short": "Cost of living"},
    "salary":     {"label": "Entry-level finance salary", "short": "Salary"},
    "schools":    {"label": "Schools",          "short": "Schools"},
    "safety":     {"label": "Safety",           "short": "Safety"},
    "poverty":    {"label": "Low poverty",      "short": "Low poverty"},
    "density":    {"label": "Landing zone",     "short": "Landing zone"},
    "population": {"label": "Neighbors",        "short": "Neighbors"},
    "transit":    {"label": "Getting around",   "short": "Transit"},
    "college":    {"label": "College distance", "short": "College"},
    "nature":     {"label": "Nature",           "short": "Nature"},
}

# Target percentiles for the "closest to your pick" turns
DENSITY_TARGET = {"Big city": 95, "Suburbs": 70, "Small town": 35, "Countryside": 10}
POP_TARGET = {"Big crowd": 90, "Medium crowd": 50, "Small crowd": 10}
NATURE_TARGET = {"Deep in nature": 100, "A bit of both": 50, "City lights": 0}
COLLEGE_TARGET = {"Right next door": 100, "Nearby is nice": 60, "Far away": 0}
# Transit: target percentile of "car-free-ness" (100 = fewest people driving alone)
TRANSIT_TARGET = {"Public transit": 100, "A mix of both": 50, "Drive my own car": 0}


def pct_rank(s: pd.Series) -> pd.Series:
    """Percentile 0-100 of each value among non-blank values (low value = 0)."""
    r = s.rank(method="average")
    n = s.notna().sum()
    if n <= 1:
        return pd.Series(np.where(s.notna(), 100.0, np.nan), index=s.index)
    return (r - 1) / (n - 1) * 100


def higher_better(s):
    return pct_rank(s)


def lower_better(s):
    return 100 - pct_rank(s)


def closest_to(s, target_pct):
    """100 when the county's percentile equals the target, falling to 0 at the far end."""
    p = pct_rank(s)
    far = max(target_pct, 100 - target_pct)
    return 100 * (1 - (p - target_pct).abs() / far)


def factor_scores(df: pd.DataFrame, picks: dict) -> pd.DataFrame:
    """0-100 score for each factor. picks holds the visitor's choices for the target turns."""
    out = pd.DataFrame(index=df.index)
    rent, home = lower_better(df["rent"]), lower_better(df["home_value"])
    out["fuel"] = pd.concat([rent, home], axis=1).mean(axis=1)          # half rent, half home price
    out["col"] = lower_better(df["cost_of_living"])
    out["salary"] = higher_better(df["entry_salary"])
    out["schools"] = higher_better(df["school_score"])
    out["safety"] = lower_better(df["homicide_rate"])
    out["poverty"] = lower_better(df["poverty_rate"])
    out["density"] = closest_to(df["density"], DENSITY_TARGET[picks["density"]])
    out["population"] = closest_to(df["population"], POP_TARGET[picks["population"]])
    out["transit"] = closest_to(-df["drive_alone"], TRANSIT_TARGET[picks["transit"]])
    # College: closeness = 100 for the nearest county; "Far away" wants low closeness
    out["college"] = closest_to(-df["college_miles"], COLLEGE_TARGET[picks["college"]])
    # Nature: closeness = 100 for the nearest county. Deep in nature wants high closeness.
    out["nature"] = closest_to(-df["nature_miles"], NATURE_TARGET[picks["nature"]])
    return out


def weights_from_thrust(thrust: dict) -> dict:
    """Thrust points (0-3) per factor -> weights in percent that add to 100."""
    total = sum(thrust.values())
    if total == 0:
        return {k: 0.0 for k in thrust}
    return {k: 100 * v / total for k, v in thrust.items()}


def fit_scores(df: pd.DataFrame, thrust: dict, picks: dict) -> pd.DataFrame:
    """Return df with factor scores, fit score, and a partial-data flag, sorted best first."""
    sc = factor_scores(df, picks)
    w = pd.Series(weights_from_thrust(thrust))
    used = [k for k in w.index if w[k] > 0]
    s = sc[used]
    have = s.notna()
    wsum = have.mul(w[used], axis=1).sum(axis=1)                      # weight of factors present
    fit = s.fillna(0).mul(w[used], axis=1).sum(axis=1) / wsum.replace(0, np.nan)
    res = df.copy()
    for k in FACTORS:
        res[f"score_{k}"] = sc[k]
    res["fit"] = fit
    res["partial"] = ~have.all(axis=1)
    res = res.dropna(subset=["fit"]).sort_values("fit", ascending=False).reset_index(drop=True)
    res.insert(0, "rank", np.arange(1, len(res) + 1))
    return res
