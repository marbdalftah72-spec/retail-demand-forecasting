import unittest, tempfile, os, json, csv
from datetime import date
from retail_forecasting import RetailForecastAPI, ForecastPipeline, __version__
from retail_forecasting.models import Product, SaleRecord
from retail_forecasting.data_loader import generate_synthetic, parse_series_text, load_sales_csv
from retail_forecasting.persistence import save_sales, load_sales, save_products, load_products
from retail_forecasting.reporting import forecast_table, markdown_report, json_report
from retail_forecasting.forecasting import forecast
from retail_forecasting.cli import main
from retail_forecasting.errors import NotFoundError, ValidationError

def seeded_api():
    api=RetailForecastAPI()
    api.create_product({"sku":"SKU-1","name":"Widget","unit_cost":4,"unit_price":10})
    api.create_store({"store_id":"STORE-1","name":"Central"})
    api.add_sales(generate_synthetic(days=60))
    return api

class TestAPI(unittest.TestCase):
    def test_version(self): self.assertEqual(__version__,"1.0.0")
    def test_create_get_product(self):
        api=seeded_api(); self.assertEqual(api.get_product("SKU-1")["name"],"Widget")
    def test_duplicate_product(self):
        api=seeded_api()
        with self.assertRaises(ValidationError):
            api.create_product({"sku":"SKU-1","name":"Dup"})
    def test_missing_product(self):
        with self.assertRaises(NotFoundError): RetailForecastAPI().get_product("X")
    def test_delete_product(self):
        api=seeded_api(); api.delete_product("SKU-1"); self.assertEqual(api.list_products(),[])
    def test_stores(self): self.assertEqual(len(seeded_api().list_stores()),1)
    def test_sales_list_filter(self): self.assertEqual(len(seeded_api().list_sales(sku="SKU-1")),60)
    def test_api_forecast(self):
        out=seeded_api().forecast("SKU-1","STORE-1",horizon=7)
        self.assertEqual(len(out["points"]),7)
    def test_api_compare(self): self.assertTrue(seeded_api().compare("SKU-1","STORE-1"))
    def test_api_inventory(self):
        plan=seeded_api().inventory("SKU-1","STORE-1",on_hand=100)
        self.assertIn("reorder_point",plan)
    def test_api_health(self): self.assertEqual(seeded_api().health()["status"],"ok")
    def test_api_revenue(self): self.assertGreater(seeded_api().revenue()["SKU-1"],0)
    def test_api_methods(self): self.assertIn("holt",seeded_api().methods())
    def test_forecast_missing(self):
        with self.assertRaises(NotFoundError): RetailForecastAPI().forecast("X","Y")

class TestPipelineData(unittest.TestCase):
    def test_pipeline_series(self):
        out=ForecastPipeline(horizon=7).run_series([10,12,11,13,12,14,13,15]*4,"SKU-1","STORE-1")
        self.assertEqual(len(out["forecast"]["points"]),7); self.assertIn("inventory",out)
    def test_pipeline_records(self):
        out=ForecastPipeline(horizon=7).run_records(generate_synthetic(days=60))
        self.assertEqual(out["group_count"],1); self.assertIn("SKU-1",out["segments"])
    def test_synthetic_deterministic(self):
        a=generate_synthetic(days=10,seed=1); b=generate_synthetic(days=10,seed=1)
        self.assertEqual([r.units for r in a],[r.units for r in b])
    def test_parse_series(self): self.assertEqual(parse_series_text("1, 2,3"),[1,2,3])
    def test_product_margin(self):
        p=Product("A","a",unit_cost=4,unit_price=10)
        self.assertEqual(p.margin(),6); self.assertEqual(p.margin_pct(),60)
    def test_sale_revenue_roundtrip(self):
        r=SaleRecord("A","S",date(2025,1,1),5,price=2)
        self.assertEqual(r.revenue(),10); self.assertEqual(SaleRecord.from_dict(r.to_dict()).units,5)

class TestPersistenceReportingCLI(unittest.TestCase):
    def test_sales_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path=os.path.join(d,"sales.json"); save_sales(generate_synthetic(days=5),path)
            self.assertEqual(len(load_sales(path)),5)
    def test_products_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path=os.path.join(d,"p.json"); save_products([Product("A","a")],path)
            self.assertEqual(load_products(path)[0].sku,"A")
    def test_csv_load(self):
        with tempfile.TemporaryDirectory() as d:
            path=os.path.join(d,"s.csv")
            with open(path,"w",newline="") as fh:
                w=csv.writer(fh); w.writerow(["sku","store_id","day","units","price","promotion"])
                w.writerow(["A","S","2025-01-01",10,2,"true"])
            recs=load_sales_csv(path); self.assertTrue(recs[0].promotion)
    def test_reporting(self):
        r=forecast([10,12,11,13],3)
        self.assertIn("total",forecast_table(r))
        self.assertIn("# Report",markdown_report("Report",[10,12],r))
        self.assertIn("forecast",json.loads(json_report([10,12],r)))
    def test_cli_forecast(self): self.assertEqual(main(["forecast","--series","10,12,11,13","--horizon","3"]),0)
    def test_cli_methods(self): self.assertEqual(main(["methods"]),0)
    def test_cli_stats(self): self.assertEqual(main(["stats","--series","1,2,3"]),0)
    def test_cli_demo(self): self.assertEqual(main(["demo","--days","30","--horizon","7"]),0)
    def test_cli_compare(self): self.assertEqual(main(["compare","--series","10,11,12,13,14,15,16,17","--test-size","2"]),0)
    def test_cli_inventory(self): self.assertEqual(main(["inventory","--series","10,12,11","--on-hand","50"]),0)

if __name__=="__main__": unittest.main()
