"""In-memory API-like interface (no network, no framework)."""
from .models import Product, Store, SaleRecord
from .validation import validate_product, validate_sale, require_non_empty
from .errors import NotFoundError, ValidationError
from .data_loader import series_for, revenue_by_sku
from .forecasting import forecast, METHODS
from .backtesting import compare_methods
from .pipeline import ForecastPipeline
from .inventory import inventory_plan
from .statistics import mean, stdev

class RetailForecastAPI:
    """Dict-style API mirroring REST resources: products, stores, sales, forecasts."""
    def __init__(self):
        self.products={}; self.stores={}; self.sales=[]

    # Products
    def create_product(self,data):
        p=Product(**data) if isinstance(data,dict) else data
        validate_product(p)
        if p.sku in self.products: raise ValidationError(f"duplicate sku {p.sku}")
        self.products[p.sku]=p; return p.to_dict()
    def get_product(self,sku):
        if sku not in self.products: raise NotFoundError(sku)
        return self.products[sku].to_dict()
    def list_products(self): return [p.to_dict() for p in self.products.values()]
    def delete_product(self,sku):
        if sku not in self.products: raise NotFoundError(sku)
        del self.products[sku]; return {"deleted":sku}

    # Stores
    def create_store(self,data):
        s=Store(**data) if isinstance(data,dict) else data
        require_non_empty(s.store_id,"store_id"); require_non_empty(s.name,"name")
        if s.store_id in self.stores: raise ValidationError("duplicate store")
        self.stores[s.store_id]=s; return s.to_dict()
    def get_store(self,store_id):
        if store_id not in self.stores: raise NotFoundError(store_id)
        return self.stores[store_id].to_dict()
    def list_stores(self): return [s.to_dict() for s in self.stores.values()]

    # Sales
    def add_sale(self,data):
        r=SaleRecord.from_dict(data) if isinstance(data,dict) else data
        validate_sale(r); self.sales.append(r); return r.to_dict()
    def add_sales(self,items): return [self.add_sale(i) for i in items]
    def list_sales(self,sku=None,store_id=None):
        return [r.to_dict() for r in self.sales
                if (sku is None or r.sku==sku) and (store_id is None or r.store_id==store_id)]
    def series(self,sku,store_id): return series_for(self.sales,sku,store_id)

    # Forecasting
    def methods(self): return sorted(METHODS)
    def forecast(self,sku,store_id,horizon=14,method="ses",**kwargs):
        series=self.series(sku,store_id)
        if not series: raise NotFoundError(f"no sales for {sku}@{store_id}")
        return forecast(series,horizon,method=method,sku=sku,store_id=store_id,**kwargs).to_dict()
    def compare(self,sku,store_id,test_size=7):
        series=self.series(sku,store_id)
        if not series: raise NotFoundError(f"no sales for {sku}@{store_id}")
        return [{k:v for k,v in r.items() if k not in ("actual","predicted")}
                for r in compare_methods(series,test_size=test_size)]
    def pipeline(self,horizon=14,method="auto"):
        return ForecastPipeline(horizon=horizon,method=method).run_records(self.sales)
    def inventory(self,sku,store_id,on_hand=0,horizon_days=14,lead_time_days=7,service_level=0.95):
        series=self.series(sku,store_id)
        if not series: raise NotFoundError(f"no sales for {sku}@{store_id}")
        return inventory_plan(mean(series),stdev(series) if len(series)>1 else 0.0,
                              lead_time_days,on_hand,horizon_days,service_level)
    def revenue(self): return revenue_by_sku(self.sales)
    def health(self): return {"status":"ok","products":len(self.products),
                              "stores":len(self.stores),"sales":len(self.sales)}
