"""
Optional browser smoke test for BMap (Baidu Maps).

It runs only when both of these are available:

- an authorized Baidu Maps browser AK in the ``PYECHARTS_BMAP_AK``
  environment variable (its referer whitelist must allow local files), and
- Playwright with Chromium
  (``pip install playwright && playwright install chromium``).

Otherwise the tests are skipped. A skipped test means the BMap rendering is
UNVERIFIED, not that it passed.

The key is never printed: the rendered HTML (which has to contain the key) is
written to a temporary directory that is removed after each test, no
screenshots are taken, and the key is removed from any error message.
"""

import os
import pathlib
import tempfile
import unittest

from pyecharts import options as opts
from pyecharts.charts import BMap
from pyecharts.options import RenderOpts

BMAP_AK_ENV = "PYECHARTS_BMAP_AK"
TIMEOUT_MS = 30000
CENTER = [116.397428, 39.90923]

# Resolves to a truthy object once the Baidu map has drawn at least one tile
# image and ECharts has drawn the scatter overlay on its canvas.
RENDERED_JS = """
(chartId) => {
    const dom = document.getElementById(chartId);
    if (!dom || !window.echarts || !window.BMap || !BMap.Map) {
        return null;
    }
    const chart = echarts.getInstanceByDom(dom);
    if (!chart) {
        return null;
    }
    const bmapModel = chart.getModel().getComponent("bmap");
    const map = bmapModel && bmapModel.getBMap && bmapModel.getBMap();
    if (!map || !(map instanceof BMap.Map)) {
        return null;
    }
    const tiles = Array.from(dom.querySelectorAll("img")).filter(
        (img) => img.complete && img.naturalWidth >= 256 && img.naturalHeight >= 256
    ).length;
    let overlayPixels = 0;
    dom.querySelectorAll("canvas[data-zr-dom-id]").forEach((canvas) => {
        if (!canvas.width || !canvas.height) {
            return;
        }
        let data;
        try {
            const ctx = canvas.getContext("2d");
            data = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
        } catch (e) {
            return;
        }
        for (let i = 3; i < data.length; i += 4) {
            if (data[i] > 0) {
                overlayPixels++;
            }
        }
    });
    if (tiles === 0 || overlayPixels === 0) {
        return null;
    }
    return {tiles: tiles, overlayPixels: overlayPixels};
}
"""


class TestBMapBrowserSmoke(unittest.TestCase):
    def _get_ak(self) -> str:
        ak = os.environ.get(BMAP_AK_ENV, "").strip()
        if not ak:
            self.skipTest(
                "UNVERIFIED: {} is not set, BMap was not rendered "
                "in a browser".format(BMAP_AK_ENV)
            )
        return ak

    def _get_sync_playwright(self):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            self.skipTest(
                "UNVERIFIED: playwright is not installed, BMap was not "
                "rendered in a browser"
            )
        return sync_playwright

    @staticmethod
    def _open_in_chromium(sync_playwright, path: str, chart_id: str) -> dict:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                page = browser.new_page(viewport={"width": 1000, "height": 700})
                page.on("dialog", lambda dialog: dialog.dismiss())
                page.goto(pathlib.Path(path).as_uri())
                handle = page.wait_for_function(
                    RENDERED_JS, arg=chart_id, timeout=TIMEOUT_MS, polling=500
                )
                return handle.json_value()
            finally:
                browser.close()

    def _render_in_chromium(self, render_opts: RenderOpts):
        """Return (result, error); the key never leaves this frame."""
        ak = self._get_ak()
        sync_playwright = self._get_sync_playwright()
        chart = (
            BMap(render_opts=render_opts)
            .add_schema(baidu_ak=ak, center=CENTER, zoom=12)
            .add_coordinate("Beijing", CENTER[0], CENTER[1])
            .add(
                "smoke",
                [["Beijing", 1]],
                symbol_size=30,
                color="#d94e5d",
                label_opts=opts.LabelOpts(is_show=False),
            )
            # Only the scatter point may paint the ECharts canvas.
            .set_global_opts(
                legend_opts=opts.LegendOpts(is_show=False),
                tooltip_opts=opts.TooltipOpts(is_show=False),
            )
        )
        result, error = None, None
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = os.path.join(tmp_dir, "bmap_smoke.html")
            try:
                chart.render(path)
                result = self._open_in_chromium(sync_playwright, path, chart.chart_id)
            except Exception as err:
                # Keep the key out of the report, and do not chain the
                # original exception.
                error = "{}: {}".format(type(err).__name__, err).replace(
                    ak, "<redacted>"
                )
        return result, error

    def _assert_bmap_renders(self, render_opts: RenderOpts):
        result, error = self._render_in_chromium(render_opts)
        if error is not None:
            self.fail("BMap did not render in Chromium: " + error)
        self.assertGreater(result["tiles"], 0, "no map tiles rendered")
        self.assertGreater(result["overlayPixels"], 0, "no overlay rendered")

    def test_bmap_renders_in_browser(self):
        self._assert_bmap_renders(RenderOpts())

    def test_bmap_renders_in_browser_with_embedded_js(self):
        # echarts and the bmap extension are inlined; the Baidu SDK stays linked.
        self._assert_bmap_renders(RenderOpts(is_embed_js=True))
