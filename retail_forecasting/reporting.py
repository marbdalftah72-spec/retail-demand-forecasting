"""Text / Markdown / JSON reporting."""
import json
from .statistics import summarize

def forecast_table(result):
    lines=[f"Forecast sku={result.sku} store={result.store_id} method={result.method}",
           "step  value    lower    upper"]
    for p in result.points:
        lines.append(f"{p.step:>4}  {p.value:8.2f} {p.lower:8.2f} {p.upper:8.2f}")
    lines.append(f"total={result.total():.2f} mean={result.mean():.2f}")
    return "\n".join(lines)

def markdown_report(title,series,result=None,extra=None):
    s=summarize(series)
    lines=[f"# {title}","","## History",
           f"- count: {s['count']}","- mean: %.2f"%s['mean'],"- median: %.2f"%s['median'],
           "- min: %.2f"%s['min'],"- max: %.2f"%s['max'],"- stdev: %.2f"%s['stdev'],""]
    if result is not None:
        lines+=["## Forecast",f"- method: {result.method}",f"- horizon: {len(result.points)}",
                "- total: %.2f"%result.total(),"- mean: %.2f"%result.mean(),"",
                "| step | value | lower | upper |","|---|---|---|---|"]
        for p in result.points:
            lines.append(f"| {p.step} | {p.value:.2f} | {p.lower:.2f} | {p.upper:.2f} |")
        lines.append("")
    if extra:
        lines.append("## Details")
        for k,v in extra.items(): lines.append(f"- {k}: {v}")
    return "\n".join(lines)+"\n"

def json_report(series,result=None,extra=None):
    data={"history":summarize(series)}
    if result is not None: data["forecast"]=result.to_dict()
    if extra: data["extra"]=extra
    return json.dumps(data,indent=2)

def comparison_table(rows):
    lines=["method            mae      rmse     mape%"]
    for r in rows:
        if "error" in r: lines.append(f"{r['method']:<18} error: {r['error']}")
        else: lines.append(f"{r['method']:<18}{r['mae']:8.2f} {r['rmse']:8.2f} {r['mape']:8.2f}")
    return "\n".join(lines)

def inventory_report(plan):
    return "\n".join(f"{k}: {v}" for k,v in plan.items())
