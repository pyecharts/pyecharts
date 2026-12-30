import unittest
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import Parallel


class TestParallelChart(unittest.TestCase):
    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_parallel_base(self, fake_writer):
        data = [
            [1, 91, 45, 125, 0.82, 34],
            [2, 65, 27, 78, 0.86, 45],
            [3, 83, 60, 84, 1.09, 73],
            [4, 109, 81, 121, 1.28, 68],
            [5, 106, 77, 114, 1.07, 55],
            [6, 109, 81, 121, 1.28, 68],
        ]
        c = (
            Parallel()
            .add_schema(
                [
                    {"dim": 0, "name": "data"},
                    {"dim": 1, "name": "AQI"},
                    {"dim": 2, "name": "PM2.5"},
                    {"dim": 3, "name": "PM10"},
                    {"dim": 4, "name": "CO"},
                    {"dim": 5, "name": "NO2"},
                ]
            )
            .add("parallel", data)
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_parallel_item_base(self, fake_writer):
        item_data = [
            opts.ParallelItem(value=[1, 91, 45, 125, 0.82, 34]),
            opts.ParallelItem(value=[2, 65, 27, 78, 0.86, 45]),
            opts.ParallelItem(value=[3, 83, 60, 84, 1.09, 73]),
            opts.ParallelItem(value=[4, 109, 81, 121, 1.28, 68]),
            opts.ParallelItem(value=[5, 106, 77, 114, 1.07, 55]),
            opts.ParallelItem(value=[6, 109, 81, 121, 1.28, 68]),
        ]

        c = (
            Parallel()
            .add_schema(
                [
                    {"dim": 0, "name": "data"},
                    {"dim": 1, "name": "AQI"},
                    {"dim": 2, "name": "PM2.5"},
                    {"dim": 3, "name": "PM10"},
                    {"dim": 4, "name": "CO"},
                    {"dim": 5, "name": "NO2"},
                ]
            )
            .add("parallel", item_data)
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_parallel_base_v1(self, fake_writer):
        data = [
            [1, 91, 45, 125, 0.82, 34, 23, "良"],
            [2, 65, 27, 78, 0.86, 45, 29, "良"],
            [3, 83, 60, 84, 1.09, 73, 27, "良"],
            [4, 109, 81, 121, 1.28, 68, 51, "轻度污染"],
            [5, 106, 77, 114, 1.07, 55, 51, "轻度污染"],
            [6, 109, 81, 121, 1.28, 68, 51, "轻度污染"],
            [7, 106, 77, 114, 1.07, 55, 51, "轻度污染"],
            [8, 89, 65, 78, 0.86, 51, 26, "良"],
            [9, 53, 33, 47, 0.64, 50, 17, "良"],
            [10, 80, 55, 80, 1.01, 75, 24, "良"],
            [11, 117, 81, 124, 1.03, 45, 24, "轻度污染"],
            [12, 99, 71, 142, 1.1, 62, 42, "良"],
            [13, 95, 69, 130, 1.28, 74, 50, "良"],
            [14, 116, 87, 131, 1.47, 84, 40, "轻度污染"],
        ]
        c = (
            Parallel()
            .add_schema(
                schema=[
                    opts.ParallelAxisOpts(dim=0, name="data"),
                    opts.ParallelAxisOpts(dim=1, name="AQI"),
                    opts.ParallelAxisOpts(dim=2, name="PM2.5"),
                    opts.ParallelAxisOpts(dim=3, name="PM10"),
                    opts.ParallelAxisOpts(dim=4, name="CO"),
                    opts.ParallelAxisOpts(dim=5, name="NO2"),
                    opts.ParallelAxisOpts(dim=6, name="CO2"),
                    opts.ParallelAxisOpts(
                        dim=7,
                        name="等级",
                        type_="category",
                        data=[
                            "优",
                            "良",
                            "轻度污染",
                            "中度污染",
                            "重度污染",
                            "严重污染",
                        ],
                    ),
                ],
                parallel_opts=opts.ParallelOpts(),
            )
            .add("parallel", data)
            .set_global_opts(title_opts=opts.TitleOpts(title="Parallel-Category"))
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    def test_parallel_axis_name_options(self):
        c = Parallel().add_schema(
            [
                opts.ParallelAxisOpts(
                    dim=0,
                    name="price",
                    name_location="start",
                    name_gap=40,
                    name_rotate=30,
                )
            ]
        )
        axis = c.get_options()["parallelAxis"][0]
        self.assertEqual(axis["nameLocation"], "start")
        self.assertEqual(axis["nameGap"], 40)
        self.assertEqual(axis["nameRotate"], 30)

    def test_parallel_axis_name_options_inherit_default(self):
        shared = {"nameLocation": "start", "nameGap": 49, "nameRotate": 45}
        c = Parallel().add_schema(
            [
                opts.ParallelAxisOpts(0, name="price"),
                opts.ParallelAxisOpts(1, name_location="end", name_gap=15),
            ],
            parallel_opts={"parallelAxisDefault": shared},
        )
        options = c.get_options()
        self.assertEqual(options["parallel"]["parallelAxisDefault"], shared)
        inherited, explicit = options["parallelAxis"]
        # Options that are left out must not override the shared ones
        for key in shared:
            self.assertNotIn(key, inherited)
        self.assertEqual(explicit["nameLocation"], "end")
        self.assertEqual(explicit["nameGap"], 15)
