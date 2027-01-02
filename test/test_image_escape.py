import unittest
from html import unescape
from html.parser import HTMLParser

from pyecharts.charts import Page, Tab
from pyecharts.components import Image

QUERY = "a.png?x=1&y=2"
QUOTED = 'Sales "2026"'
UNICODE = "\u9500\u552e \u00e9"


class _ImgParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            self.images.append(dict(attrs))


def _img_attrs(html):
    parser = _ImgParser()
    parser.feed(html)
    return parser.images[0]


def _image(src=QUERY, alt=QUOTED, title=UNICODE):
    return Image().add(src, style_opts={"alt": alt, "title": title})


class TestImageEscape(unittest.TestCase):
    def _check_raw_values(self, html):
        attrs = _img_attrs(html)
        self.assertEqual(attrs["src"], QUERY)
        self.assertEqual(attrs["alt"], QUOTED)
        self.assertEqual(attrs["title"], UNICODE)

    def test_quotes_in_attributes_are_escaped(self):
        self.assertIn('alt="Sales &quot;2026&quot;"', _image().html_content)

    def test_image_output(self):
        self._check_raw_values(_image().render_embed())

    def test_page_output(self):
        self._check_raw_values(Page().add(_image()).render_embed())

    def test_tab_output(self):
        self._check_raw_values(Tab().add(_image(), "image").render_embed())

    def test_notebook_output(self):
        self._check_raw_values(_image().render_notebook().__html__())

    def test_pre_escaped_values_are_kept_literally(self):
        image = _image(src="a.png?x=1&amp;y=2", alt="Tom &amp; Jerry")
        attrs = _img_attrs(image.render_embed())
        self.assertEqual(attrs["src"], "a.png?x=1&amp;y=2")
        self.assertEqual(attrs["alt"], "Tom &amp; Jerry")

    def test_unescape_migrates_pre_escaped_values(self):
        image = _image(src=unescape("a.png?x=1&amp;y=2"))
        self.assertEqual(_img_attrs(image.render_embed())["src"], QUERY)
