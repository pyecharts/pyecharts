import json
import unittest
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import ThemeRiver


class TestThemeRiverChart(unittest.TestCase):
    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_themeriver_basefake_writer(self, fake_writer):
        data = [
            ["2015/11/08", 10, "DQ"],
            ["2015/11/20", 30, "TY"],
            ["2015/11/08", 21, "SS"],
            ["2015/11/14", 7, "QG"],
            ["2015/11/22", 4, "SY"],
            ["2015/11/20", 26, "DD"],
        ]
        c = ThemeRiver().add(
            ["DQ", "TY", "SS", "QG", "SY", "DD"],
            data,
            singleaxis_opts=opts.SingleAxisOpts(type_="time", pos_bottom="10%"),
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    def test_themeriver_items_match_raw_rows(self):
        rows = [["2026-01-01", 0, "A"], ["2026-01-01", 2.5, "B"]]
        items = [
            opts.ThemeRiverItem("2026-01-01", 0, "A"),
            opts.ThemeRiverItem("2026-01-01", 2.5, "B"),
        ]
        chart = ThemeRiver().add(["A", "B"], items)
        self.assertEqual(json.loads(chart.dump_options())["series"][0]["data"], rows)

    def test_themeriver_mixed_rows_keep_order_and_input(self):
        item = opts.ThemeRiverItem(name="B", date="2026-01-02", value=3)
        original = item.opts.copy()
        data = (("2026-01-01", 1, "A"), item, ["2026-01-03", 2, "A"])
        chart = ThemeRiver().add(["A", "B"], data)
        self.assertEqual(
            json.loads(chart.dump_options())["series"][0]["data"],
            [["2026-01-01", 1, "A"], ["2026-01-02", 3, "B"], data[2]],
        )
        self.assertIs(data[1], item)
        self.assertEqual(item.opts, original)

    def test_themeriver_keeps_raw_data_by_reference(self):
        rows = [["2026-01-01", 0, "A"], ["2026-01-02", 1, "A"]]
        chart = ThemeRiver().add(["A"], rows)
        self.assertIs(chart.options["series"][0]["data"], rows)
        mappings = [{"value": ["2026-01-01", 0, "A"]}]
        other = ThemeRiver().add(["A"], mappings)
        self.assertIs(other.options["series"][0]["data"], mappings)
