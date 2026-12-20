"""Domain models."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from datetime import date
from typing import List, Optional

@dataclass
class Product:
    sku: str
    name: str
    category: str = "general"
    unit_cost: float = 0.0
    unit_price: float = 0.0
    lead_time_days: int = 7
    def margin(self) -> float:
        return self.unit_price - self.unit_cost
    def margin_pct(self) -> float:
        return (self.margin() / self.unit_price * 100) if self.unit_price else 0.0
    def to_dict(self): return asdict(self)

@dataclass
class Store:
    store_id: str
    name: str
    region: str = ""
    capacity: int = 0
    def to_dict(self): return asdict(self)

@dataclass
class SaleRecord:
    sku: str
    store_id: str
    day: date
    units: float
    price: float = 0.0
    promotion: bool = False
    def revenue(self) -> float: return self.units * self.price
    def to_dict(self):
        d = asdict(self); d["day"] = self.day.isoformat(); return d
    @classmethod
    def from_dict(cls, d):
        return cls(sku=d["sku"], store_id=d["store_id"],
                   day=date.fromisoformat(d["day"]), units=float(d["units"]),
                   price=float(d.get("price", 0)), promotion=bool(d.get("promotion", False)))

@dataclass
class ForecastPoint:
    step: int
    value: float
    lower: float = 0.0
    upper: float = 0.0
    def to_dict(self): return asdict(self)

@dataclass
class ForecastResult:
    sku: str
    store_id: str
    method: str
    points: List[ForecastPoint] = field(default_factory=list)
    def total(self) -> float: return sum(p.value for p in self.points)
    def mean(self) -> float: return self.total() / len(self.points) if self.points else 0.0
    def peak(self) -> Optional[ForecastPoint]:
        return max(self.points, key=lambda p: p.value) if self.points else None
    def to_dict(self):
        return {"sku": self.sku, "store_id": self.store_id, "method": self.method,
                "points": [p.to_dict() for p in self.points], "total": self.total()}
