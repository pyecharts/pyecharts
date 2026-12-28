import random
import unittest
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import Bar, Bar3D
from pyecharts.datasets import FILENAMES, register_files
from pyecharts.faker import Faker
from pyecharts.globals import CurrentConfig, NotebookType


class TestBar3DChart(unittest.TestCase):

    def test_bar3d_init_opts_as_dict(self):
        chart = Bar3D(init_opts={"width": "600px", "theme": "dark"})
        self.assertEqual(chart.width, "600px")
        self.assertEqual(chart.height, "500px")
        self.assertEqual(chart.theme, "dark")
        self.assertEqual(chart.renderer, "canvas")

    def test_bar3d_always_uses_canvas_renderer(self):
        init_opts = opts.InitOpts(renderer="svg")
        chart = Bar3D(init_opts=init_opts).add("bars", [[0, 0, 1]])
        self.assertEqual(chart.renderer, "canvas")
        self.assertIn("renderer: 'canvas'", chart.render_embed())
        # The options may be shared with a 2D chart, which can use SVG.
        self.assertEqual(Bar(init_opts=init_opts).renderer, "svg")

    def test_bar3d_external_gl_script_declares_utf8(self):
        chart = Bar3D().add("bars", [[0, 0, 1]])
        with patch.object(CurrentConfig, "NOTEBOOK_TYPE", NotebookType.NTERACT):
            outputs = (chart.render_embed(), chart.render_notebook()._repr_html_())

        for html in outputs:
            self.assertRegex(
                html, r'<script [^>]*src="[^"]*/echarts-gl\.min\.js" charset="utf-8">'
            )
            self.assertRegex(html, r'<script [^>]*src="[^"]*/echarts\.min\.js">')

    def test_bar3d_renamed_gl_asset_declares_utf8(self):
        js_host = "https://example.invalid/assets/"
        chart = Bar3D(init_opts=opts.InitOpts(js_host=js_host)).add("bars", [[0, 0, 1]])
        with patch.dict(FILENAMES):
            register_files({"echarts-gl": ["mirror-gl", "js"]})
            with patch.object(CurrentConfig, "NOTEBOOK_TYPE", NotebookType.NTERACT):
                outputs = (chart.render_embed(), chart.render_notebook()._repr_html_())

        for html in outputs:
            self.assertIn(f'src="{js_host}mirror-gl.js" charset="utf-8"', html)
            self.assertIn(f'src="{js_host}echarts.min.js">', html)
        self.assertEqual(
            chart.dependencies,
            [f"{js_host}echarts.min.js", f"{js_host}mirror-gl.js"],
        )

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_bar3d_base(self, fake_writer):
        data = [(i, j, random.randint(0, 12)) for i in range(6) for j in range(24)]
        c = (
            Bar3D()
            .add(
                "",
                [[d[1], d[0], d[2]] for d in data],
                xaxis3d_opts=opts.Axis3DOpts(Faker.clock, type_="category"),
                yaxis3d_opts=opts.Axis3DOpts(Faker.week_en, type_="category"),
                zaxis3d_opts=opts.Axis3DOpts(type_="value"),
            )
            .set_global_opts(visualmap_opts=opts.VisualMapOpts(max_=20))
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_bar3d_stack(self, fake_writer):
        data1 = [(i, j, random.randint(0, 12)) for i in range(6) for j in range(24)]
        data2 = [(i, j, random.randint(13, 20)) for i in range(6) for j in range(24)]
        c = (
            Bar3D()
            .add(
                "1",
                [[d[1], d[0], d[2]] for d in data1],
                xaxis3d_opts=opts.Axis3DOpts(Faker.clock, type_="category"),
                yaxis3d_opts=opts.Axis3DOpts(Faker.week_en, type_="category"),
                zaxis3d_opts=opts.Axis3DOpts(type_="value"),
            )
            .add(
                "2",
                [[d[1], d[0], d[2]] for d in data2],
                xaxis3d_opts=opts.Axis3DOpts(Faker.clock, type_="category"),
                yaxis3d_opts=opts.Axis3DOpts(Faker.week_en, type_="category"),
                zaxis3d_opts=opts.Axis3DOpts(type_="value"),
            )
            .set_global_opts(visualmap_opts=opts.VisualMapOpts(max_=20))
            .set_series_opts(**{"stack": "stack"})
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("stack", content)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_bar3d_with_globe(self, fake_writer):
        c = (
            Bar3D(init_opts=opts.InitOpts(bg_color="#000"))
            .add(
                series_name="Population",
                coordinate_system="globe",
                data=[[120, 30, 1.11112222]],
                itemstyle_opts=opts.ItemStyleOpts(color="orange"),
                xaxis3d_opts=None,
                yaxis3d_opts=None,
                zaxis3d_opts=None,
                grid3d_opts=None,
            )
            .add_globe(
                base_texture="world.topo.bathy.200401.jpg",
                height_texture="world.topo.bathy.200401.jpg",
                shading="lambert",
                environment="starfield.jpg",
                light_opts=opts.Map3DLightOpts(main_intensity=2),
                view_control_opts={"autoRotate": False},
            )
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("globe", content)
