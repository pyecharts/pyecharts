import json
import unittest
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import EffectScatter
from pyecharts.faker import Faker


class TestEffectScatterChart(unittest.TestCase):
    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_effectscatter_base(self, fake_writer):
        c = EffectScatter().add_xaxis(Faker.choose()).add_yaxis("", Faker.values())
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_effectscatter_item_base(self, fake_writer):
        x_axis = Faker.choose()
        chart_item = [
            opts.EffectScatterItem(name=d[0], value=d[1])
            for d in list(zip(x_axis, Faker.values()))
        ]

        c = EffectScatter().add_xaxis(x_axis).add_yaxis("", chart_item)
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    def test_effectscatter_dict_items_preserved(self):
        items = [
            {"name": "a", "value": 10},
            {"name": "b", "value": 20},
        ]
        c = EffectScatter().add_xaxis(["a", "b"]).add_yaxis("s", items)
        self.assertEqual(c.options["series"][0]["data"], items)
        serialized = json.loads(c.dump_options())["series"][0]["data"]
        self.assertEqual(serialized, items)

    def test_effectscatter_mixed_item_and_dict_preserved(self):
        item_obj = opts.EffectScatterItem(name="a", value=10)
        item_dict = {"name": "b", "value": 20}
        c = EffectScatter().add_xaxis(["a", "b"]).add_yaxis("s", [item_obj, item_dict])
        self.assertEqual(c.options["series"][0]["data"], [item_obj, item_dict])
        serialized = json.loads(c.dump_options())["series"][0]["data"]
        self.assertEqual(serialized[0]["name"], "a")
        self.assertEqual(serialized[0]["value"], 10)
        self.assertEqual(serialized[1], item_dict)

    def test_effectscatter_without_add_xaxis(self):
        points = [[10, 20], [30, 40]]
        c = EffectScatter().add_yaxis("s", points)
        self.assertEqual(c.options["series"][0]["data"], points)

    def test_effectscatter_empty_xaxis_preserves_data(self):
        points = [[10, 20], [30, 40]]
        c = EffectScatter().add_xaxis([]).add_yaxis("s", points)
        self.assertEqual(c.options["series"][0]["data"], points)

    def test_effectscatter_empty_xaxis_preserves_scalars(self):
        c = EffectScatter().add_xaxis([]).add_yaxis("s", [10, 20])
        self.assertEqual(c.options["series"][0]["data"], [10, 20])

    def test_effectscatter_empty_yaxis(self):
        c = EffectScatter().add_xaxis(["a", "b"]).add_yaxis("s", [])
        self.assertEqual(c.options["series"][0]["data"], [])

    def test_effectscatter_pairs_with_xaxis_index(self):
        c = (
            EffectScatter()
            .add_xaxis(["a", "b"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["x1", "x2"])
            .add_yaxis("s", [10, 20], xaxis_index=1)
        )
        series = json.loads(c.dump_options())["series"][0]
        self.assertEqual(series["xAxisIndex"], 1)
        self.assertEqual(series["data"], [["x1", 10], ["x2", 20]])

    def test_effectscatter_pairs_with_xaxis_index_zero(self):
        c = (
            EffectScatter()
            .add_xaxis(["a", "b"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["x1", "x2"])
            .add_yaxis("s", [10, 20], xaxis_index=0)
        )
        series = json.loads(c.dump_options())["series"][0]
        self.assertEqual(series["xAxisIndex"], 0)
        self.assertEqual(series["data"], [["a", 10], ["b", 20]])

    def test_effectscatter_pairs_with_xaxis_id(self):
        c = (
            EffectScatter()
            .add_xaxis(["a", "b"])
            .extend_axis(
                xaxis={"type": "category", "id": "second"}, xaxis_data=["x1", "x2"]
            )
            .add_yaxis("s", [10, 20], xaxis_id="second")
        )
        series = json.loads(c.dump_options())["series"][0]
        self.assertNotIn("xAxisIndex", series)
        self.assertEqual(series["xAxisId"], "second")
        self.assertEqual(series["data"], [["x1", 10], ["x2", 20]])

    def test_effectscatter_unmatched_xaxis_id_falls_back(self):
        c = (
            EffectScatter()
            .add_xaxis(["a", "b"])
            .extend_axis(
                xaxis={"type": "category", "id": "second"}, xaxis_data=["x1", "x2"]
            )
            .add_yaxis("s", [10, 20], xaxis_id="missing")
        )
        series = json.loads(c.dump_options())["series"][0]
        self.assertNotIn("xAxisIndex", series)
        self.assertEqual(series["xAxisId"], "missing")
        self.assertEqual(series["data"], [["a", 10], ["b", 20]])

    def test_effectscatter_extend_axis_none_data_falls_back(self):
        c = (
            EffectScatter()
            .add_xaxis(["a", "b"])
            .extend_axis(xaxis=opts.AxisOpts())
            .add_yaxis("s", [10, 20], xaxis_index=1)
        )
        self.assertEqual(c.options["series"][0]["data"], [["a", 10], ["b", 20]])

    def test_effectscatter_scalar_pairing_unchanged(self):
        c = EffectScatter().add_xaxis(["a", "b"]).add_yaxis("s", [10, 20])
        self.assertEqual(c.options["series"][0]["data"], [["a", 10], ["b", 20]])

    def test_effectscatter_bool_xaxis_index_does_not_select_axis(self):
        for flag in (True, False):
            with self.subTest(xaxis_index=flag):
                c = (
                    EffectScatter()
                    .add_xaxis(["a", "b"])
                    .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["x1", "x2"])
                    .add_yaxis("s", [10, 20], xaxis_index=flag)
                )
                self.assertEqual(c.options["series"][0]["data"], [["a", 10], ["b", 20]])

    def test_effectscatter_negative_xaxis_index_falls_back(self):
        c = (
            EffectScatter()
            .add_xaxis(["a", "b"])
            .extend_axis(xaxis=opts.AxisOpts(), xaxis_data=["x1", "x2"])
            .add_yaxis("s", [10, 20], xaxis_index=-1)
        )
        self.assertEqual(c.options["series"][0]["data"], [["a", 10], ["b", 20]])

    def test_effectscatter_out_of_range_xaxis_index_falls_back(self):
        c = (
            EffectScatter()
            .add_xaxis(["a", "b"])
            .add_yaxis("s", [10, 20], xaxis_index=99)
        )
        self.assertEqual(c.options["series"][0]["data"], [["a", 10], ["b", 20]])

    def test_effectscatter_none_xaxis_option_handled(self):
        c = EffectScatter().add_xaxis(["a", "b"])
        c.options["xAxis"] = None
        c.add_yaxis("s", [10, 20], xaxis_id="second")
        self.assertEqual(c.options["series"][0]["data"], [["a", 10], ["b", 20]])
