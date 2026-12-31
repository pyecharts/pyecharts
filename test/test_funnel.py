import json
import unittest
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import Funnel
from pyecharts.faker import Faker


class TestFunnelChart(unittest.TestCase):
    def test_funnel_shows_items_added_before_rendering(self):
        items = [opts.FunnelItem("A", 1)]
        chart = Funnel().add("a", items)
        items.append(opts.FunnelItem("B", 2))
        data = json.loads(chart.dump_options())["series"][0]["data"]
        self.assertEqual(["A", "B"], [item["name"] for item in data])

    def test_funnel_shows_items_added_to_an_empty_list(self):
        items = []
        chart = Funnel().add("a", items)
        items.append(opts.FunnelItem("A", 1))
        data = json.loads(chart.dump_options())["series"][0]["data"]
        self.assertEqual(["A"], [item["name"] for item in data])

    def test_funnel_does_not_change_the_given_pairs(self):
        pairs = [("A", 1), opts.FunnelItem("B", 2)]
        before = list(pairs)
        Funnel().add("a", pairs)
        self.assertEqual(before, pairs)

    def test_funnel_dict_items(self):
        item = {"name": "A", "value": 1, "itemStyle": {"color": "red"}}
        chart = Funnel().add("a", [item, ("B", 2), opts.FunnelItem("C", 3)])
        data = json.loads(chart.dump_options())["series"][0]["data"]
        self.assertEqual([item, {"name": "B", "value": 2}], data[:2])
        self.assertEqual(["A", "B", "C"], chart.options["legend"][0]["data"])
        self.assertEqual("C", data[2]["name"])

    def test_custom_legend_entries(self):
        first = {"name": "A", "icon": "circle"}
        entries = [first, "B", "A", {"name": "A", "icon": "rect"}]
        chart = Funnel().set_global_opts(legend_opts={"data": entries})
        chart.add("next", [("A", 1), ("C", 2), ("C", 3)])
        self.assertEqual(chart.options["legend"][0]["data"], [first, "B", "C"])
        self.assertEqual(first["icon"], "circle")

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_funnel_base(self, fake_writer):
        c = Funnel().add("商品", [list(z) for z in zip(Faker.choose(), Faker.values())])
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_funnel_item_base(self, fake_writer):
        funnel_item = [
            opts.FunnelItem(name=d[0], value=d[1])
            for d in list(zip(Faker.choose(), Faker.values()))
        ]
        c = (
            Funnel()
            .add("商品", funnel_item)
            .set_global_opts(title_opts=opts.TitleOpts(title="Funnel-基本示例"))
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    def test_funnel_legend_keeps_data_order(self):
        names = ["Visit", "Cart", "Order", "Pay", "Ship", "Review", "Return"]
        c = (
            Funnel()
            .add("a", [(name, 1) for name in names])
            .add("b", [("Cart", 1), ("Refund", 1)])
        )
        self.assertEqual(c.options["legend"][0]["data"], names + ["Refund"])

        c = Funnel().add("a", [(3, 30), (1, 20), (2, 10)])
        self.assertEqual(c.options["legend"][0]["data"], [3, 1, 2])
