"""ABC / XYZ product segmentation."""
from .statistics import coefficient_of_variation
from .errors import ValidationError

def abc_classification(revenue_by_sku):
    if not revenue_by_sku: raise ValidationError("revenue_by_sku required")
    items=sorted(revenue_by_sku.items(),key=lambda kv:kv[1],reverse=True)
    total=sum(v for _,v in items)
    if total<=0: raise ValidationError("total revenue must be positive")
    result={}; cumulative=0.0
    for sku,rev in items:
        share_before=cumulative/total
        cumulative+=rev
        result[sku]="A" if share_before<0.80 else ("B" if share_before<0.95 else "C")
    return result

def xyz_classification(series_by_sku):
    result={}
    for sku,series in series_by_sku.items():
        cv=coefficient_of_variation(series) if series else 0.0
        result[sku]="X" if cv<0.5 else ("Y" if cv<1.0 else "Z")
    return result

def abc_xyz_matrix(revenue_by_sku,series_by_sku):
    abc=abc_classification(revenue_by_sku); xyz=xyz_classification(series_by_sku)
    return {sku:abc[sku]+xyz.get(sku,"Z") for sku in abc}

def segment_summary(matrix):
    summary={}
    for seg in matrix.values(): summary[seg]=summary.get(seg,0)+1
    return summary

def top_skus(revenue_by_sku,n=5):
    return [sku for sku,_ in sorted(revenue_by_sku.items(),key=lambda kv:kv[1],reverse=True)[:n]]
