import base64
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
import urllib.request
from pathlib import Path
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import Page, Tab, WordCloud
from pyecharts.exceptions import WordCloudMaskImageException
from pyecharts.globals import CurrentConfig, NotebookType
from pyecharts.options import TextStyleOpts

words = [
    ("Sam S Club", 10000),
    ("Macys", 6181),
    ("Amy Schumer", 4386),
    ("Jurassic World", 4055),
    ("Charter Communications", 2467),
    ("Chick Fil A", 2244),
    ("Planet Fitness", 1868),
    ("Pitch Perfect", 1484),
]

# 32x16 PNG: black left half, white right half
MASK_IMAGE = (
    "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACAAAAAQCAIAAAD4YuoOAAAAI0lEQVR42mNk"
    "IBH8//+fJPVMDDQGoxaMWjBqwagFoxZQAwAA8HUDHbdsBdIAAAAASUVORK5CYII="
)


# The same with a black right half
OPPOSITE_MASK_IMAGE = (
    "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACAAAAAQCAIAAAD4YuoOAAAAHUlEQVR4"
    "2mP4TyJgIBWMWjBqwagFoxaMWjAULAAAMin9H8K/oAIAAAAASUVORK5CYII="
)


def find_browser():
    names = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")
    paths = [shutil.which(name) for name in names]
    paths.append("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    for path in (
        "Google/Chrome/Application/chrome.exe",
        "Microsoft/Edge/Application/msedge.exe",
    ):
        for env in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
            paths.append(os.path.join(os.environ.get(env, ""), path))
    return next((path for path in paths if path and os.path.isfile(path)), None)


def download(url, attempts=5):
    for _ in range(attempts):
        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                return response.read()
        except OSError:
            pass
    return None


