"""End-to-end forecasting pipeline."""
from .anomaly import clean_series, anomaly_report
from .backtesting import compare_methods, best_method
from .data_loader import series_for, group_series, revenue_by_sku
from .forecasting import forecast
from .inventory import inventory_plan
from .segmentation import abc_xyz_matrix
from .statistics import summarize, stdev, mean
from .seasonality import seasonal_indices, seasonal_strength

class ForecastPipeline:
    def __init__(self,horizon=14,method="auto",clean=True,period=7):
        self.horizon=horizon; self.method=method; self.clean=clean; self.period=period

    def run_series(self,series,sku="",store_id=""):
        raw=list(series)
        cleaned=clean_series(raw) if self.clean and len(raw)>=4 else [float(v) for v in raw]
        method=self.method
        comparison=[]
        if method=="auto":
            test_size=min(7,max(1,len(cleaned)//4))
            comparison=compare_methods(cleaned,test_size=test_size)
            method=comparison[0]["method"] if comparison else "ses"
        result=forecast(cleaned,self.horizon,method=method,sku=sku,store_id=store_id,
                        **({"period":self.period} if method in ("seasonal_naive","seasonal_trend") and len(cleaned)>=self.period else {}))
        plan=inventory_plan(mean(cleaned),stdev(cleaned) if len(cleaned)>1 else 0.0,
                            lead_time_days=7,on_hand=0,horizon_days=self.horizon)
        out={"sku":sku,"store_id":store_id,"method":method,"history":summarize(cleaned),
             "anomalies":anomaly_report(raw),"forecast":result.to_dict(),
             "inventory":plan,"comparison":[{k:v for k,v in r.items() if k not in ("actual","predicted")} for r in comparison]}
        if len(cleaned)>=self.period:
            out["seasonal_indices"]=seasonal_indices(cleaned,self.period)
            out["seasonal_strength"]=seasonal_strength(cleaned,self.period)
        return out

    def run_records(self,records):
        groups=group_series(records); results={}
        for (sku,store),series in groups.items():
            results[f"{sku}@{store}"]=self.run_series(series,sku,store)
        rev=revenue_by_sku(records)
        series_by_sku={}
        for (sku,_store),series in groups.items(): series_by_sku.setdefault(sku,[]).extend(series)
        segments=abc_xyz_matrix(rev,series_by_sku) if rev else {}
        return {"groups":results,"revenue_by_sku":rev,"segments":segments,"group_count":len(results)}
