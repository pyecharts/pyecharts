import unittest

from pyecharts.components import Image


class TestImageEscape(unittest.TestCase):
    def test_quotes_in_attributes_are_escaped(self):
        image = Image().add("a.png", style_opts={"alt": 'Sales "2026"'})
        self.assertIn('alt="Sales &quot;2026&quot;"', image.html_content)
