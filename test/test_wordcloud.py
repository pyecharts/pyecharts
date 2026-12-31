import base64
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
import urllib.request
from unittest.mock import patch

from pyecharts import options as opts
from pyecharts.charts import WordCloud
from pyecharts.exceptions import WordCloudMaskImageException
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


def find_chrome():
    names = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")
    paths = [shutil.which(name) for name in names]
    paths.append("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    for env in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        paths.append(
            os.path.join(
                os.environ.get(env, ""), "Google/Chrome/Application/chrome.exe"
            )
        )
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
        data_uri = "data:image/png;base64,iVBORw0KGgo="
        c = WordCloud().add("", words, mask_image=data_uri)
        self.assertIn(f".src = '{data_uri}';", c.js_functions.items[0])

    def test_wordcloud_mask_image_first_render_in_browser(self):
        chrome = find_chrome()
        if chrome is None:
            self.skipTest("Chrome is not installed")
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        # Local copies of the scripts, so that only this download needs the network.
        for name in ("echarts.min.js", "echarts-wordcloud.min.js"):
            script = download("https://assets.pyecharts.org/assets/v6/" + name)
            if script is None:
                self.skipTest("Cannot download " + name)
            with open(os.path.join(folder, name), "wb") as f:
                f.write(script)
        mask_file = os.path.join(folder, "mask.png")
        with open(mask_file, "wb") as f:
            f.write(base64.b64decode(MASK_IMAGE.split(",")[1]))

        names = "Python Go Rust Java Linux API Cloud HTTP TCP UDP Data JSON".split()
        data = [(name, 60 - i) for i, name in enumerate(names)]
        for kind, mask_image in (("base64", MASK_IMAGE), ("file", mask_file)):
            with self.subTest(kind):
                html = os.path.join(folder, kind + ".html")
                WordCloud(
                    init_opts=opts.InitOpts(
                        width="640px", height="360px", renderer="svg", js_host="./"
                    )
                ).add("", data, mask_image=mask_image, word_size_range=[12, 30]).render(
                    html
                )
                dom = subprocess.run(
                    [
                        chrome,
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
                texts = re.findall(r"<text[^>]*>([^<]+)</text>", dom)
                self.assertEqual(sorted(texts), sorted(names))
                # Every word is inside the black left half of the mask.
                for tag in re.findall(r"<text[^>]*>", dom):
                    x = float(
                        re.search(r"(?:translate|matrix)\(([^)]*)\)", tag)
                        .group(1)
                        .replace(",", " ")
                        .split()[-2]
                    )
                    self.assertLess(x, 320)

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
