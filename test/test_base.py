import json
import unittest
from datetime import datetime
from unittest.mock import patch

from pyecharts.charts import AMap, Bar, BMap, GMap
from pyecharts.commons.utils import JsCode
from pyecharts.datasets import EXTRA
from pyecharts.options import InitOpts, LabelOpts, RenderOpts
from pyecharts.globals import CurrentConfig, Locale, ThemeType
from pyecharts.charts.base import Base, default
from pyecharts.options.series_options import AnimationOpts


class TestBaseClass(unittest.TestCase):

    def test_base_add_functions(self):
        c = Base()
        c.add_js_funcs("console.log('hello')", "console.log('hello')")
        self.assertEqual(1, len(c.js_functions.items))
        self.assertEqual(["console.log('hello')"], c.js_functions.items)

    def test_base_add_events(self):
        c = Base()
        c.add_js_events("console.log('hello')", "console.log('hello')")
        self.assertEqual(1, len(c.js_events.items))
        self.assertEqual(["console.log('hello')"], c.js_events.items)

    def test_base_init_funcs(self):
        c0 = Base({"width": "100px", "height": "200px"})
        self.assertEqual(c0.width, "100px")
        self.assertEqual(c0.height, "200px")

        c1 = Base(dict(width="110px", height="210px"))
        self.assertEqual(c1.width, "110px")
        self.assertEqual(c1.height, "210px")
        self.assertNotIn(c1.js_host, ["", None])

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_render(self, fake_writer):
        my_render_content = "my_render_content"
        bar = Bar()
        bar.add_xaxis(["1"]).add_yaxis("", [1]).render(
            my_render_content=my_render_content
        )
        assert "test ok" == "test ok"

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_render_js_host_none(self, fake_writer):
        my_render_content = "my_render_content"
        bar = Bar()
        bar.add_xaxis(["1"]).add_yaxis("", [1])
        # Hack to test
        bar.js_host = None
        # Render
        bar.render(my_render_content=my_render_content)
        self.assertEqual(bar.js_host, CurrentConfig.ONLINE_HOST)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_render_embed_js(self, _):
        c = Base(render_opts=RenderOpts(is_embed_js=True))
        # Embedded JavaScript
        with patch(
            "pyecharts.render.display.Javascript.load_javascript_contents",
            self._fake_load_echarts_contents,
        ):
            content = c.render_embed()
        self.assertNotIn(
            CurrentConfig.ONLINE_HOST, content, "Embedding JavaScript fails"
        )
        # No embedded JavaScript
        c.render_options.update(embed_js=False)
        content = c.render_embed()
        self.assertIn(
            CurrentConfig.ONLINE_HOST, content, "Embedded JavaScript cannot be closed"
        )

    @staticmethod
    def _fake_load_echarts_contents(js):
        for lib in js.lib:
            js.javascript_contents[lib] = "var echarts = {};"
        return js

    @staticmethod
    def _fake_load_javascript_contents(js):
        for lib in js.lib:
            js.javascript_contents[lib] = "/* embedded {} */".format(lib)
        return js

    def test_render_embed_js_custom_js_host(self):
        js_host = "https://cdn.example.com/echarts/"
        c = Bar(
            init_opts=InitOpts(js_host=js_host),
            render_opts=RenderOpts(is_embed_js=True),
        )
        c.add_xaxis(["A"]).add_yaxis("series", [1])
        with patch(
            "pyecharts.render.display.Javascript.load_javascript_contents",
            self._fake_load_javascript_contents,
        ):
            content = c.render_embed()
        self.assertIn("/* embedded {}echarts.min.js */".format(js_host), content)

    def _assert_map_sdk_stays_linked(self, chart, sdk_urls):
        fetched = []

        def fake_load(js):
            fetched.extend(js.lib)
            return self._fake_load_javascript_contents(js)

        with patch(
            "pyecharts.render.display.Javascript.load_javascript_contents",
            fake_load,
        ):
            content = chart.render_embed()
        for url in sdk_urls:
            # The provider SDK is neither downloaded nor inlined, but linked.
            self.assertNotIn(url, fetched)
            self.assertNotIn("/* embedded {} */".format(url), content)
            self.assertIn(
                '<script type="text/javascript" src="{}"'.format(url), content
            )
        # echarts itself and the map extension are still embedded.
        self.assertIn(
            "/* embedded {}echarts.min.js */".format(CurrentConfig.ONLINE_HOST),
            content,
        )
        self.assertEqual(len(fetched), 2)

    def test_load_javascript_keeps_map_sdks(self):
        # chart.load_javascript() (used in notebooks) still links the SDKs.
        for chart, ak_arg, prefix in (
            (BMap(), "baidu_ak", "https://api.map.baidu.com/api?"),
            (AMap(), "amap_ak", "https://webapi.amap.com/maps?"),
            (GMap(), "gmap_ak", "https://maps.googleapis.com/maps/api/js?"),
        ):
            chart.add_schema(center=[120.13, 30.24], **{ak_arg: "FAKE_AK"})
            libs = chart.load_javascript().lib
            self.assertTrue(any(lib.startswith(prefix) for lib in libs), libs)

    def test_render_embed_js_bmap(self):
        c = BMap(render_opts=RenderOpts(is_embed_js=True))
        c.add_schema(baidu_ak="FAKE_AK", center=[120.13, 30.24])
        self._assert_map_sdk_stays_linked(
            c,
            [
                "https://api.map.baidu.com/api?v=2.0&ak=FAKE_AK",
                "https://api.map.baidu.com/getscript?v=2.0&ak=FAKE_AK",
            ],
        )

    def test_render_embed_js_amap(self):
        c = AMap(render_opts=RenderOpts(is_embed_js=True))
        c.add_schema(amap_ak="FAKE_AK", center=[120.13, 30.24])
        self._assert_map_sdk_stays_linked(
            c,
            [
                "https://webapi.amap.com/maps?v=2.0&key=FAKE_AK"
                "&plugin=AMap.Scale,AMap.ToolBar"
            ],
        )

    def test_render_embed_js_gmap(self):
        c = GMap(render_opts=RenderOpts(is_embed_js=True))
        c.add_schema(gmap_ak="FAKE_AK", center=[120.13, 30.24])
        self._assert_map_sdk_stays_linked(
            c, ["https://maps.googleapis.com/maps/api/js?key=FAKE_AK"]
        )

    def test_render_embed_js_registered_asset(self):
        asset_url = "https://maps.example.com/js/"
        EXTRA[asset_url] = {"zz_registered_region": ["zz_registered_region", "js"]}
        try:
            c = Base(render_opts=RenderOpts(is_embed_js=True))
            c.js_dependencies.add("zz_registered_region")
            with patch(
                "pyecharts.render.display.Javascript.load_javascript_contents",
                self._fake_load_javascript_contents,
            ):
                content = c.render_embed()
        finally:
            EXTRA.pop(asset_url, None)
        self.assertIn(
            "/* embedded {}zz_registered_region.js */".format(asset_url), content
        )

    def test_base_render_options(self):
        c0 = Base(render_opts=RenderOpts(is_embed_js=True))
        self.assertEqual(c0.render_options.get("embed_js"), True)

    def test_base_iso_format(self):
        mock_time_str = "2022-04-14 14:42:00"
        mock_time = datetime.strptime(mock_time_str, "%Y-%m-%d %H:%M:%S")
        assert default(mock_time) == "2022-04-14T14:42:00"

    def test_dump_options_with_js_code_is_repeatable(self):
        formatter = JsCode("function(p){return p.name + '\\n' + p.value;}")
        c = (
            Bar()
            .add_xaxis(["A"])
            .add_yaxis("series0", [1], label_opts=LabelOpts(formatter=formatter))
        )
        first = c.dump_options()
        self.assertIn("p.name + '\\n' + p.value", first)
        # Dumping again (e.g. a second render) must give the same output
        self.assertEqual(first, c.dump_options())
        # The JsCode object itself is left untouched
        self.assertEqual(
            formatter.js_code,
            "--x_x--0_0--function(p){return p.name + '\\n' + p.value;}--x_x--0_0--",
        )

    def test_dump_options_keeps_quotes_and_backslashes_of_js_code(self):
        for code in (
            'function(p){return "a" + p.name;}',
            r"function(p){return p.name.replace(/\d+\/\.\n/g, '');}",
            '"quoted"',
            r'function(p){return "say \"hi\" \\ \n";}',
        ):
            c = (
                Bar()
                .add_xaxis(['x "1" \\d'])
                .add_yaxis("s", [1], label_opts=LabelOpts(formatter=JsCode(code)))
                .add_yaxis("t", [1], label_opts=LabelOpts(formatter=JsCode(code)))
            )
            contents = c.dump_options()
            self.assertEqual(contents.count(f'"formatter": {code},'), 2)
            self.assertIn(code, c.render_embed())
            # Ordinary strings are still escaped
            self.assertIn(r'"x \"1\" \\d"', contents)
            # The code is a valid JSON string when the quotes are kept
            options = json.loads(c.dump_options_with_quotes())
            self.assertEqual(options["xAxis"][0]["data"], ['x "1" \\d'])

    def test_base_animation_option(self):
        c0 = Base(init_opts=InitOpts(animation_opts=AnimationOpts(animation=False)))
        self.assertEqual(c0.options.get("animation"), False)

        c1 = Base({"animationOpts": {"animation": False}})
        self.assertEqual(c1.options.get("animation"), False)

    def test_base_chart_id(self):
        c0 = Base(init_opts=InitOpts(chart_id="1234567"))
        self.assertEqual(c0.chart_id, "1234567")

        c1 = Base(init_opts=InitOpts(chart_id="1234567"))
        self.assertEqual(c1.get_chart_id(), "1234567")

    def test_dark_theme_loads_theme_js(self):
        c = Base(init_opts=InitOpts(theme=ThemeType.DARK))
        content = c.render_embed()
        self.assertIn("themes/dark.js", content)

    def test_white_theme_does_not_load_theme_js(self):
        c = Base(init_opts=InitOpts(theme=ThemeType.WHITE))
        content = c.render_embed()
        self.assertNotIn("themes/", content)

    def test_use_echarts_stat(self):
        c0 = Base().use_echarts_stat()
        self.assertEqual(c0.js_dependencies.items, ["echarts", "echarts-stat"])

    def test_default_locale_zh(self):
        # Default locale should be Chinese
        c0 = Base()
        self.assertEqual(c0.locale, Locale.ZH)

    def test_set_locale_en(self):
        # Set to English locale
        CurrentConfig.LOCALE = Locale.EN
        c0 = Base()
        self.assertEqual(c0.locale, Locale.EN)

    def test_set_locale_wrong(self):
        # Set to a wrong locale, should fallback to default
        CurrentConfig.LOCALE = "wrong_locale"
        c0 = Base()
        self.assertEqual(c0.locale, Locale.ZH)

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_locale_renders_in_html(self, fake_writer):
        CurrentConfig.LOCALE = Locale.ZH
        c = (
            Bar()
            .add_xaxis(["A", "B", "C"])
            .add_yaxis("series0", [1, 2, 4])
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertIn("locale: 'ZH'", content)
