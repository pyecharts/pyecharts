import json
import re
import unittest
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import (
    Bar,
    Calendar,
    Geo,
    Grid,
    Line,
    Map,
    Parallel,
    Pie,
    Polar,
    Radar,
    Scatter,
    ThemeRiver,
)
from pyecharts.globals import ThemeType, ChartType
from pyecharts.faker import Faker


class TestGridComponent(unittest.TestCase):
    def _verify_instance_for_datazoom_and_visualmap(self, chart, key):
        return isinstance(
            chart.options.get(key), list
        ) and all(
            isinstance(
                item,
                (opts.DataZoomOpts if key == "dataZoom" else opts.VisualMapOpts, dict)
            ) for item in chart.options.get(key)
        )

    def _chart_for_grid(self) -> Bar:
        x_data = ["{}月".format(i) for i in range(1, 13)]
        bar = (
            Bar()
            .add_xaxis(x_data)
            .add_yaxis(
                "蒸发量",
                [2.0, 4.9, 7.0, 23.2, 25.6, 76.7, 135.6, 162.2, 32.6, 20.0, 6.4, 3.3],
                yaxis_index=0,
            )
            .add_yaxis(
                "降水量",
                [2.6, 5.9, 9.0, 26.4, 28.7, 70.7, 175.6, 182.2, 48.7, 18.8, 6.0, 2.3],
                yaxis_index=1,
            )
            .extend_axis(
                yaxis=opts.AxisOpts(name="蒸发量", type_="value", position="right")
            )
            .extend_axis(
                yaxis=opts.AxisOpts(type_="value", name="温度", position="left")
            )
            .set_global_opts(
                yaxis_opts=opts.AxisOpts(name="降水量", position="right", offset=80)
            )
        )

        line = (
            Line()
            .add_xaxis(x_data)
            .add_yaxis(
                "平均温度",
                [2.0, 2.2, 3.3, 4.5, 6.3, 10.2, 20.3, 23.4, 23.0, 16.5, 12.0, 6.2],
                yaxis_index=2,
                color="#675bba",
                label_opts=opts.LabelOpts(is_show=False),
            )
        )

        bar.overlap(line)
        return bar

    def _chart_for_set_grid_index(self, gird_index=None) -> Bar:
        bar = (
            Bar()
            .add_xaxis(Faker.choose())
            .add_yaxis("商家A", Faker.values())
            .set_global_opts(
                xaxis_opts=opts.AxisOpts(grid_index=gird_index),
                yaxis_opts=opts.AxisOpts(grid_index=gird_index)
            )
        )
        return bar

    def _chart_for_grid_with_datazoom_and_visualmap(self) -> Bar:
        bar_1 = (
            Bar()
            .add_xaxis(Faker.days_attrs)
            .add_yaxis("商家", Faker.days_values)
            .set_global_opts(
                title_opts=opts.TitleOpts(title="Bar-DataZoom"),
                datazoom_opts=opts.DataZoomOpts(),
                visualmap_opts=opts.VisualMapOpts(),
                toolbox_opts=opts.ToolboxOpts(
                    feature=opts.ToolBoxFeatureOpts(
                        save_as_image=opts.ToolBoxFeatureSaveAsImageOpts(
                            exclude_components=["dataZoom", "toolbox"],
                        )
                    ),
                ),
                legend_opts=opts.LegendOpts(),
            )
        )
        return bar_1

    def _chart_for_grid_with_multiple_datazoom_and_visualmap(self) -> Bar:
        bar_1 = (
            Bar()
            .add_xaxis(Faker.days_attrs)
            .add_yaxis("商家", Faker.days_values)
            .set_global_opts(
                title_opts=opts.TitleOpts(title="Bar-DataZoom"),
                datazoom_opts=[opts.DataZoomOpts(), opts.DataZoomOpts()],
                visualmap_opts=[opts.VisualMapOpts(), opts.VisualMapOpts()],
                toolbox_opts=opts.ToolboxOpts(
                    feature=opts.ToolBoxFeatureOpts(
                        save_as_image=opts.ToolBoxFeatureSaveAsImageOpts(
                            exclude_components=["dataZoom", "toolbox"],
                        )
                    ),
                ),
                legend_opts=opts.LegendOpts(),
            )
        )
        return bar_1

    def test_grid_keeps_indices_local_when_reusing_a_chart(self):
        bar = self._chart_for_set_grid_index()
        first = (
            Grid()
            .add(self._chart_for_set_grid_index(), opts.GridOpts())
            .add(bar, opts.GridOpts())
        )
        second = Grid().add(bar, opts.GridOpts())

        for name in ("xAxis", "yAxis"):
            self.assertEqual(first.options["series"][1][name + "Index"], 1)
            self.assertEqual(second.options[name][0]["gridIndex"], 0)
            self.assertIsNone(bar.options[name][0]["gridIndex"])
            self.assertIsNone(bar.options["series"][0][name + "Index"])

    def test_grid_repeated_chart_keeps_each_placement(self):
        bar = self._chart_for_set_grid_index()
        grid = Grid()
        for _ in range(3):
            grid.add(bar, opts.GridOpts())

        for name in ("xAxis", "yAxis"):
            self.assertEqual(
                [axis["gridIndex"] for axis in grid.options[name]], [0, 1, 2]
            )
            self.assertEqual(
                [item[name + "Index"] for item in grid.options["series"]], [0, 1, 2]
            )

    def test_grid_keeps_own_datazoom_and_visualmap_lists(self):
        bar = self._chart_for_grid_with_multiple_datazoom_and_visualmap()
        grid = Grid()
        for _ in range(3):
            grid.add(bar, opts.GridOpts())

        for name in ("dataZoom", "visualMap"):
            self.assertEqual(len(grid.options[name]), 6)
            self.assertEqual(len(bar.options[name]), 2)

    def test_grid_set_grid_index(self):
        bar_1 = self._chart_for_set_grid_index()
        bar_2 = self._chart_for_set_grid_index()
        bar_3 = self._chart_for_set_grid_index()
        gc = (
            Grid()
            .add(chart=bar_1, grid_index=1, grid_opts=opts.GridOpts())
            .add(chart=bar_2, grid_index=0, grid_opts=opts.GridOpts())
            .add(chart=bar_3, grid_index=2, grid_opts=opts.GridOpts())
        )
        expected_idx = (1, 0, 2)
        for idx, series in enumerate(gc.options.get("xAxis")):
            self.assertEqual(series.get("gridIndex"), expected_idx[idx])

        bar_1 = self._chart_for_set_grid_index()
        bar_2 = self._chart_for_set_grid_index()
        bar_3 = self._chart_for_set_grid_index()
        gc = (
            Grid()
            .add(chart=bar_1, grid_index=0, grid_opts=opts.GridOpts())
            .add(chart=bar_2, grid_index=2, grid_opts=opts.GridOpts())
            .add(chart=bar_3, grid_index=1, grid_opts=opts.GridOpts())
        )
        expected_idx = (0, 2, 1)
        for idx, series in enumerate(gc.options.get("xAxis")):
            self.assertEqual(series.get("gridIndex"), expected_idx[idx])

    def test_grid_set_grid_index_priority(self):
        bar_1 = self._chart_for_set_grid_index(gird_index=2)
        bar_2 = self._chart_for_set_grid_index(gird_index=0)
        bar_3 = self._chart_for_set_grid_index(gird_index=1)
        gc = (
            Grid()
            .add(chart=bar_1, grid_index=1, grid_opts=opts.GridOpts())
            .add(chart=bar_2, grid_index=2, grid_opts=opts.GridOpts())
            .add(chart=bar_3, grid_index=0, grid_opts=opts.GridOpts())
        )
        expected_idx = (2, 0, 1)
        for idx, series in enumerate(gc.options.get("xAxis")):
            self.assertEqual(series.get("gridIndex"), expected_idx[idx])

        bar_1 = self._chart_for_set_grid_index(gird_index=0)
        bar_2 = self._chart_for_set_grid_index(gird_index=2)
        bar_3 = self._chart_for_set_grid_index(gird_index=1)
        gc = (
            Grid()
            .add(chart=bar_1, grid_index=2, grid_opts=opts.GridOpts())
            .add(chart=bar_2, grid_index=1, grid_opts=opts.GridOpts())
            .add(chart=bar_3, grid_index=0, grid_opts=opts.GridOpts())
        )
        expected_idx = (0, 2, 1)
        for idx, series in enumerate(gc.options.get("xAxis")):
            self.assertEqual(series.get("gridIndex"), expected_idx[idx])

    def test_grid_set_grid_out_of_order(self):
        bar_1 = self._chart_for_set_grid_index(gird_index=2)
        bar_2 = self._chart_for_set_grid_index(gird_index=0)
        bar_3 = self._chart_for_set_grid_index(gird_index=1)
        gc = (
            Grid()
            .add(chart=bar_2, grid_index=1, grid_opts=opts.GridOpts())
            .add(chart=bar_3, grid_index=2, grid_opts=opts.GridOpts())
            .add(chart=bar_1, grid_index=0, grid_opts=opts.GridOpts())
        )
        expected_idx = (0, 1, 2)
        for idx, series in enumerate(gc.options.get("xAxis")):
            self.assertEqual(series.get("gridIndex"), expected_idx[idx])

    def test_grid_control_axis_index(self):
        bar = self._chart_for_grid()
        gc = Grid().add(
            bar,
            opts.GridOpts(pos_left="5%", pos_right="20%"),
            is_control_axis_index=True,
        )
        expected_idx = (0, 1, 2)
        for idx, series in enumerate(gc.options.get("series")):
            self.assertEqual(series.get("yAxisIndex"), expected_idx[idx])

    def test_grid_do_not_control_axis_index(self):
        bar = self._chart_for_grid()
        gc = Grid().add(bar, opts.GridOpts(pos_left="5%", pos_right="20%"))
        expected_idx = (0, 0, 0)
        for idx, series in enumerate(gc.options.get("series")):
            self.assertEqual(series.get("yAxisIndex"), expected_idx[idx])

    def test_grid_with_more_datazoom_and_visualmap_opts(self):
        bar_1 = self._chart_for_grid_with_datazoom_and_visualmap()
        bar_2 = self._chart_for_grid_with_datazoom_and_visualmap()
        grid_1 = (
            Grid()
            .add(chart=bar_1, grid_opts=opts.GridOpts())
            .add(chart=bar_2, grid_opts=opts.GridOpts())
        )
        expected_opts_len = 2
        self.assertEqual(
            len(grid_1.options.get("dataZoom")), expected_opts_len
        )
        self.assertEqual(
            len(grid_1.options.get("visualMap")), expected_opts_len
        )
        self.assertEqual(
            self._verify_instance_for_datazoom_and_visualmap(grid_1, "dataZoom"), True
        )
        self.assertEqual(
            self._verify_instance_for_datazoom_and_visualmap(grid_1, "visualMap"), True
        )

        bar_3 = self._chart_for_grid()
        bar_4 = self._chart_for_grid_with_datazoom_and_visualmap()
        grid_2 = (
            Grid()
            .add(chart=bar_3, grid_opts=opts.GridOpts())
            .add(chart=bar_4, grid_opts=opts.GridOpts())
        )
        expected_opts_len = 1
        self.assertEqual(
            len(grid_2.options.get("dataZoom")), expected_opts_len
        )
        self.assertEqual(
            len(grid_2.options.get("visualMap")), expected_opts_len
        )
        self.assertEqual(
            self._verify_instance_for_datazoom_and_visualmap(grid_2, "dataZoom"), True
        )
        self.assertEqual(
            self._verify_instance_for_datazoom_and_visualmap(grid_2, "visualMap"), True
        )

        bar_5 = self._chart_for_grid_with_multiple_datazoom_and_visualmap()
        bar_6 = self._chart_for_grid_with_datazoom_and_visualmap()
        bar_7 = self._chart_for_grid()
        grid_3 = (
            Grid()
            .add(chart=bar_5, grid_opts=opts.GridOpts())
            .add(chart=bar_6, grid_opts=opts.GridOpts())
            .add(chart=bar_7, grid_opts=opts.GridOpts())
        )
        expected_opts_len = 3
        self.assertEqual(
            len(grid_3.options.get("dataZoom")), expected_opts_len
        )
        self.assertEqual(
            len(grid_3.options.get("visualMap")), expected_opts_len
        )
        self.assertEqual(
            self._verify_instance_for_datazoom_and_visualmap(grid_3, "dataZoom"), True
        )
        self.assertEqual(
            self._verify_instance_for_datazoom_and_visualmap(grid_3, "visualMap"), True
        )

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_grid_options(self, fake_writer):
        bar = self._chart_for_grid()
        gc = Grid(init_opts=opts.InitOpts(theme=ThemeType.ESSOS)).add(
            bar, opts.GridOpts(pos_left="5%", pos_right="20%", is_contain_label=True)
        )
        gc.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("containLabel", content)
        self.assertIn("color", content)

    def _chart_for_grid_v2(self):
        x_data = ["{}月".format(i) for i in range(1, 13)]
        bar = (
            Bar()
            .add_xaxis(x_data)
            .add_yaxis(
                "蒸发量",
                [2.0, 4.9, 7.0, 23.2, 25.6, 76.7, 135.6, 162.2, 32.6, 20.0, 6.4, 3.3],
                yaxis_index=0,
                color="red",
            )
            .add_yaxis(
                "降水量",
                [2.6, 5.9, 9.0, 26.4, 28.7, 70.7, 175.6, 182.2, 48.7, 18.8, 6.0, 2.3],
                yaxis_index=1,
                color="green",
            )
            .extend_axis(
                yaxis=opts.AxisOpts(name="蒸发量", type_="value", position="right")
            )
            .extend_axis(
                yaxis=opts.AxisOpts(type_="value", name="温度", position="left")
            )
            .set_global_opts(
                yaxis_opts=opts.AxisOpts(name="降水量", position="right", offset=80)
            )
        )

        line = (
            Line()
            .add_xaxis(x_data)
            .add_yaxis(
                "平均温度",
                [2.0, 2.2, 3.3, 4.5, 6.3, 10.2, 20.3, 23.4, 23.0, 16.5, 12.0, 6.2],
                yaxis_index=2,
                color="blue",
                label_opts=opts.LabelOpts(is_show=False),
            )
            .set_global_opts(visualmap_opts=opts.VisualMapOpts())
        )

        bar.overlap(line)
        self.assertEqual(bar.options.get("color")[:3],
                         ["red", "green", "blue"])
        return bar

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_grid_example_1(self, fake_writer):
        bar = self._chart_for_grid_v2()
        gc = Grid().add(
            bar,
            opts.GridOpts(pos_left="5%", pos_right="20%"),
            is_control_axis_index=True,
        )
        expected_idx = (0, 1, 2)
        for idx, series in enumerate(gc.options.get("series")):
            self.assertEqual(series.get("yAxisIndex"), expected_idx[idx])
        gc.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("yAxisIndex", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_grid_geo_bar(self, fake_writer):
        bar = (
            Bar()
            .add_xaxis(Faker.choose())
            .add_yaxis("商家A", Faker.values())
            .add_yaxis("商家B", Faker.values())
            .set_global_opts(
                title_opts=dict(title="Bar 图"),
                legend_opts=opts.LegendOpts(pos_left="20%"),
            )
        )
        geo = (
            Geo()
            .add_schema(maptype="china")
            .add("geo", [list(z) for z in zip(Faker.provinces, Faker.values())])
            .set_series_opts(label_opts=opts.LabelOpts(is_show=False))
            .set_global_opts(
                visualmap_opts=opts.VisualMapOpts(),
                title_opts=dict(title="Geo 图"),
            )
        )

        grid = (
            Grid()
            .add(bar, grid_opts=opts.GridOpts(pos_top="50%", pos_right="75%"))
            .add(geo, grid_opts=opts.GridOpts(pos_left="60%"))
        )
        grid.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("geo", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_grid_two_radar(self, fake_writer):
        schema = [
            opts.RadarIndicatorItem(name="销售", max_=6500),
            opts.RadarIndicatorItem(name="管理", max_=16000),
            opts.RadarIndicatorItem(name="信息技术", max_=30000),
            opts.RadarIndicatorItem(name="客服", max_=38000),
            opts.RadarIndicatorItem(name="研发", max_=52000),
            opts.RadarIndicatorItem(name="市场", max_=25000),
        ]
        c = (
            Radar()
            .add_schema(schema=schema, center=["25%", "50%"])
            .add(
                series_name="预算分配",
                data=[[4300, 10000, 28000, 35000, 50000, 19000]],
                radar_index=0,
            )
            .set_global_opts(legend_opts=opts.LegendOpts(pos_left="20%"))
        )
        c2 = (
            Radar()
            .add_schema(schema=schema, center=["75%", "50%"])
            .add(
                series_name="实际开销",
                data=[[5000, 14000, 28000, 31000, 42000, 21000]],
                radar_index=1,
            )
            .set_global_opts(legend_opts=opts.LegendOpts(pos_right="20%"))
        )

        grid = (
            Grid().add(c, grid_opts=opts.GridOpts()).add(c2, grid_opts=opts.GridOpts())
        )
        grid.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("radar", content)

    def _component_charts(self, key):
        if key == "radar":
            return [
                Radar()
                .add_schema([opts.RadarIndicatorItem(name=name)])
                .add(name, [[1]])
                for name in ("a", "b")
            ]
        if key == "polar":
            return [
                Polar()
                .add_schema(angleaxis_opts=opts.AngleAxisOpts(data=[name]))
                .add(name, [1], type_="bar", center=center)
                for name, center in (("a", ["25%", "50%"]), ("b", ["75%", "50%"]))
            ]
        if key == "calendar":
            return [
                Calendar().add(
                    year,
                    [[f"{year}-01-01", 1]],
                    calendar_opts=opts.CalendarOpts(range_=year),
                )
                for year in ("2025", "2026")
            ]
        if key == "singleAxis":
            return [
                ThemeRiver().add(
                    ["a"],
                    [["2026/01/01", 1, "a"]],
                    singleaxis_opts=opts.SingleAxisOpts(type_="time", pos_left=left),
                )
                for left in ("5%", "55%")
            ]
        return [
            Parallel()
            .add_schema(
                [opts.ParallelAxisOpts(dim=0, name=name)],
                parallel_opts=opts.ParallelOpts(pos_left=left),
            )
            .add(name, [[1]])
            for name, left in (("a", "5%"), ("b", "55%"))
        ]

    def test_grid_keeps_components_of_later_charts(self):
        axes = {
            "polar": ["radiusAxis", "angleAxis"],
            "parallel": ["parallelAxis"],
        }
        for key in ("radar", "polar", "calendar", "singleAxis", "parallel"):
            for others in ([], [Bar()], [Pie()]):
                with self.subTest(key=key, others=len(others)):
                    charts = self._component_charts(key)
                    before = [chart.dump_options() for chart in charts]
                    grid = Grid()
                    for chart in others + charts:
                        grid.add(chart, grid_opts=opts.GridOpts())
                    options = json.loads(grid.dump_options())

                    self.assertEqual(2, len(options[key]))
                    self.assertNotEqual(options[key][0], options[key][1])
                    for item_key in ["series"] + axes.get(key, []):
                        self.assertEqual(
                            [0, 1],
                            [i.get(f"{key}Index", 0) for i in options[item_key]],
                        )
                    # The charts can still be used on their own
                    self.assertEqual(before, [c.dump_options() for c in charts])

    def test_grid_keeps_global_component_index(self):
        for key in ("radar", "polar", "calendar", "singleAxis", "parallel"):
            for index in (0, 1):
                for control in (False, True):
                    with self.subTest(key=key, index=index, control=control):
                        charts = self._component_charts(key)
                        charts[1].options["series"][0][f"{key}Index"] = index
                        grid = Grid()
                        for chart in charts:
                            grid.add(
                                chart, opts.GridOpts(), is_control_axis_index=control
                            )
                        self.assertEqual(
                            index, grid.options["series"][1][f"{key}Index"]
                        )
                        self.assertEqual(2, len(grid.options[key]))

    def test_grid_axes_stay_with_their_chart_when_series_share_a_component(self):
        for key, axis in (("polar", "angleAxis"), ("parallel", "parallelAxis")):
            with self.subTest(key=key):
                charts = self._component_charts(key)
                charts[1].options["series"][0][f"{key}Index"] = 0
                grid = Grid()
                for chart in charts:
                    grid.add(chart, opts.GridOpts())
                options = json.loads(grid.dump_options())
                self.assertEqual(
                    [0, 1], [item.get(f"{key}Index", 0) for item in options[axis]]
                )
                self.assertEqual(0, options["series"][1][f"{key}Index"])

    def test_grid_without_charts(self):
        self.assertEqual("null", Grid().dump_options())

    def test_grid_series_of_one_chart_with_and_without_index(self):
        first, second = self._component_charts("radar")
        second.add("own", [[1]]).add("shared", [[1]], radar_index=0)
        grid = Grid().add(first, opts.GridOpts()).add(second, opts.GridOpts())
        self.assertEqual(
            [None, 1, 1, 0], [item["radarIndex"] for item in grid.options["series"]]
        )

    def test_grid_keeps_component_id(self):
        first = Parallel().add_schema([opts.ParallelAxisOpts(dim=0)])
        second = (
            Parallel()
            .add_schema([opts.ParallelAxisOpts(dim=0)])
            .add("a", [[1]], parallel_id="second")
        )
        grid = Grid()
        for chart in (first, second):
            grid.add(chart, grid_opts=opts.GridOpts())
        self.assertIsNone(grid.options["series"][0]["parallelIndex"])
        self.assertEqual("second", grid.options["series"][0]["parallelId"])

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_grid_mutil_yaxis(self, fake_writer):
        bar = (
            Bar()
            .add_xaxis(["{}月".format(i) for i in range(1, 13)])
            .add_yaxis(
                "蒸发量",
                [2.0, 4.9, 7.0, 23.2, 25.6, 76.7, 135.6, 162.2, 32.6, 20.0, 6.4, 3.3],
                yaxis_index=0,
                color="#d14a61",
            )
            .add_yaxis(
                "降水量",
                [2.6, 5.9, 9.0, 26.4, 28.7, 70.7, 175.6, 182.2, 48.7, 18.8, 6.0, 2.3],
                yaxis_index=1,
                color="#5793f3",
            )
            .extend_axis(
                yaxis=opts.AxisOpts(
                    name="蒸发量",
                    type_="value",
                    min_=0,
                    max_=250,
                    position="right",
                    axisline_opts=opts.AxisLineOpts(
                        linestyle_opts=opts.LineStyleOpts(color="#d14a61")
                    ),
                    axislabel_opts=opts.LabelOpts(formatter="{value} ml"),
                )
            )
            .extend_axis(
                yaxis=opts.AxisOpts(
                    type_="value",
                    name="温度",
                    min_=0,
                    max_=25,
                    position="left",
                    axisline_opts=opts.AxisLineOpts(
                        linestyle_opts=opts.LineStyleOpts(color="#675bba")
                    ),
                    axislabel_opts=opts.LabelOpts(formatter="{value} °C"),
                    splitline_opts=opts.SplitLineOpts(
                        is_show=True, linestyle_opts=opts.LineStyleOpts(opacity=1)
                    ),
                )
            )
            .set_global_opts(
                yaxis_opts=opts.AxisOpts(
                    name="降水量",
                    min_=0,
                    max_=250,
                    position="right",
                    offset=80,
                    axisline_opts=opts.AxisLineOpts(
                        linestyle_opts=opts.LineStyleOpts(color="#5793f3")
                    ),
                    axislabel_opts=opts.LabelOpts(formatter="{value} ml"),
                ),
                title_opts=opts.TitleOpts(title="Grid-Overlap-多 X/Y 轴示例"),
                tooltip_opts=opts.TooltipOpts(
                    trigger="axis", axis_pointer_type="cross"
                ),
                legend_opts=opts.LegendOpts(pos_left="25%"),
            )
        )

        line = (
            Line()
            .add_xaxis(["{}月".format(i) for i in range(1, 13)])
            .add_yaxis(
                "平均温度",
                [2.0, 2.2, 3.3, 4.5, 6.3, 10.2, 20.3, 23.4, 23.0, 16.5, 12.0, 6.2],
                yaxis_index=2,
                color="#675bba",
                label_opts=opts.LabelOpts(is_show=False),
            )
        )

        bar1 = (
            Bar()
            .add_xaxis(["{}月".format(i) for i in range(1, 13)])
            .add_yaxis(
                "蒸发量 1",
                [2.0, 4.9, 7.0, 23.2, 25.6, 76.7, 135.6, 162.2, 32.6, 20.0, 6.4, 3.3],
                color="#d14a61",
                xaxis_index=1,
                yaxis_index=3,
            )
            .add_yaxis(
                "降水量 2",
                [2.6, 5.9, 9.0, 26.4, 28.7, 70.7, 175.6, 182.2, 48.7, 18.8, 6.0, 2.3],
                color="#5793f3",
                xaxis_index=1,
                yaxis_index=3,
            )
            .extend_axis(
                yaxis=opts.AxisOpts(
                    name="蒸发量",
                    type_="value",
                    min_=0,
                    max_=250,
                    position="right",
                    axisline_opts=opts.AxisLineOpts(
                        linestyle_opts=opts.LineStyleOpts(color="#d14a61")
                    ),
                    axislabel_opts=opts.LabelOpts(formatter="{value} ml"),
                )
            )
            .extend_axis(
                yaxis=opts.AxisOpts(
                    type_="value",
                    name="温度",
                    min_=0,
                    max_=25,
                    position="left",
                    axisline_opts=opts.AxisLineOpts(
                        linestyle_opts=opts.LineStyleOpts(color="#675bba")
                    ),
                    axislabel_opts=opts.LabelOpts(formatter="{value} °C"),
                    splitline_opts=opts.SplitLineOpts(
                        is_show=True, linestyle_opts=opts.LineStyleOpts(opacity=1)
                    ),
                )
            )
            .set_global_opts(
                xaxis_opts=opts.AxisOpts(grid_index=1),
                yaxis_opts=opts.AxisOpts(
                    name="降水量",
                    min_=0,
                    max_=250,
                    position="right",
                    offset=80,
                    grid_index=1,
                    axisline_opts=opts.AxisLineOpts(
                        linestyle_opts=opts.LineStyleOpts(color="#5793f3")
                    ),
                    axislabel_opts=opts.LabelOpts(formatter="{value} ml"),
                ),
                tooltip_opts=opts.TooltipOpts(
                    trigger="axis", axis_pointer_type="cross"
                ),
                legend_opts=opts.LegendOpts(pos_left="65%"),
            )
        )

        line1 = (
            Line()
            .add_xaxis(["{}月".format(i) for i in range(1, 13)])
            .add_yaxis(
                "平均温度 1",
                [2.0, 2.2, 3.3, 4.5, 6.3, 10.2, 20.3, 23.4, 23.0, 16.5, 12.0, 6.2],
                color="#675bba",
                label_opts=opts.LabelOpts(is_show=False),
                xaxis_index=1,
                yaxis_index=5,
            )
        )

        overlap_1 = bar.overlap(line)
        overlap_2 = bar1.overlap(line1)

        grid = (
            Grid(init_opts=opts.InitOpts(width="1200px", height="800px"))
            .add(
                overlap_1,
                grid_opts=opts.GridOpts(pos_right="58%"),
                is_control_axis_index=True,
            )
            .add(
                overlap_2,
                grid_opts=opts.GridOpts(pos_left="58%"),
                is_control_axis_index=True,
            )
        )
        grid.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("xAxis", content)
        self.assertIn("yAxis", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_grid_geo_map(self, fake_writer):
        data_pair = [list(z) for z in zip(Faker.provinces, Faker.values())]
        geo_chart = (
            Geo()
            .add_schema(maptype="china")
            .add(
                "geo",
                data_pair=data_pair,
                type_=ChartType.SCATTER,
            )
            .set_global_opts(
                visualmap_opts=opts.VisualMapOpts(),
            )
        )
        map_chart = (
            Map()
            .add("LCOH", data_pair=data_pair, maptype="china")
            .set_global_opts(
                visualmap_opts=opts.VisualMapOpts(),
            )
        )
        grid_chart = (
            Grid(init_opts=opts.InitOpts())
            .add(map_chart, grid_opts=opts.GridOpts())
            .add(geo_chart, grid_opts=opts.GridOpts())
        )
        grid_chart.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("geo", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_grid_multi_geo(self, fake_writer):
        data_pair = [list(z) for z in zip(Faker.provinces, Faker.values())]

        grid_chart = Grid(init_opts=opts.InitOpts())
        geo_charts_len = 2
        for i in range(geo_charts_len):
            geo_chart = (
                Geo()
                .add_schema(maptype="china")
                .add(
                    f"geo_{i}",
                    data_pair=data_pair,
                    type_=ChartType.SCATTER,
                )
                .set_global_opts(
                    visualmap_opts=opts.VisualMapOpts(),
                )
            )
            grid_chart.add(
                chart=geo_chart,
                grid_opts=opts.GridOpts(),
            )

        grid_chart.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("geo", content)
        self.assertEqual(len(grid_chart.options.get("geo")), geo_charts_len)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_grid_dark_theme_preserves_series_visibility(self, fake_writer):
        """
        Issue #2466: Grid 使用非 white 主题时，color 不应被重置为空列表，
        否则 ECharts 会用空 color 覆盖主题色，导致 series 元素不可见。
        """
        line = (
            Line()
            .add_xaxis([0, 1, 2, 3, 4, 5])
            .add_yaxis("value", [0, 1, 2, 3, 4, 5])
        )
        grid_chart = Grid(
            init_opts=opts.InitOpts(theme=ThemeType.DARK)
        ).add(line, grid_opts=opts.GridOpts(pos_left="10%", pos_right="8%"))

        grid_chart.render()
        _, content = fake_writer.call_args[0]

        # color 不应为空列表——空列表会覆盖主题色导致 series 不可见
        grid_color = grid_chart.options.get("color")
        self.assertNotEqual(
            grid_color,
            [],
            "Grid 使用 DARK 主题时，options['color'] 不应被重置为空列表",
        )
        self.assertEqual(grid_chart.theme, ThemeType.DARK)
        self.assertIn("value", content)

    def test_grid_init_opts_as_dict(self):
        grid = Grid(init_opts={"width": "600px", "bg_color": "#eee"}).add(
            Bar().add_xaxis(["a", "b"]).add_yaxis("bars", [1, 2]),
            grid_opts=opts.GridOpts(),
        )
        self.assertEqual(grid.width, "600px")
        self.assertEqual(grid.height, "500px")
        self.assertEqual(grid.get_options()["backgroundColor"], "#eee")

    @staticmethod
    def _dataset_bar(*sources, **kwargs):
        bar = Bar()
        for source in sources:
            bar.add_dataset(source=source)
        return bar.add_yaxis("s", None, **kwargs)

    @staticmethod
    def _grid(*charts):
        grid = Grid()
        for chart in charts:
            grid.add(chart, grid_opts=opts.GridOpts())
        return grid.get_options()

    @staticmethod
    def _series_sources(options):
        return [
            options["dataset"][s.get("datasetIndex") or 0].get("source")
            for s in options["series"]
        ]

    def test_grid_keeps_dataset_of_each_chart(self):
        # Issue #1775
        a, b, c = [["a", 1]], [["b", 2]], [["c", 3]]
        for charts, expected in (
            ([self._dataset_bar(a), self._dataset_bar(b)], [a, b]),
            (
                [self._dataset_bar(a), self._dataset_bar(b, c, dataset_index=1)],
                [a, c],
            ),
            (
                [self._dataset_bar(a), self._dataset_bar(b), self._dataset_bar(c)],
                [a, b, c],
            ),
            # Scatter has no dataset index of its own
            (
                [
                    Scatter().add_dataset(source=a).add_yaxis("s", []),
                    Scatter().add_dataset(source=b).add_yaxis("s", []),
                ],
                [a, b],
            ),
        ):
            with self.subTest(expected=expected):
                before = [chart.dump_options() for chart in charts]
                # The charts can be used again
                for _ in range(2):
                    self.assertEqual(
                        self._series_sources(self._grid(*charts)), expected
                    )
                self.assertEqual([chart.dump_options() for chart in charts], before)

    def test_grid_dataset_of_second_chart_only(self):
        source = [["b", 2]]
        first = Bar().add_xaxis(["a"]).add_yaxis("s", [1])
        options = self._grid(first, self._dataset_bar(source))
        self.assertEqual(options["dataset"], [{"source": source}])
        self.assertEqual(options["series"][0]["data"], [1])
        self.assertEqual(options["series"][1]["datasetIndex"], 0)

    def test_grid_charts_can_still_share_datasets(self):
        a, b = [["a", 1]], [["b", 2]]
        for name, second, expected in (
            ("no dataset", self._dataset_bar(), a),
            ("no dataset, with index", self._dataset_bar(dataset_index=1), b),
            ("empty dataset", self._dataset_bar(None), a),
            ("empty dataset, with index", self._dataset_bar(None, dataset_index=1), b),
            ("index of the first chart", self._dataset_bar(a, dataset_index=1), b),
        ):
            with self.subTest(name):
                options = self._grid(self._dataset_bar(a, b), second)
                self.assertEqual(self._series_sources(options), [a, expected])

    def test_grid_keeps_dataset_transforms(self):
        a, b = [["a", 1]], [["b", 2]]
        transform = opts.DatasetTransformOpts(config={"dimension": 1, ">": 1})
        second = (
            Bar()
            .add_dataset(source=b)
            .add_dataset(transform=[transform])
            .add_dataset(from_dataset_index=1, from_transform_result=1)
            .add_dataset(from_dataset_id="other", transform=[transform])
            .add_yaxis("s", None, dataset_index=2)
        )
        options = self._grid(self._dataset_bar(a), second)
        self.assertEqual(
            [d.get("fromDatasetIndex") for d in options["dataset"]],
            [None, None, 1, 2, None],
        )
        self.assertEqual(options["series"][1]["datasetIndex"], 3)

    def test_grid_dataset_id_and_series_data(self):
        a, b = [["a", 1]], [["b", 2]]
        by_id = Line().add_dataset(source=b).add_yaxis("s", None)
        by_id.options["dataset"][0]["id"] = "b"
        by_id.options["series"][0]["datasetId"] = "b"
        with_data = Line().add_xaxis(["b"]).add_yaxis("s", [2]).add_dataset(source=b)
        options = self._grid(self._dataset_bar(a), by_id, with_data)
        self.assertEqual(len(options["dataset"]), 3)
        self.assertEqual(options["series"][1]["datasetId"], "b")
        for series in options["series"][1:]:
            self.assertNotIn("datasetIndex", series)

        # The same chart twice: ECharts doesn't allow duplicate IDs
        options = self._grid(by_id, by_id)
        self.assertEqual([d.get("id") for d in options["dataset"]], ["b", None])

    def _id_bar(self, source, dataset_id, reference="same", index=None):
        bar = self._dataset_bar(source)
        bar.options["dataset"][0]["id"] = dataset_id
        bar.options["series"][0].update(
            datasetIndex=index,
            datasetId=dataset_id if reference == "same" else reference,
        )
        return bar

    @staticmethod
    def _resolve(options, item, prefix):
        # Like ECharts: the index comes first, and IDs are compared as strings
        index = item.get(prefix + "Index")
        if index is None and item.get(prefix + "Id") is not None:
            ids = [str(d.get("id")) for d in options["dataset"]]
            return options["dataset"][ids.index(str(item[prefix + "Id"]))]
        return options["dataset"][index or 0]

    def test_grid_datasets_with_the_same_id(self):
        a, b = [["a", 1]], [["b", 2]]
        for name, first_id, second in (
            ("same ID", "x", self._id_bar(b, "x")),
            ("number and text", 7, self._id_bar(b, "7")),
            ("text and number", "7", self._id_bar(b, 7)),
            ("integral float", 7, self._id_bar(b, 7.0)),
            ("reference of another type", "7", self._id_bar(b, "7", 7)),
            ("index and ID", "x", self._id_bar(b, "x", index=0)),
            ("no reference", "x", self._id_bar(b, "x", None)),
        ):
            with self.subTest(name):
                first = self._id_bar(a, first_id)
                before = second.dump_options()
                # The charts can be used again, also more than once in a Grid
                for charts, sources in (
                    ([first, second], [a, b]),
                    ([first, second, second, first], [a, b, b, a]),
                ):
                    options = self._grid(*charts)
                    self.assertEqual(
                        [
                            self._resolve(options, s, "dataset")["source"]
                            for s in options["series"]
                        ],
                        sources,
                    )
                    ids = [d["id"] for d in options["dataset"] if d.get("id")]
                    self.assertEqual(ids, [first_id])
                self.assertEqual(second.dump_options(), before)

    def test_grid_series_can_share_dataset_by_id(self):
        a, b = [["a", 1]], [["b", 2]]
        no_dataset = self._dataset_bar()
        no_dataset.options["series"][0].update(datasetIndex=None, datasetId="x")
        for name, second in (
            ("no dataset", no_dataset),
            ("empty dataset", self._id_bar(None, "x")),
            ("other dataset", self._id_bar(b, "y", "x")),
        ):
            with self.subTest(name):
                options = self._grid(self._id_bar(a, "x"), second)
                dataset = self._resolve(options, options["series"][1], "dataset")
                self.assertEqual(dataset["source"], a)

    def test_grid_dataset_transforms_with_the_same_id(self):
        a, b = [["a", 1]], [["b", 2]]
        transform = [opts.DatasetTransformOpts(config={"dimension": 1, ">": 1})]

        def chart(source):
            bar = (
                Bar()
                .add_dataset(source=source)
                .add_dataset(from_dataset_id="x", transform=transform)
                .add_dataset(from_dataset_id="y", transform=transform)
                .add_yaxis("s", None, dataset_index=None)
            )
            for dataset, dataset_id in zip(bar.options["dataset"], "xyz"):
                dataset["id"] = dataset_id
            bar.options["series"][0]["datasetId"] = "z"
            return bar

        second = chart(b)
        for charts, sources in (
            ([chart(a), second], [a, b]),
            ([chart(a), second, second], [a, b, b]),
        ):
            options = self._grid(*charts)
            for series, source in zip(options["series"], sources):
                dataset = self._resolve(options, series, "dataset")
                for _ in range(2):
                    self.assertIsNone(dataset.get("source"))
                    dataset = self._resolve(options, dataset, "fromDataset")
                self.assertEqual(dataset["source"], source)

    def test_grid_dataset_as_dict(self):
        a, b = [["a", 1]], [["b", 2]]
        first, second = self._dataset_bar(a), self._dataset_bar(b)
        for chart in (first, second):
            chart.options["dataset"] = chart.options["dataset"][0]
        self.assertEqual(self._series_sources(self._grid(first, second)), [a, b])


def _custom_map(size: int = 1) -> dict:
    return {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {"name": "a"},
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[[0, 0], [size, 0], [size, size], [0, 0]]],
                },
            }
        ],
    }


