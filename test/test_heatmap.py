import json
import random
import unittest
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import Bar, Grid, HeatMap
from pyecharts.faker import Faker


class TestHeatmapChart(unittest.TestCase):
    def test_heatmap_grid_after_bar_uses_global_y_axes(self):
        bar = Bar().add_xaxis(["P", "Q"]).add_yaxis("bar", [1, 2])
        for order in ("AB", "BA"):
            heat = HeatMap().add_xaxis(["Mon", "Tue"]).extend_axis(
                yaxis={"type": "category", "position": "right", "data": ["dog"]}
            )
            for name in order:
                index, label = {"A": (1, "cat"), "B": (2, "dog")}[name]
                heat.add_yaxis(
                    name, [label], [[0, 0, 1], [1, 0, 2]],
                    xaxis_index=1, yaxis_index=index,
                )
            original = heat.dump_options()
            grid = Grid().add(bar, opts.GridOpts()).add(
                heat, opts.GridOpts(), is_control_axis_index=True
            )
            options = json.loads(grid.dump_options())
            self.assertEqual(options["yAxis"][1]["data"], ["cat"])
            self.assertEqual(options["yAxis"][2]["data"], ["dog"])
            self.assertEqual(heat.dump_options(), original)

    def test_grid_preserves_edited_heatmap_labels(self):
        for replace in (False, True):
            bar = Bar().add_xaxis(["P"]).add_yaxis("bar", [1])
            heat = HeatMap().add_xaxis(["Mon"]).add_yaxis(
                "A", ["cat"], [[0, 0, 1]], xaxis_index=1, yaxis_index=1
            )
            axis = heat.options["yAxis"][0]
            if replace:
                axis["data"] = ["edited"]
            else:
                axis["data"][0] = "edited"
            grid = Grid().add(bar, opts.GridOpts()).add(
                heat, opts.GridOpts(), is_control_axis_index=True
            )
            self.assertEqual(grid.options["yAxis"][1]["data"], ["edited"])

    def test_grid_edits_stay_on_the_selected_axis(self):
        bar = Bar().add_xaxis(["P"]).add_yaxis("bar", [1])
        heat = (
            HeatMap()
            .add_xaxis(["Mon"])
            .extend_axis(yaxis={"type": "category"})
            .add_yaxis("B", ["dog"], [[0, 0, 2]], xaxis_index=1, yaxis_index=2)
            .add_yaxis("A", ["cat"], [[0, 0, 1]], xaxis_index=1, yaxis_index=1)
        )
        heat.options["yAxis"][1]["data"][0] = "edited"
        grid = Grid().add(bar, opts.GridOpts()).add(
            heat, opts.GridOpts(), is_control_axis_index=True
        )
        self.assertEqual(grid.options["yAxis"][1]["data"], ["cat"])
        self.assertEqual(grid.options["yAxis"][2]["data"], ["edited"])

    def test_grid_uses_final_heatmap_series_axes(self):
        for by_id in (False, True):
            bar = Bar().add_xaxis(["P"]).add_yaxis("bar", [1])
            heat = (
                HeatMap()
                .add_xaxis(["Mon"])
                .extend_axis(yaxis={"id": "right", "type": "category"})
                .add_yaxis("A", ["cat"], [[0, 0, 1]], yaxis_index=1)
                .add_yaxis("B", ["dog"], [[0, 0, 2]], yaxis_index=2)
            )
            first, second = heat.options["series"]
            first.update(xAxisIndex=1, yAxisIndex=2)
            second.update(xAxisIndex=1, yAxisIndex=1)
            if by_id:
                first.update(yAxisIndex=None, yAxisId="right")
            heat.options["series"].reverse()
            grid = Grid().add(bar, opts.GridOpts()).add(
                heat, opts.GridOpts(), is_control_axis_index=True
            )
            axes = grid.options["yAxis"]
            self.assertEqual(axes[1]["data"], ["dog"])
            self.assertEqual(axes[2]["data"], ["cat"])

    def test_grid_accepts_integral_float_axis_index(self):
        for index in (1.0, 1.5, True, float("inf"), float("nan")):
            with self.subTest(index=index):
                bar = Bar().add_xaxis(["P"]).add_yaxis("bar", [1])
                heat = HeatMap().add_xaxis(["Mon"]).add_yaxis(
                    "A", ["cat"], [[0, 0, 1]], xaxis_index=1, yaxis_index=index
                )
                grid = Grid().add(bar, opts.GridOpts()).add(
                    heat, opts.GridOpts(), is_control_axis_index=True
                )
                data = grid.options["yAxis"][1].get("data")
                if isinstance(index, float) and index == 1.0:
                    self.assertEqual(data, ["cat"])
                else:
                    self.assertIsNone(data)

    def test_grid_edits_do_not_affect_reused_heatmap(self):
        bar = Bar().add_xaxis(["P"]).add_yaxis("bar", [1])
        heat = (
            HeatMap()
            .add_xaxis(["Mon"])
            .extend_axis(yaxis={"type": "category", "id": "right", "data": ["dog"]})
            .add_yaxis("A", ["cat"], [[0, 0, 1]], xaxis_index=1, yaxis_index=1)
            .add_yaxis("B", ["dog"], [[0, 0, 2]], xaxis_index=1, yaxis_index=2)
        )

        def grid():
            return Grid().add(bar, opts.GridOpts()).add(
                heat, opts.GridOpts(), is_control_axis_index=True
            )

        first = grid()
        before = heat.dump_options()
        first.options["yAxis"][1]["data"][0] = "changed"
        self.assertEqual(heat.dump_options(), before)
        axes = grid().options["yAxis"]
        self.assertEqual(axes[1]["data"], ["cat"])
        self.assertEqual(axes[2]["data"], ["dog"])

    def test_grid_preserves_unselected_heatmap_axis(self):
        bar = Bar().add_xaxis(["P"]).add_yaxis("bar", [1])
        heat = (
            HeatMap()
            .add_xaxis(["Mon"])
            .extend_axis(yaxis={"type": "category", "data": ["dog"]})
            .add_yaxis("A", ["cat"], [[0, 0, 1]], xaxis_index=1, yaxis_index=1)
        )
        grid = Grid().add(bar, opts.GridOpts()).add(
            heat, opts.GridOpts(), is_control_axis_index=True
        )
        axes = json.loads(grid.dump_options())["yAxis"]
        self.assertEqual(axes[1]["data"], ["cat"])
        self.assertEqual(axes[2]["data"], ["dog"])

    def test_heatmap_selects_extended_axis_by_id(self):
        heat = (
            HeatMap()
            .add_xaxis(["Mon"])
            .extend_axis(yaxis={"type": "category", "id": "right"})
            .add_yaxis("A", ["cat"], [[0, 0, 1]])
            .add_yaxis("B", ["dog"], [[0, 0, 2]], yaxis_id="right")
        )
        axes = json.loads(heat.dump_options())["yAxis"]
        self.assertEqual(axes[0]["data"], ["cat"])
        self.assertEqual(axes[1]["data"], ["dog"])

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

    def test_heatmap_global_opts_keep_the_visual_map(self):
        def visual_map(chart):
            return json.loads(chart.dump_options_with_quotes()).get("visualMap")

        chart = HeatMap()
        default = visual_map(chart)
        self.assertEqual(default["type"], "continuous")
        chart.set_global_opts(title_opts=opts.TitleOpts(title="Title"))
        self.assertEqual(visual_map(chart), default)

        chart.set_global_opts(visualmap_opts=opts.VisualMapOpts(max_=50))
        chart.set_global_opts(legend_opts=opts.LegendOpts(is_show=False))
        self.assertEqual(visual_map(chart)["max"], 50)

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
