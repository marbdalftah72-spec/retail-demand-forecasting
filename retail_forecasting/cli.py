"""Command-line interface: python -m retail_forecasting <command> ..."""
import argparse, json, sys
from .data_loader import parse_series_text, generate_synthetic, series_for, load_sales_csv, load_sales_json
from .forecasting import forecast, METHODS
from .backtesting import compare_methods
from .reporting import forecast_table, markdown_report, json_report, comparison_table
from .pipeline import ForecastPipeline
from .inventory import inventory_plan
from .statistics import mean, stdev, summarize

def build_parser():
    p=argparse.ArgumentParser(prog="retail-forecasting",description="Retail demand forecasting toolkit")
    sub=p.add_subparsers(dest="command",required=True)
    f=sub.add_parser("forecast",help="forecast a comma-separated series")
    f.add_argument("--series",required=True); f.add_argument("--horizon",type=int,default=7)
    f.add_argument("--method",default="ses",choices=sorted(METHODS))
    f.add_argument("--format",default="text",choices=["text","json","markdown"])
    c=sub.add_parser("compare",help="backtest all methods")
    c.add_argument("--series",required=True); c.add_argument("--test-size",type=int,default=7)
    d=sub.add_parser("demo",help="run pipeline on synthetic data")
    d.add_argument("--days",type=int,default=90); d.add_argument("--horizon",type=int,default=14)
    d.add_argument("--seed",type=int,default=42)
    s=sub.add_parser("stats",help="summarize a series"); s.add_argument("--series",required=True)
    i=sub.add_parser("inventory",help="inventory plan from a series")
    i.add_argument("--series",required=True); i.add_argument("--on-hand",type=float,default=0)
    i.add_argument("--lead-time",type=int,default=7); i.add_argument("--horizon",type=int,default=14)
    fl=sub.add_parser("forecast-file",help="forecast from CSV/JSON sales file")
    fl.add_argument("path"); fl.add_argument("--sku",default=None); fl.add_argument("--store",default=None)
    fl.add_argument("--horizon",type=int,default=14); fl.add_argument("--method",default="ses",choices=sorted(METHODS))
    sub.add_parser("methods",help="list forecasting methods")
    return p

def main(argv=None):
    args=build_parser().parse_args(argv)
    try:
        if args.command=="methods":
            print("\n".join(sorted(METHODS)))
        elif args.command=="forecast":
            series=parse_series_text(args.series)
            result=forecast(series,args.horizon,method=args.method)
            print(json_report(series,result) if args.format=="json"
                  else markdown_report("Demand Forecast",series,result) if args.format=="markdown"
                  else forecast_table(result))
        elif args.command=="compare":
            series=parse_series_text(args.series)
            print(comparison_table(compare_methods(series,test_size=args.test_size)))
        elif args.command=="stats":
            print(json.dumps(summarize(parse_series_text(args.series)),indent=2))
        elif args.command=="inventory":
            series=parse_series_text(args.series)
            plan=inventory_plan(mean(series),stdev(series) if len(series)>1 else 0,
                                args.lead_time,args.on_hand,args.horizon)
            print(json.dumps(plan,indent=2))
        elif args.command=="demo":
            records=generate_synthetic(days=args.days,seed=args.seed)
            out=ForecastPipeline(horizon=args.horizon).run_records(records)
            print(json.dumps(out,indent=2,default=str))
        elif args.command=="forecast-file":
            records=load_sales_json(args.path) if args.path.endswith(".json") else load_sales_csv(args.path)
            series=series_for(records,args.sku,args.store)
            result=forecast(series,args.horizon,method=args.method,sku=args.sku or "",store_id=args.store or "")
            print(forecast_table(result))
    except Exception as exc:
        print(f"error: {exc}",file=sys.stderr); return 1
    return 0

if __name__=="__main__":
    raise SystemExit(main())
