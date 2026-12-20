"""Seasonality detection and indices."""
from .validation import validate_series
from .statistics import mean
from .errors import ValidationError

def seasonal_indices(series, period):
    vals = validate_series(series)
    if period <= 1: raise ValidationError("period must be > 1")
    if len(vals) < period: raise ValidationError("series shorter than period")
    overall = mean(vals)
    if overall == 0: return [1.0]*period
    indices=[]
    for phase in range(period):
        phase_vals=[vals[i] for i in range(phase,len(vals),period)]
        indices.append(mean(phase_vals)/overall)
    # Normalize so indices average to 1.
    avg = mean(indices)
    return [i/avg for i in indices] if avg else indices

def deseasonalize(series, period):
    vals=validate_series(series); idx=seasonal_indices(vals,period)
    return [v/idx[i%period] if idx[i%period] else v for i,v in enumerate(vals)]

def seasonal_strength(series, period):
    idx=seasonal_indices(series,period)
    return max(idx)-min(idx)

def apply_seasonality(base_values, indices, start_phase=0):
    if not indices: raise ValidationError("indices required")
    return [float(v)*indices[(start_phase+i)%len(indices)] for i,v in enumerate(base_values)]

def day_of_week_profile(records):
    """records: SaleRecord list -> {weekday 0..6: mean units}"""
    buckets={i:[] for i in range(7)}
    for r in records: buckets[r.day.weekday()].append(float(r.units))
    return {d:(sum(v)/len(v) if v else 0.0) for d,v in buckets.items()}