class TestWordcloudChart(unittest.TestCase):
    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_wordcloud_base(self, fake_writer):
        c = WordCloud().add("", words, word_size_range=[20, 100])
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_wordcloud_shapes(self, fake_writer):
        c = WordCloud().add("", words, word_size_range=[20, 100], shape="cardioid")
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    def test_wordcloud_word_gap(self):
        # 8 is the default of echarts-wordcloud
        c = WordCloud().add("", words)
        self.assertEqual(c.options.get("series")[0]["gridSize"], 8)
        for word_gap in (4, 20):
            c = WordCloud().add("", words, word_gap=word_gap)
            self.assertEqual(c.options.get("series")[0]["gridSize"], word_gap)

    def _series(self, **kwargs):
        c = WordCloud().add("", words, **kwargs)
        return json.loads(c.dump_options_with_quotes())["series"][0]

    def test_wordcloud_textstyle_opts(self):
        style = {"fontFamily": "Courier New", "fontWeight": "bold"}
        for textstyle_opts in (
            TextStyleOpts(font_family="Courier New", font_weight="bold"),
            style,
        ):
            series = self._series(textstyle_opts=textstyle_opts)
            # echarts-wordcloud 2 reads the style directly, not from "normal"
            self.assertNotIn("normal", series["textStyle"])
            self.assertEqual(style, {k: series["textStyle"][k] for k in style})
            self.assertIn("rgb(", series["data"][0]["textStyle"]["color"])
        self.assertNotIn("textStyle", self._series())

    def test_wordcloud_text_color(self):
        for textstyle_opts in (TextStyleOpts(color="red"), {"color": "red"}):
            series = self._series(textstyle_opts=textstyle_opts)
            self.assertEqual("red", series["textStyle"]["color"])
            # No random colors, they would take precedence
            for item in series["data"]:
                self.assertNotIn("textStyle", item)

    def test_wordcloud_emphasis_shadow(self):
        series = self._series(emphasis_shadow_blur=10, emphasis_shadow_color="#333")
        self.assertEqual(
            {"textStyle": {"textShadowBlur": 10, "textShadowColor": "#333"}},
            series["emphasis"],
        )

    def test_wordcloud_error_url(self):
        try:
            c = WordCloud().add(
                "", words, word_size_range=[20, 100], mask_image="error images_url"
            )
            c.render()
        except WordCloudMaskImageException as err:
            self.assertEqual(type(err), WordCloudMaskImageException)
            assert err.__str__() != ""

    @patch("pyecharts.render.engine.write_utf8_html_file")
    def test_wordcloud_mask_image(self, fake_writer):
        c = WordCloud().add(
            "",
            words,
            word_size_range=[20, 100],
            shape="cardioid",
            mask_image="test/fixtures/img.png",
        )
        c.render()
        _, content = fake_writer.call_args[0]
        self.assertEqual(c.theme, "white")
        self.assertEqual(c.renderer, "canvas")

    def test_wordcloud_mask_image_base64(self):
        for data_uri in (
            MASK_IMAGE,
            "data:image/svg+xml;base64,PHN2Zy8+",
            "data:image/svg+xml;charset=utf-8;base64,PHN2Zy8+",
        ):
            with self.subTest(data_uri):
                c = WordCloud().add("", words, mask_image=data_uri)
                self.assertIn(f".src = '{data_uri}';", c.render_embed())

    def test_wordcloud_mask_image_invalid_data_uri(self):
        for data_uri in (
            "data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg'></svg>",
            "data:image/png;base64,",
            "data:image/png;base64,iVBORw0KGgo",
            "data:image/png;base64,iVBORw0KGgo=\n",
            "data:image/png;base64,iVBO';alert(1);'",
            "data:image/png;base64,</script>",
            "data:image/png';alert(1);';base64,iVBORw0KGgo=",
            "data:text/html;base64,iVBORw0KGgo=",
        ):
            with self.subTest(data_uri):
                with self.assertRaises(WordCloudMaskImageException):
                    WordCloud().add("", words, mask_image=data_uri)

    @patch("pathlib.Path.is_file", side_effect=OSError("File name too long"))
    def test_wordcloud_mask_image_invalid_long_string(self, _):
        # pathlib raises for long strings, which used to skip all checks
        with self.assertRaises(WordCloudMaskImageException):
            WordCloud().add("", words, mask_image="';alert(1);'" * 100)

    def test_wordcloud_mask_image_path_with_quotes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "it's a mask.png")
            with open(path, "wb") as f:
                f.write(base64.b64decode(MASK_IMAGE.split(",")[1]))
            html = WordCloud().add("", words, mask_image=path).render_embed()
        self.assertIn(f".src = '{MASK_IMAGE}';", html)
        self.assertNotIn("it's", html)

    def test_wordcloud_mask_image_path_object(self):
        path = Path("test/fixtures/img.png")
        expected = base64.b64encode(path.read_bytes()).decode()
        html = WordCloud().add("", words, mask_image=path).render_embed()
        self.assertIn(f".src = 'data:image/png;base64,{expected}';", html)

        with self.assertRaises(WordCloudMaskImageException):
            WordCloud().add("", words, mask_image=Path("test/fixtures/missing.png"))

        # pathlib raises for long names
        with patch("pathlib.Path.is_file", side_effect=OSError("File name too long")):
            with self.assertRaises(WordCloudMaskImageException):
                WordCloud().add("", words, mask_image=path)

    def test_wordcloud_mask_image_per_series(self):
        masks = [MASK_IMAGE, OPPOSITE_MASK_IMAGE]
        c = WordCloud()
        for mask in masks:
            c.add("", words, mask_image=mask)
        html = c.render_embed()
        sources = dict(re.findall(r"(maskImage_\w+)\.src = '([^']*)'", html))
        used = re.findall(r'"maskImage": (\w+)', html)
        self.assertEqual(masks, [sources[name] for name in used])

    def test_wordcloud_mask_image_in_notebook(self):
        # The notebook gives the charts new IDs
        for notebook in (NotebookType.JUPYTER_NOTEBOOK, NotebookType.JUPYTER_LAB):
            for kind in ("chart", "page", "tab"):
                c = WordCloud().add("", words, mask_image=MASK_IMAGE)
                target = c
                if kind == "page":
                    target = Page().add(c)
                elif kind == "tab":
                    target = Tab().add(c, "tab")
                with self.subTest((notebook, kind)):
                    with patch.object(CurrentConfig, "NOTEBOOK_TYPE", notebook):
                        html = target.render_notebook().data
                    self.assertIn(f"var chart_{c.chart_id} = ", html)
                    self.assertEqual(
                        [c.chart_id], re.findall(r"chart_(\w+)\.resize\(\)", html)
                    )

    def _render_in_browser(self, folder, chart):
        """Return the words in the browser with their horizontal positions"""
        html = os.path.join(folder, "render.html")
        chart.render(html)
        dom = subprocess.run(
            [
                self.browser,
                "--headless",
                "--disable-gpu",
                "--no-sandbox",
                "--user-data-dir=" + os.path.join(folder, "profile"),
                "--virtual-time-budget=8000",
                "--dump-dom",
                "file:///" + html.replace(os.sep, "/").lstrip("/"),
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=60,
        ).stdout.decode("utf-8")
        result = []
        for tag, text in re.findall(r"(<text[^>]*>)([^<]+)</text>", dom):
            transform = re.search(r"(?:translate|matrix)\(([^)]*)\)", tag).group(1)
            x = float(transform.replace(",", " ").split()[-2])
            result.append((text, x))
        return sorted(result)

    def test_wordcloud_mask_image_first_render_in_browser(self):
        self.browser = find_browser()
        if self.browser is None:
            self.skipTest("Chrome or Edge is not installed")
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        # Local copies of the scripts, so that only this download needs the network.
        for name in ("echarts.min.js", "echarts-wordcloud.min.js"):
            script = download("https://assets.pyecharts.org/assets/v6/" + name)
            if script is None:
                self.skipTest("Cannot download " + name)
            with open(os.path.join(folder, name), "wb") as f:
                f.write(script)
        files = []
        for i, mask in enumerate((MASK_IMAGE, OPPOSITE_MASK_IMAGE)):
            files.append(os.path.join(folder, f"mask{i}.png"))
            with open(files[-1], "wb") as f:
                f.write(base64.b64decode(mask.split(",")[1]))

        names = "Python Go Rust Java Linux API Cloud HTTP TCP UDP Data JSON".split()
        left = [("L" + name, 60 - i) for i, name in enumerate(names)]
        right = [("R" + name, 60 - i) for i, name in enumerate(names)]

        def word_cloud(*series):
            init_opts = opts.InitOpts(
                width="640px", height="360px", renderer="svg", js_host="./"
            )
            c = WordCloud(init_opts=init_opts)
            for data, mask in series:
                c.add("", data, mask_image=mask, word_size_range=[8, 20])
            return c

        for kind, (left_mask, right_mask) in (
            ("base64", (MASK_IMAGE, OPPOSITE_MASK_IMAGE)),
            ("file", files),
        ):
            both = ((left, left_mask), (right, right_mask))
            for case, chart, expected in (
                ("one series", word_cloud(both[0]), left),
                ("two series", word_cloud(*both), left + right),
                (
                    "page",
                    Page(js_host="./").add(*(word_cloud(series) for series in both)),
                    left + right,
                ),
            ):
                with self.subTest((kind, case)):
                    drawn = self._render_in_browser(folder, chart)
                    self.assertEqual(
                        sorted(name for name, _ in expected),
                        [name for name, _ in drawn],
                    )
                    # Every word is inside the black half of its own mask.
                    for name, x in drawn:
                        self.assertEqual(name[0], "L" if x < 320 else "R", (name, x))

    @patch("pathlib.Path.is_file", side_effect=OSError("Simulated OS Error"))
    def test_encode_image_to_base64_os_error(self, mock_is_file):
        """
        测试当 Path.is_file 抛出 OSError 时，_encode_image_to_base64 返回原始参数。
        """
        # 构造一个无效路径
        invalid_path = "/invalid/path/to/image.png"

        # 创建 WordCloud 实例并调用方法
        wordcloud = WordCloud()
        result = wordcloud._encode_image_to_base64(invalid_path)

        # 验证返回值是原始路径
        self.assertEqual(result, invalid_path)

    @patch("pathlib.Path.exists", side_effect=OSError("Simulated OS Error"))
    def test_encode_image_to_base64_os_error_on_exists(self, mock_exists):
        """
        测试当 Path.exists 抛出 OSError 时，_encode_image_to_base64 返回原始参数。
        """
        # 构造一个无效路径
        invalid_path = "/another/invalid/path.jpg"

        # 创建 WordCloud 实例并调用方法
        wordcloud = WordCloud()
        result = wordcloud._encode_image_to_base64(invalid_path)

        # 验证返回值是原始路径
        self.assertEqual(result, invalid_path)
