import random
import unittest
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import HeatMap
from pyecharts.faker import Faker


class TestHeatmapChart(unittest.TestCase):
    def test_heatmap_grid_index_uses_local_axis(self):
        chart = HeatMap().add_xaxis(["Mon"]).add_yaxis(
            "A", ["cat"], [[0, 0, 1]], yaxis_index=2
        )
        self.assertEqual(chart.options["yAxis"][0]["data"], ["cat"])
        self.assertEqual(chart.options["series"][0]["yAxisIndex"], 2)

    def test_heatmap_data_uses_selected_yaxis(self):
        chart = (
            HeatMap()
            .add_xaxis(["Mon"])
            .add_yaxis("A", ["cat"], [[0, 0, 1]])
            .extend_axis(yaxis=opts.AxisOpts(type_="category"))
            .add_yaxis("B", ["dog"], [[0, 0, 2]], yaxis_index=1)
        )
        self.assertEqual(chart.options["yAxis"][0]["data"], ["cat"])
        self.assertEqual(chart.options["yAxis"][1]["data"], ["dog"])
        self.assertEqual(chart.options["series"][1]["yAxisIndex"], 1)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_heatmap_base(self, fake_writer):
        value = [[i, j, random.randint(0, 50)] for i in range(24) for j in range(7)]
        c = (
            HeatMap()
            .add_xaxis(Faker.clock)
            .add_yaxis("series0", Faker.week, value)
            .set_global_opts(visualmap_opts=opts.VisualMapOpts())
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")
