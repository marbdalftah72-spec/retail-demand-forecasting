"""Descriptive statistics (stdlib only)."""
import math
from .validation import validate_series

def mean(series):
    vals = validate_series(series); return sum(vals) / len(vals)

def median(series):
    vals = sorted(validate_series(series)); n = len(vals); mid = n // 2
    return vals[mid] if n % 2 else (vals[mid-1] + vals[mid]) / 2

def variance(series, sample=False):
    vals = validate_series(series, min_length=2 if sample else 1)
    m = sum(vals)/len(vals); denom = len(vals)-1 if sample else len(vals)
    return sum((v-m)**2 for v in vals) / denom

def stdev(series, sample=False):
    return math.sqrt(variance(series, sample=sample))

def coefficient_of_variation(series):
    m = mean(series); return stdev(series)/m if m else 0.0

def quantile(series, q):
    if not 0 <= q <= 1: raise ValueError("q must be in [0,1]")
    vals = sorted(validate_series(series))
    if len(vals) == 1: return vals[0]
    pos = q * (len(vals)-1); lo = math.floor(pos); hi = math.ceil(pos)
    if lo == hi: return vals[int(pos)]
    return vals[lo] * (hi-pos) + vals[hi] * (pos-lo)

def summarize(series):
    vals = validate_series(series)
    return {"count": len(vals), "sum": sum(vals), "mean": mean(vals), "median": median(vals),
            "min": min(vals), "max": max(vals), "stdev": stdev(vals) if len(vals)>1 else 0.0,
            "cv": coefficient_of_variation(vals), "q25": quantile(vals,.25), "q75": quantile(vals,.75)}

def correlation(xs, ys):
    x = validate_series(xs); y = validate_series(ys)
    if len(x) != len(y): raise ValueError("series lengths differ")
    mx, my = mean(x), mean(y)
    num = sum((a-mx)*(b-my) for a,b in zip(x,y))
    den = math.sqrt(sum((a-mx)**2 for a in x) * sum((b-my)**2 for b in y))
    return num/den if den else 0.0

def linear_regression(xs, ys):
    """Return (slope, intercept)."""
    x = [float(v) for v in xs]; y = validate_series(ys)
    if len(x) != len(y) or len(x) < 2: raise ValueError("need >=2 paired points")
    mx, my = sum(x)/len(x), sum(y)/len(y)
    den = sum((v-mx)**2 for v in x)
    slope = sum((a-mx)*(b-my) for a,b in zip(x,y))/den if den else 0.0
    return slope, my - slope*mx
