import json
import unittest
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import Bar, Pie
from pyecharts.faker import Faker


class TestPieChart(unittest.TestCase):
    def test_pie_shows_items_added_before_rendering(self):
        items = [opts.PieItem("A", 1)]
        chart = Pie().add("a", items)
        items.append(opts.PieItem("B", 2))
        data = json.loads(chart.dump_options())["series"][0]["data"]
        self.assertEqual(["A", "B"], [item["name"] for item in data])

    def test_pie_does_not_change_the_given_pairs(self):
        pairs = [("A", 1), opts.PieItem("B", 2)]
        before = list(pairs)
        Pie().add("a", pairs)
        self.assertEqual(before, pairs)

    def test_pie_dict_items(self):
        item = {"name": "A", "value": 1, "itemStyle": {"color": "red"}}
        chart = Pie().add("a", [item, ("B", 2), opts.PieItem("C", 3)])
        data = json.loads(chart.dump_options())["series"][0]["data"]
        self.assertEqual([item, {"name": "B", "value": 2}], data[:2])
        self.assertEqual(["A", "B", "C"], chart.options["legend"][0]["data"])
        self.assertEqual("C", data[2]["name"])

    def test_duplicate_legend_names_keep_first_position(self):
        entries = ["A", "A", "a", "B"]
        chart = Pie().set_global_opts(legend_opts={"data": entries})
        chart.add("next", [("A", 1), ("a", 2), ("C", 3), ("C", 4)])
        self.assertEqual(chart.options["legend"][0]["data"], ["A", "a", "B", "C"])
        self.assertEqual(entries, ["A", "A", "a", "B"])

    def test_custom_legend_entries(self):
        entries = [{"name": "A", "icon": "circle"}, "B"]
        chart = Pie().set_global_opts(legend_opts={"data": entries})
        chart.add("next", [("A", 1), ("C", 2), ("C", 3)])
        self.assertEqual(chart.options["legend"][0]["data"], entries + ["C"])

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_pie_base(self, fake_writer):
        c = (
            Pie()
            .add("", [list(z) for z in zip(Faker.choose(), Faker.values())])
            .set_series_opts(label_opts=opts.LabelOpts(formatter="{b}: {c}"))
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_pie_item_base(self, fake_writer):
        d = [
            opts.PieItem(name="河马", value=131),
            opts.PieItem(name="蟒蛇", value=89),
            opts.PieItem(name="老虎", value=149),
            opts.PieItem(name="大象", value=178),
        ]
        c = (
            Pie()
            .add("", d)
            .set_series_opts(label_opts=opts.LabelOpts(formatter="{b}: {c}"))
        )
        self.assertEqual(
            c.options["legend"][0]["data"], [item.opts["name"] for item in d]
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    def test_pie_empty_data_pair(self):
        chart = Pie().add("empty", [])
        self.assertEqual(chart.options["series"][0]["data"], [])
        self.assertEqual(chart.options["legend"][0]["data"], [])

    def test_pie_item_legend_preserves_existing_names(self):
        chart = Pie().add("first", [("B", 1), ("A", 2)])
        chart.add(
            "second",
            [
                opts.PieItem(name="B", value=3),
                opts.PieItem(value=4),
                opts.PieItem(name="C", value=5),
            ],
        )
        self.assertEqual(chart.options["legend"][0]["data"], ["B", "A", "C"])

    def test_pie_dataset_uses_encoded_item_names_for_legend(self):
        for source in (
            [[8, "North"], [11, "South"]],
            [{"sales": 8, "region": "North"}, {"sales": 11, "region": "South"}],
        ):
            with self.subTest(source=source):
                encode = {"itemName": "region", "value": "sales"}
                chart = (
                    Pie()
                    .add_dataset(
                        source=source,
                        dimensions=["sales", "region"],
                        source_header=False,
                    )
                    .add("Sales", [], encode=encode)
                )
                options = chart.get_options()
                self.assertNotIn("data", options["legend"][0])
                self.assertEqual(options["dataset"][0]["source"], source)
                self.assertEqual(options["series"][0]["encode"], encode)

    def test_pie_dataset_keeps_explicit_legend(self):
        for names in (["North"], []):
            with self.subTest(names=names):
                chart = (
                    Pie()
                    .add_dataset(
                        source=[["North", 8], ["South", 11]], source_header=False
                    )
                    .set_global_opts(legend_opts={"data": names})
                    .add("Sales", [])
                )
                self.assertEqual(chart.get_options()["legend"][0]["data"], names)

    def test_overlap_with_dataset_pie(self):
        source = [["region", "sales"], ["North", 8], ["South", 11]]
        pie = Pie().add_dataset(source=source).add("Sales", [])
        bar = Bar().add_dataset(source=source).add_yaxis("Total", [])
        bar.overlap(pie).add_yaxis("Other", [])
        self.assertEqual(len(bar.options["series"]), 3)
        self.assertNotIn("data", bar.get_options()["legend"][0])

        bar = Bar().add_dataset(source=source).add_yaxis("Total", [])
        bar.set_global_opts(legend_opts={"data": ["Total"]}).overlap(pie)
        self.assertEqual(bar.get_options()["legend"][0]["data"], ["Total"])

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_pie_dataset(self, fake_writer):
        c = (
            Pie()
            .add_dataset(
                source=[
                    ["product", "2012", "2013", "2014", "2015", "2016", "2017"],
                    ["Matcha Latte", 41.1, 30.4, 65.1, 53.3, 83.8, 98.7],
                    ["Milk Tea", 86.5, 92.1, 85.7, 83.1, 73.4, 55.1],
                    ["Cheese Cocoa", 24.1, 67.2, 79.5, 86.4, 65.2, 82.5],
                    ["Walnut Brownie", 55.2, 67.1, 69.2, 72.4, 53.9, 39.1],
                ]
            )
            .add(
                series_name="Matcha Latte",
                data_pair=[],
                radius=60,
                center=["25%", "30%"],
                encode={"itemName": "product", "value": "2012"},
            )
            .add(
                series_name="Milk Tea",
                data_pair=[],
                radius=60,
                center=["75%", "30%"],
                encode={"itemName": "product", "value": "2013"},
            )
            .add(
                series_name="Cheese Cocoa",
                data_pair=[],
                radius=60,
                center=["25%", "75%"],
                encode={"itemName": "product", "value": "2014"},
            )
            .add(
                series_name="Walnut Brownie",
                data_pair=[],
                radius=60,
                center=["75%", "75%"],
                encode={"itemName": "product", "value": "2015"},
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(title="Dataset simple pie example"),
                legend_opts=opts.LegendOpts(pos_left="30%", pos_top="2%"),
            )
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")
        self.assertIn("dataset", content)