def _registered_maps(content: str) -> list:
    """The arguments of registerMap(), which has to come before init()"""
    before_init = content.split("echarts.init(")[0]
    assert content.count("registerMap(") == before_init.count("registerMap(")
    return [
        json.loads(f"[{arguments}]")
        for arguments in re.findall(r"registerMap\((.+)\);", before_init)
    ]


class TestGridCustomMaps(unittest.TestCase):
    def test_grid_registers_custom_maps(self):
        first, second = _custom_map(1), _custom_map(2)
        geos = [
            Geo().add_geo_json(geo_json).add_schema(maptype=name)
            for name, geo_json in (("first", first), ("second", second))
        ]
        grid = Grid()
        for geo in (*geos, geos[0]):
            grid.add(geo, grid_opts=opts.GridOpts())

        self.assertEqual(
            _registered_maps(grid.render_embed()),
            [["first", first], ["second", second]],
        )

    def test_grid_registers_equal_custom_maps_once(self):
        geo_json = _custom_map()
        grid = Grid()
        for item in (
            geo_json,
            dict(reversed(list(geo_json.items()))),
            _custom_map(1.0),
        ):
            geo = Geo().add_geo_json(item).add_schema(maptype="custom")
            grid.add(geo, grid_opts=opts.GridOpts())

        self.assertEqual(_registered_maps(grid.render_embed()), [["custom", geo_json]])

    def test_grid_accepts_custom_map_with_the_name_of_a_replaced_map(self):
        replaced = Geo().add_schema(maptype="china").add_schema(maptype="world")
        custom = Geo().add_geo_json(_custom_map()).add_schema(maptype="china")
        for charts in ((replaced, custom), (custom, replaced)):
            grid = Grid()
            for chart in charts:
                grid.add(chart, grid_opts=opts.GridOpts())

            self.assertEqual(
                _registered_maps(grid.render_embed()), [["china", _custom_map()]]
            )

    def test_grid_refuses_custom_map_with_the_name_of_a_built_in_map(self):
        built_in = Geo().add_schema(maptype="china")
        custom = Geo().add_geo_json(_custom_map()).add_schema(maptype="china")
        for first, second in ((built_in, custom), (custom, built_in)):
            grid = Grid().add(first, grid_opts=opts.GridOpts())

            with self.assertRaisesRegex(ValueError, "china"):
                grid.add(second, grid_opts=opts.GridOpts())

            self.assertEqual(len(grid.options["geo"]), 1)

    def test_grid_refuses_two_custom_maps_with_the_same_name(self):
        grid = Grid()
        for size in (1, 2):
            geo = Geo().add_geo_json(_custom_map(size)).add_schema(maptype="custom")
            if size == 1:
                grid.add(geo, grid_opts=opts.GridOpts())
                continue
            with self.assertRaisesRegex(ValueError, "custom"):
                grid.add(geo, grid_opts=opts.GridOpts())

        self.assertEqual(len(grid.options["geo"]), 1)
