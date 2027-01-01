import unittest

from pyecharts.commons.utils import remove_key_with_none_value
from pyecharts import options as opts


class TestGraphicComponent(unittest.TestCase):
    def test_graphic_group(self):
        group = opts.GraphicGroup(
            graphic_item={"item": 1},
            is_diff_children_by_name=False,
        )
        expected = {
            "type": "group",
            "diffChildrenByName": False,
            "item": 1,
        }
        self.assertEqual(expected, remove_key_with_none_value(group.opts))

    def test_graphic_image(self):
        image = opts.GraphicImage(
            graphic_item={"item": 1}, graphic_imagestyle_opts={"opts": 1}
        )
        expected = {
            "type": "image",
            "item": 1,
            "style": {
                "opts": 1,
            },
        }
        self.assertEqual(expected, remove_key_with_none_value(image.opts))

    def test_graphic_text(self):
        text = opts.GraphicText(
            graphic_item={"item": 1}, graphic_textstyle_opts={"opts": 1}
        )
        expected = {
            "type": "text",
            "item": 1,
            "style": {
                "opts": 1,
            },
        }
        self.assertEqual(expected, remove_key_with_none_value(text.opts))

    def test_graphic_rect(self):
        rect = opts.GraphicRect(
            graphic_item={"item": 1},
            graphic_shape_opts={"width": 40, "height": 20},
            graphic_basicstyle_opts={"opts": 1},
        )
        expected = {
            "type": "rect",
            "item": 1,
            "shape": {"width": 40, "height": 20},
            "style": {
                "opts": 1,
            },
        }
        self.assertEqual(expected, remove_key_with_none_value(rect.opts))

    def test_graphic_basic_style_line_width(self):
        style = opts.GraphicBasicStyleOpts(stroke="blue", line_width=9)
        for item in (
            opts.GraphicRect(graphic_basicstyle_opts=style),
            opts.GraphicText(
                graphic_textstyle_opts=opts.GraphicTextStyleOpts(
                    text="a", graphic_basicstyle_opts=style
                )
            ),
        ):
            with self.subTest(type=item.opts["type"]):
                self.assertEqual(item.opts["style"]["lineWidth"], 9)

    def test_graphic_basic_style_keeps_default_line_width(self):
        # 0 would hide a stroke that is set without line_width
        style = opts.GraphicBasicStyleOpts(stroke="blue")
        self.assertNotIn("lineWidth", remove_key_with_none_value(style.opts))

    def test_graphic_text_style_keeps_font(self):
        # A font size of 0 would override the font and hide the text
        style = opts.GraphicTextStyleOpts(text="a", font="bold 26px Arial")
        self.assertNotIn("fontSize", remove_key_with_none_value(style.opts))
        style = opts.GraphicTextStyleOpts(text="a", font_size=26)
        self.assertEqual(style.opts["fontSize"], 26)
