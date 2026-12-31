import base64
import os
import random
import re
from pathlib import Path

from ... import options as opts
from ... import types
from ...charts.chart import Chart
from ...commons.utils import JsCode
from ...exceptions import WordCloudMaskImageException
from ...globals import ChartType

SHAPES = ("cardioid", "diamond", "triangle-forward", "triangle", "pentagon", "star")

# None of these characters can end the JavaScript string or the script tag
_BASE64_IMAGE = re.compile(
    r"data:image/[\w.+-]+(;[\w-]+=[\w.-]+)*;base64,([A-Za-z0-9+/]+={0,2})",
    re.ASCII | re.IGNORECASE,
)


def gen_color():
    """
    generate random color for WordCloud
    """
    return "rgb(%s,%s,%s)" % (
        random.randint(0, 160),
        random.randint(0, 160),
        random.randint(0, 160),
    )


def _is_base64_image(data: str) -> bool:
    match = _BASE64_IMAGE.fullmatch(data)
    if match is None:
        return False
    try:
        base64.b64decode(match.group(2), validate=True)
    except ValueError:
        return False
    return True


class _MaskImage:
    """
    The JavaScript of a mask image. It is written when the chart is rendered,
    because a notebook gives the chart a new ID.
    """

    def __init__(self, chart: Chart, name: str, src: str):
        self._chart = chart
        self._name = name
        self._src = src

    def __str__(self) -> str:
        return f"""
        var {self._name} = new Image();
        // The image loads after the first setOption, so lay out the words again.
        {self._name}.onload = function () {{
            chart_{self._chart.chart_id}.resize();
        }};
        {self._name}.src = '{self._src}';
        """


class WordCloud(Chart):
    """
    <<< WordCloud >>>

    Word cloud is to visually highlight the keywords that
    appear frequently in the text.
    """

    def __init__(
        self,
        init_opts: types.Init = opts.InitOpts(),
        render_opts: types.RenderInit = opts.RenderOpts(),
    ):
        super().__init__(init_opts=init_opts, render_opts=render_opts)
        self.js_dependencies.add("echarts-wordcloud")
        self._mask_image_suffix: types.Sequence = ["jpg", "jpeg", "png", "ico"]

    def _create_mask_image_variable(self, data: str) -> JsCode:
        image_str = self._encode_image_to_base64(image_or_path=data)
        if image_str is None or not _is_base64_image(image_str):
            raise WordCloudMaskImageException(data=data)
        # Every series has its own mask
        name = f"maskImage_{self.chart_id}_{len(self.js_functions.items)}"
        self.add_js_funcs(_MaskImage(self, name, image_str))
        return JsCode(name)

    def _encode_image_to_base64(self, image_or_path: str) -> types.Optional[str]:
        image_or_path = os.fspath(image_or_path)
        if image_or_path.startswith("data:image/"):
            return image_or_path

        try:
            # 尝试判断是否为图片路径(base64 长度很长会导致 Pathlib 会异常)
            is_image_file = Path(image_or_path).is_file()
            is_image_file_exist = Path(image_or_path).exists()
            if is_image_file and is_image_file_exist:
                ext = Path(image_or_path).suffix[1:]
                if ext in self._mask_image_suffix:
                    with open(Path(image_or_path), "rb") as f:
                        data = base64.b64encode(f.read()).decode()
                        image_str = f"data:image/{ext};base64,{data}"
                    return image_str
        except OSError:
            return image_or_path

    def add(
        self,
        series_name: str,
        data_pair: types.Sequence,
        *,
        shape: str = "circle",
        mask_image: types.Optional[str] = None,
        word_gap: types.Numeric = 8,
        word_size_range: types.Optional[types.Sequence] = None,
        rotate_step: types.Numeric = 45,
        pos_left: types.Optional[str] = None,
        pos_top: types.Optional[str] = None,
        pos_right: types.Optional[str] = None,
        pos_bottom: types.Optional[str] = None,
        width: types.Optional[str] = None,
        height: types.Optional[str] = None,
        is_draw_out_of_bound: bool = False,
        tooltip_opts: types.Tooltip = None,
        itemstyle_opts: types.ItemStyle = None,
        textstyle_opts: types.TextStyle = None,
        emphasis_shadow_blur: types.Optional[types.Numeric] = None,
        emphasis_shadow_color: types.Optional[str] = None,
    ):
        text_style = textstyle_opts or {}
        if isinstance(text_style, opts.TextStyleOpts):
            text_style = text_style.opts

        data = []
        for n, v in data_pair:
            item = {"name": n, "value": v}
            # The color of a word takes precedence over the one in textstyle_opts
            if text_style.get("color") is None:
                item["textStyle"] = {"color": gen_color()}
            data.append(item)

        word_size_range = word_size_range or (12, 60)

        _rmin, _rmax = -90, 90
        # 确保设置的形状有效，单词的旋转角度应该设置在 [-90, 90]
        if shape in SHAPES:
            _rmin = _rmax = 0
        else:
            shape = "circle"

        if mask_image is not None:
            shape = None
            mask_image = self._create_mask_image_variable(data=mask_image)

        self.options.get("series").append(
            {
                "type": ChartType.WORDCLOUD,
                "name": series_name,
                "shape": shape,
                "maskImage": mask_image,
                "rotationRange": [_rmin, _rmax],
                "rotationStep": rotate_step,
                "gridSize": word_gap,
                "sizeRange": word_size_range,
                "data": data,
                "tooltip": tooltip_opts,
                "itemStyle": itemstyle_opts,
                "left": pos_left,
                "right": pos_right,
                "top": pos_top,
                "bottom": pos_bottom,
                "width": width,
                "height": height,
                "drawOutOfBound": is_draw_out_of_bound,
                "textStyle": textstyle_opts,
                "emphasis": {
                    "textStyle": {
                        "textShadowBlur": emphasis_shadow_blur,
                        "textShadowColor": emphasis_shadow_color,
                    },
                },
            }
        )
        return self
