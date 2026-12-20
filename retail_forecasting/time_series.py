"""Time-series transforms."""
from .validation import validate_series, validate_alpha
from .errors import ValidationError

def moving_average(series, window=3):
    vals = validate_series(series)
    if window <= 0: raise ValidationError("window must be positive")
    if window > len(vals): raise ValidationError("window exceeds series length")
    return [sum(vals[i:i+window])/window for i in range(len(vals)-window+1)]

def weighted_moving_average(series, weights):
    vals = validate_series(series)
    if not weights or len(weights) > len(vals): raise ValidationError("invalid weights")
    if any(w < 0 for w in weights) or sum(weights) == 0: raise ValidationError("weights must be non-negative")
    w = [x/sum(weights) for x in weights]
    return [sum(vals[i+j]*w[j] for j in range(len(w))) for i in range(len(vals)-len(w)+1)]

def exponential_smoothing(series, alpha=0.3):
    vals = validate_series(series); validate_alpha(alpha)
    out = [vals[0]]
    for v in vals[1:]:
        out.append(alpha*v + (1-alpha)*out[-1])
    return out

def differences(series, lag=1):
    vals = validate_series(series)
    if lag <= 0 or lag >= len(vals): raise ValidationError("invalid lag")
    return [vals[i]-vals[i-lag] for i in range(lag, len(vals))]

def growth_rates(series):
    vals = validate_series(series)
    return [(vals[i]-vals[i-1])/vals[i-1] if vals[i-1] else 0.0 for i in range(1,len(vals))]

def cumulative(series):
    vals = validate_series(series); out=[]; total=0.0
    for v in vals: total+=v; out.append(total)
    return out

def resample_sum(series, bucket):
    vals = validate_series(series)
    if bucket <= 0: raise ValidationError("bucket must be positive")
    return [sum(vals[i:i+bucket]) for i in range(0,len(vals),bucket)]

def fill_missing(series, strategy="forward"):
    """Replace None values by forward-fill, mean, or zero."""
    vals = list(series)
    if strategy == "zero":
        return [0.0 if v is None else float(v) for v in vals]
    if strategy == "mean":
        known=[float(v) for v in vals if v is not None]
        m=sum(known)/len(known) if known else 0.0
        return [m if v is None else float(v) for v in vals]
    if strategy == "forward":
        out=[]; last=0.0
        for v in vals:
            if v is not None: last=float(v)
            out.append(last)
        return out
    raise ValidationError(f"unknown strategy {strategy}")
