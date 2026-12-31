import base64
import functools
import http.server
import json
import os
import queue
import re
import shutil
import subprocess
import tempfile
import threading
import time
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


# Runs before the scripts of the page. Sends the page to the test once all masks are
# decoded and the expected number of words stays unchanged, or when the time is up.
REPORT_SCRIPT = """
<script>
(function () {
    var start = Date.now(), errors = [], decoded = false, last = null, since = start;
    window.addEventListener('error', function (e) {
        errors.push(e.message || 'cannot load ' + e.target.src);
    }, true);
    function masks() {
        return Object.keys(window).filter(function (name) {
            return name.indexOf('maskImage_') === 0;
        });
    }
    function check() {
        var now = Date.now(), dom = document.body ? document.body.innerHTML : '';
        var words = document.querySelectorAll('text').length;
        if (dom !== last) { last = dom; since = now; }
        var ready = decoded && words >= %(words)d && now - since >= 500;
        if (!ready && now - start < %(timeout)d) { setTimeout(check, 50); return; }
        var report = {
            ready: ready, words: words, decoded: decoded, errors: errors,
            milliseconds: now - start, readyState: document.readyState, dom: dom,
            masks: masks().map(function (name) {
                return [name, window[name].complete, window[name].naturalWidth];
            })
        };
        fetch('/report', {method: 'POST', body: JSON.stringify(report)});
    }
    window.addEventListener('load', function () {
        var decoding = masks().map(function (name) { return window[name].decode(); });
        Promise.all(decoding).then(
            function () { decoded = true; },
            function (e) { errors.push(String(e)); }
        );
    });
    check();
})();
</script>
"""


class ReportHandler(http.server.SimpleHTTPRequestHandler):
    """Serves the pages, and receives their reports"""

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        self.send_response(204)
        self.end_headers()
        self.server.reports.put(json.loads(body.decode("utf-8")))

    def log_message(self, *args):
        pass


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

    def _render_in_browser(self, folder, chart, word_count):
        """Return the words in the browser with their horizontal positions"""
        run = tempfile.mkdtemp(dir=folder)
        page = os.path.basename(run) + ".html"
        chart.render(os.path.join(folder, page))
        with open(os.path.join(folder, page), "r+", encoding="utf-8") as f:
            script = REPORT_SCRIPT % {"words": word_count, "timeout": 30000}
            html = f.read().replace("<head>", "<head>" + script, 1)
            f.seek(0)
            f.write(html)

        handler = functools.partial(ReportHandler, directory=folder)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        server.daemon_threads = True
        server.reports = queue.Queue()
        threading.Thread(target=server.serve_forever, daemon=True).start()
        log = os.path.join(run, "browser.log")
        report = None
        try:
            with open(log, "wb") as output:
                browser = subprocess.Popen(
                    [
                        self.browser,
                        "--headless",
                        "--disable-gpu",
                        "--no-sandbox",
                        "--no-first-run",
                        "--no-default-browser-check",
                        "--use-mock-keychain",
                        "--user-data-dir=" + os.path.join(run, "profile"),
                        "--remote-debugging-port=0",
                        f"http://127.0.0.1:{server.server_port}/{page}",
                    ],
                    stdout=output,
                    stderr=subprocess.STDOUT,
                )
                # The page reports after 30 seconds at the latest, the rest is for the
                # start of the browser. Stop waiting if the browser is gone.
                deadline = time.monotonic() + 90
                while report is None and time.monotonic() < deadline:
                    exit_code = browser.poll()
                    try:
                        report = server.reports.get(timeout=1)
                    except queue.Empty:
                        if exit_code is not None:
                            break
                exit_code = browser.poll()
                if exit_code is None:
                    browser.kill()
                    browser.wait(timeout=30)
        finally:
            server.shutdown()
            server.server_close()

        with open(log, encoding="utf-8", errors="replace") as f:
            details = f"browser exit code: {exit_code} (None: was running)\n{f.read()}"
        if report is None:
            self.fail("The page did not report.\n" + details)
        details = json.dumps(report, indent=1, ensure_ascii=False) + "\n" + details
        self.assertEqual([], report["errors"], details)
        self.assertTrue(report["decoded"], details)

        result = []
        for tag, text in re.findall(r"(<text[^>]*>)([^<]+)</text>", report["dom"]):
            transform = re.search(r"(?:translate|matrix)\(([^)]*)\)", tag).group(1)
            x = float(transform.replace(",", " ").split()[-2])
            result.append((text, x))
        return sorted(result), details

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
                    drawn, details = self._render_in_browser(
                        folder, chart, len(expected)
                    )
                    self.assertEqual(
                        sorted(name for name, _ in expected),
                        [name for name, _ in drawn],
                        details,
                    )
                    # Every word is inside the black half of its own mask.
                    for name, x in drawn:
                        side = "L" if x < 320 else "R"
                        self.assertEqual(name[0], side, f"{name} at {x}\n{details}")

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
