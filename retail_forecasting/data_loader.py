"""CSV/JSON loading and synthetic data generation."""
import csv, json, math, random
from datetime import date, timedelta
from pathlib import Path
from .models import SaleRecord, Product, Store
from .errors import ValidationError

def load_sales_csv(path):
    records=[]
    with open(path,newline="",encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            records.append(SaleRecord(
                sku=row["sku"],store_id=row["store_id"],
                day=date.fromisoformat(row["day"]),units=float(row["units"]),
                price=float(row.get("price") or 0),
                promotion=str(row.get("promotion","")).lower() in ("1","true","yes")))
    return records

def load_sales_json(path):
    data=json.loads(Path(path).read_text(encoding="utf-8"))
    return [SaleRecord.from_dict(d) for d in data]

def parse_series_text(text):
    vals=[]
    for part in str(text).replace(";",",").split(","):
        part=part.strip()
        if part: vals.append(float(part))
    if not vals: raise ValidationError("no numeric values found")
    return vals

def series_for(records,sku=None,store_id=None):
    filtered=[r for r in records if (sku is None or r.sku==sku) and (store_id is None or r.store_id==store_id)]
    filtered.sort(key=lambda r:r.day)
    return [float(r.units) for r in filtered]

def group_series(records):
    groups={}
    for r in sorted(records,key=lambda x:x.day):
        groups.setdefault((r.sku,r.store_id),[]).append(float(r.units))
    return groups

def revenue_by_sku(records):
    out={}
    for r in records: out[r.sku]=out.get(r.sku,0.0)+r.revenue()
    return out

def generate_synthetic(days=90,base=100,trend=0.2,weekly_amplitude=20,noise=5,seed=42,
                       sku="SKU-1",store_id="STORE-1",start=None,price=10.0):
    rng=random.Random(seed); start=start or date(2025,1,1); records=[]
    for i in range(days):
        seasonal=weekly_amplitude*math.sin(2*math.pi*(i%7)/7)
        units=max(0.0,base+trend*i+seasonal+rng.gauss(0,noise))
        records.append(SaleRecord(sku=sku,store_id=store_id,day=start+timedelta(days=i),
                                  units=round(units,2),price=price,promotion=(i%21==0)))
    return records

def demo_catalog():
    products=[Product("SKU-1","Everyday Widget","general",4.0,10.0,7),
              Product("SKU-2","Premium Gadget","electronics",30.0,59.0,14),
              Product("SKU-3","Seasonal Item","seasonal",2.0,6.0,5)]
    stores=[Store("STORE-1","Central","north",10000),Store("STORE-2","South","south",8000)]
    return products,stores
