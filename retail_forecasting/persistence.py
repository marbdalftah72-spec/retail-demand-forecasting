"""JSON persistence for records, products and forecasts."""
import json
from pathlib import Path
from .models import SaleRecord, Product, Store
from .errors import PersistenceError

def _write(path,data):
    try:
        p=Path(path); p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(json.dumps(data,indent=2),encoding="utf-8"); return str(p)
    except OSError as exc: raise PersistenceError(str(exc)) from exc

def _read(path):
    try: return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as exc: raise PersistenceError(str(exc)) from exc

def save_sales(records,path): return _write(path,[r.to_dict() for r in records])
def load_sales(path): return [SaleRecord.from_dict(d) for d in _read(path)]
def save_products(products,path): return _write(path,[p.to_dict() for p in products])
def load_products(path): return [Product(**d) for d in _read(path)]
def save_stores(stores,path): return _write(path,[s.to_dict() for s in stores])
def load_stores(path): return [Store(**d) for d in _read(path)]
def save_forecast(result,path): return _write(path,result.to_dict())
def load_json(path): return _read(path)
def save_json(data,path): return _write(path,data)
