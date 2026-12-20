"""Forecast accuracy metrics and walk-forward backtesting."""
import math
from .forecasting import METHODS
from .validation import validate_series
from .errors import ValidationError

def _paired(actual,predicted):
    a=validate_series(actual); p=[float(v) for v in predicted]
    if len(a)!=len(p) or not a: raise ValidationError("actual/predicted length mismatch")
    return a,p

def mae(actual,predicted):
    a,p=_paired(actual,predicted); return sum(abs(x-y) for x,y in zip(a,p))/len(a)

def rmse(actual,predicted):
    a,p=_paired(actual,predicted); return math.sqrt(sum((x-y)**2 for x,y in zip(a,p))/len(a))

def mape(actual,predicted):
    a,p=_paired(actual,predicted)
    terms=[abs(x-y)/x for x,y in zip(a,p) if x!=0]
    return sum(terms)/len(terms)*100 if terms else 0.0

def smape(actual,predicted):
    a,p=_paired(actual,predicted)
    terms=[]
    for x,y in zip(a,p):
        den=(abs(x)+abs(y))/2
        terms.append(abs(x-y)/den if den else 0.0)
    return sum(terms)/len(terms)*100

def bias(actual,predicted):
    a,p=_paired(actual,predicted); return sum(y-x for x,y in zip(a,p))/len(a)

def accuracy_report(actual,predicted):
    return {"mae":mae(actual,predicted),"rmse":rmse(actual,predicted),
            "mape":mape(actual,predicted),"smape":smape(actual,predicted),
            "bias":bias(actual,predicted),"n":len(list(actual))}

def train_test_split(series,test_size):
    vals=validate_series(series)
    if test_size<=0 or test_size>=len(vals): raise ValidationError("invalid test_size")
    return vals[:-test_size], vals[-test_size:]

def backtest(series,method="ses",test_size=7,**kwargs):
    train,test=train_test_split(series,test_size)
    if method not in METHODS: raise ValidationError(f"unknown method {method}")
    points=METHODS[method](train,test_size,**kwargs)
    predicted=[p.value for p in points]
    result=accuracy_report(test,predicted); result.update({"method":method,"predicted":predicted,"actual":test})
    return result

def compare_methods(series,methods=None,test_size=7,**kwargs):
    methods=list(methods or METHODS.keys()); results=[]
    for m in methods:
        try: results.append(backtest(series,m,test_size,**kwargs))
        except Exception as exc: results.append({"method":m,"error":str(exc),"rmse":float("inf")})
    return sorted(results,key=lambda r:r.get("rmse",float("inf")))

def best_method(series,methods=None,test_size=7,**kwargs):
    ranked=compare_methods(series,methods,test_size,**kwargs)
    return ranked[0]["method"] if ranked else None

def walk_forward(series,method="ses",min_train=7,**kwargs):
    vals=validate_series(series)
    if min_train<1 or min_train>=len(vals): raise ValidationError("invalid min_train")
    actual=[]; predicted=[]
    for i in range(min_train,len(vals)):
        pts=METHODS[method](vals[:i],1,**kwargs)
        predicted.append(pts[0].value); actual.append(vals[i])
    result=accuracy_report(actual,predicted); result.update({"method":method,"actual":actual,"predicted":predicted})
    return result
