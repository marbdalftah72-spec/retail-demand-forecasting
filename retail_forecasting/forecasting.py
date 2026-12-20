"""Forecasting models: naive, moving average, SES, Holt, trend, seasonal."""
import math
from .models import ForecastPoint, ForecastResult
from .validation import validate_series, validate_horizon, validate_alpha
from .statistics import mean, stdev, linear_regression
from .seasonality import seasonal_indices
from .errors import ValidationError

def _points(values, sigma=0.0, z=1.96):
    pts=[]
    for i,v in enumerate(values, start=1):
        v=max(0.0,float(v)); margin=z*sigma*math.sqrt(i)
        pts.append(ForecastPoint(step=i,value=v,lower=max(0.0,v-margin),upper=v+margin))
    return pts

def _sigma(vals):
    return stdev(vals) if len(vals)>1 else 0.0

def naive_forecast(series,horizon):
    vals=validate_series(series); validate_horizon(horizon)
    return _points([vals[-1]]*horizon,_sigma(vals))

def mean_forecast(series,horizon):
    vals=validate_series(series); validate_horizon(horizon)
    return _points([mean(vals)]*horizon,_sigma(vals))

def moving_average_forecast(series,horizon,window=3):
    vals=validate_series(series); validate_horizon(horizon)
    if window<=0 or window>len(vals): raise ValidationError("invalid window")
    return _points([mean(vals[-window:])]*horizon,_sigma(vals))

def ses_forecast(series,horizon,alpha=0.3):
    vals=validate_series(series); validate_horizon(horizon); validate_alpha(alpha)
    level=vals[0]
    for v in vals[1:]: level=alpha*v+(1-alpha)*level
    return _points([level]*horizon,_sigma(vals))

def holt_forecast(series,horizon,alpha=0.3,beta=0.1):
    vals=validate_series(series,min_length=2); validate_horizon(horizon)
    validate_alpha(alpha); validate_alpha(beta,"beta")
    level, trend = vals[0], vals[1]-vals[0]
    for v in vals[1:]:
        prev=level
        level=alpha*v+(1-alpha)*(level+trend)
        trend=beta*(level-prev)+(1-beta)*trend
    return _points([level+trend*i for i in range(1,horizon+1)],_sigma(vals))

def linear_trend_forecast(series,horizon):
    vals=validate_series(series,min_length=2); validate_horizon(horizon)
    slope,intercept=linear_regression(list(range(len(vals))),vals)
    return _points([intercept+slope*(len(vals)+i) for i in range(horizon)],_sigma(vals))

def seasonal_naive_forecast(series,horizon,period=7):
    vals=validate_series(series); validate_horizon(horizon)
    if period<=0 or period>len(vals): raise ValidationError("invalid period")
    season=vals[-period:]
    return _points([season[i%period] for i in range(horizon)],_sigma(vals))

def seasonal_trend_forecast(series,horizon,period=7):
    vals=validate_series(series,min_length=max(2,period)); validate_horizon(horizon)
    idx=seasonal_indices(vals,period)
    deseas=[v/idx[i%period] if idx[i%period] else v for i,v in enumerate(vals)]
    slope,intercept=linear_regression(list(range(len(deseas))),deseas)
    out=[]
    for i in range(horizon):
        base=intercept+slope*(len(vals)+i)
        out.append(base*idx[(len(vals)+i)%period])
    return _points(out,_sigma(vals))

METHODS={
    "naive": lambda s,h,**k: naive_forecast(s,h),
    "mean": lambda s,h,**k: mean_forecast(s,h),
    "moving_average": lambda s,h,window=3,**k: moving_average_forecast(s,h,window),
    "ses": lambda s,h,alpha=0.3,**k: ses_forecast(s,h,alpha),
    "holt": lambda s,h,alpha=0.3,beta=0.1,**k: holt_forecast(s,h,alpha,beta),
    "linear_trend": lambda s,h,**k: linear_trend_forecast(s,h),
    "seasonal_naive": lambda s,h,period=7,**k: seasonal_naive_forecast(s,h,period),
    "seasonal_trend": lambda s,h,period=7,**k: seasonal_trend_forecast(s,h,period),
}

def forecast(series,horizon,method="ses",sku="",store_id="",**kwargs):
    if method not in METHODS: raise ValidationError(f"unknown method {method}; choose {sorted(METHODS)}")
    points=METHODS[method](series,horizon,**kwargs)
    return ForecastResult(sku=sku,store_id=store_id,method=method,points=points)

def ensemble_forecast(series,horizon,methods=("ses","holt","moving_average"),weights=None,**kwargs):
    vals=validate_series(series); validate_horizon(horizon)
    if not methods: raise ValidationError("methods required")
    w=list(weights) if weights else [1.0]*len(methods)
    if len(w)!=len(methods) or sum(w)==0: raise ValidationError("invalid weights")
    w=[x/sum(w) for x in w]
    all_points=[METHODS[m](vals,horizon,**kwargs) for m in methods]
    combined=[sum(w[j]*all_points[j][i].value for j in range(len(methods))) for i in range(horizon)]
    return _points(combined,_sigma(vals))
