import json
import unittest
from unittest.mock import patch

from pyecharts.charts import Gauge
from pyecharts import options as opts


class TestGaugeChart(unittest.TestCase):
    def test_gauge_dict_items(self):
        item = {"name": "A", "value": 1, "itemStyle": {"color": "red"}}
        chart = Gauge().add("a", [item, ("B", 2)])
        data = json.loads(chart.dump_options())["series"][0]["data"]
        self.assertEqual([item, {"name": "B", "value": 2}], data[:2])

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_gauge_base(self, fake_writer):
        c = Gauge().add("", [("完成率", 66.6)])
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_gauage_label_setting(self, fake_writer):
        c = Gauge().add(
            "",
            [("完成率", 66.6)],
            detail_label_opts=opts.GaugeDetailOpts(formatter="{value}"),
            title_label_opts=opts.GaugeTitleOpts(
                font_size=40, color="blue", font_family="Microsoft YaHei"
            ),
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("title", content)
        self.assertIn("detail", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_gauage_radius_setting(self, fake_writer):
        c = Gauge().add("", [("完成率", 66.6)], radius="50%")
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("radius", content)
