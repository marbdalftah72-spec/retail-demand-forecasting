"""Anomaly / outlier detection."""
from .statistics import mean, stdev, quantile
from .validation import validate_series

def zscore_anomalies(series,threshold=3.0):
    vals=validate_series(series)
    if len(vals)<2: return []
    m,s=mean(vals),stdev(vals)
    if s==0: return []
    return [i for i,v in enumerate(vals) if abs(v-m)/s>threshold]

def iqr_anomalies(series,factor=1.5):
    vals=validate_series(series)
    q1,q3=quantile(vals,0.25),quantile(vals,0.75); iqr=q3-q1
    lo,hi=q1-factor*iqr,q3+factor*iqr
    return [i for i,v in enumerate(vals) if v<lo or v>hi]

def spike_detection(series,ratio=2.0):
    vals=validate_series(series); out=[]
    for i in range(1,len(vals)):
        if vals[i-1]>0 and vals[i]/vals[i-1]>=ratio: out.append(i)
    return out

def clean_series(series,method="iqr"):
    vals=validate_series(series)
    idx=set(iqr_anomalies(vals) if method=="iqr" else zscore_anomalies(vals))
    if not idx: return list(vals)
    m=mean([v for i,v in enumerate(vals) if i not in idx]) if len(idx)<len(vals) else mean(vals)
    return [m if i in idx else v for i,v in enumerate(vals)]

def anomaly_report(series):
    return {"zscore":zscore_anomalies(series),"iqr":iqr_anomalies(series),"spikes":spike_detection(series)}
