import copy
import json
import unittest
from datetime import datetime
from unittest.mock import patch

from pyecharts import charts
from pyecharts import options as opts
from pyecharts.charts import Bar, Grid, Page, Tab, Timeline
from pyecharts.commons.utils import JsCode
from pyecharts.components import Image, Table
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

    def test_page_title_from_current_config(self):
        def make_bar(**kwargs):
            return Bar(**kwargs).add_xaxis(["a"]).add_yaxis("s", [1])

        makers = {
            "Bar": make_bar,
            "InitOpts": lambda: make_bar(init_opts=InitOpts(width="400px")),
            "dict": lambda: make_bar(init_opts={"width": "400px"}),
            "Grid": lambda: Grid().add(make_bar(), grid_opts=opts.GridOpts()),
            "Timeline": lambda: Timeline().add(make_bar(), "1"),
            "Page": lambda: Page().add(make_bar()),
            "Tab": lambda: Tab().add(make_bar(), "1"),
            "Table": lambda: Table().add(["a"], [[1]]),
            "Image": lambda: Image().add("a.png"),
        }
        for name, make in makers.items():
            with self.subTest(name):
                self.assertIn("<title>Awesome-pyecharts</title>", make().render_embed())
                with patch.object(CurrentConfig, "PAGE_TITLE", "My report"):
                    self.assertIn("<title>My report</title>", make().render_embed())

    def test_page_title_argument_takes_precedence(self):
        with patch.object(CurrentConfig, "PAGE_TITLE", "My report"):
            for title in ("Sales", "", "Awesome-pyecharts", None):
                for chart in (
                    Base(InitOpts(page_title=title)),
                    Base({"page_title": title}),
                    Bar({"page_title": title}),
                    Page(page_title=title),
                    Tab(page_title=title),
                    Table(page_title=title),
                    Image(page_title=title),
                ):
                    with self.subTest(title=title, chart=type(chart).__name__):
                        self.assertEqual(title, chart.page_title)

    def test_page_title_changed_between_charts(self):
        makers = {
            "Bar": Bar,
            "dict": lambda: Bar({"width": "400px"}),
            "Base": Base,
            "Base dict": lambda: Base({"width": "400px"}),
            "Grid": Grid,
            "Timeline": Timeline,
            "Page": Page,
            "Tab": Tab,
            "Table": Table,
            "Image": Image,
        }
        for name, make in makers.items():
            with self.subTest(name):
                with patch.object(CurrentConfig, "PAGE_TITLE", "First"):
                    first = make()
                    CurrentConfig.PAGE_TITLE = "Second"
                    second = make()
                self.assertEqual("First", first.page_title)
                self.assertEqual("Second", second.page_title)

    def test_page_title_of_init_opts(self):
        def dump(init_opts):
            return json.loads(json.dumps({"title": init_opts.get("page_title")}))

        self.assertEqual({"title": "Awesome-pyecharts"}, dump(InitOpts()))
        self.assertEqual({"title": ""}, dump(InitOpts(page_title="")))
        self.assertEqual({"title": None}, dump(InitOpts(page_title=None)))
        with patch.object(CurrentConfig, "PAGE_TITLE", "My report"):
            self.assertEqual({"title": "My report"}, dump(InitOpts()))

    def test_page_title_set_on_init_opts_later(self):
        init_opts = InitOpts()
        init_opts.update(page_title="Sales")
        with patch.object(CurrentConfig, "PAGE_TITLE", "My report"):
            self.assertEqual("Sales", Bar(init_opts).page_title)

    def test_page_title_saved_from_init_opts_is_kept(self):
        init_opts = InitOpts()
        saved = init_opts.opts["page_title"]
        self.assertIs(str, type(saved))
        restored = json.loads(json.dumps(saved))
        with patch.object(CurrentConfig, "PAGE_TITLE", "My report"):
            for title in (saved, restored):
                for chart in (
                    Bar(init_opts),
                    Bar(copy.deepcopy(init_opts.opts)),
                    Bar({"page_title": title}),
                    Page(page_title=title),
                    Tab(page_title=title),
                    Table(page_title=title),
                    Image(page_title=title),
                ):
                    with self.subTest(type(chart).__name__):
                        self.assertEqual("Awesome-pyecharts", chart.page_title)

    def test_page_title_of_every_chart(self):
        names = [n for n, c in vars(charts).items() if isinstance(c, type)]
        self.assertGreater(len(names), 40)
        for name in names:
            with self.subTest(name):
                with patch.object(CurrentConfig, "PAGE_TITLE", "My report"):
                    chart = getattr(charts, name)()
                self.assertEqual("My report", chart.page_title)
