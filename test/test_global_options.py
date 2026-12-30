import unittest

from pyecharts.commons.utils import remove_key_with_none_value
from pyecharts.options.global_options import (
    AnimationOpts,
    AngleAxisItem,
    AngleAxisOpts,
    AriaLabelOpts,
    AriaDecalOpts,
    AxisBreakOpts,
    AxisBreakAreaOpts,
    AxisBreakLabelLayoutOpts,
    AxisTickOpts,
    BlurOpts,
    CalendarYearLabelOpts,
    DatasetTransformOpts,
    Emphasis3DOpts,
    EmphasisOpts,
    GridOuterOpts,
    InitOpts,
    MatrixDividerLineStyleOpts,
    MatrixAxisDataOpts,
    MatrixAxisOpts,
    MatrixBodyDataOpts,
    MatrixBodyOrCornerOpts,
    MatrixBackgroundStyleOpts,
    MatrixOpts,
    ThumbnailWindowStyleOpts,
    ThumbnailOpts,
    ParallelAxisOpts,
    RadiusAxisItem,
    RadiusAxisOpts,
    SelectOpts,
    ToolBoxFeatureBrushOpts,
    ToolBoxFeatureDataViewOpts,
    ToolBoxFeatureDataZoomOpts,
    ToolBoxFeatureMagicTypeOpts,
    ToolBoxFeatureOpts,
    ToolBoxFeatureRestoreOpts,
    ToolBoxFeatureSaveAsImageOpts,
    ToolboxOpts,
    BrushOpts,
    DataZoomOpts,
    LegendOpts,
    VisualMapOpts,
    TooltipOpts,
)


class TestGlobalOptions(unittest.TestCase):
    def test_animation_options_remove_none(self):
        option = AnimationOpts()
        expected = {
            "animation": True,
            "animationDelay": 0,
            "animationDelayUpdate": 0,
            "animationDuration": 1000,
            "animationDurationUpdate": 300,
            "animationEasing": "cubicOut",
            "animationEasingUpdate": "cubicOut",
            "animationThreshold": 2000,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_aria_label_options_remove_none(self):
        option = AriaLabelOpts()
        expected = {
            "enabled": True,
            "general": {
                "withTitle": "这是一个关于“{title}”的图表。",
                "withoutTitle": "这是一个图表，",
            },
            "series": {
                "maxCount": 10,
                "single": {
                    "withName": "图表类型是{seriesType}，表示{seriesName}。",
                    "withoutName": "图表类型是{seriesType}。",
                },
                "multiple": {
                    "prefix": "它由{seriesCount}个图表系列组成。",
                    "withName": "图表类型是{seriesType}，表示{seriesName}。",
                    "withoutName": "图表类型是{seriesType}。",
                    "separator": {
                        "middle": "；",
                        "end": "。",
                    },
                },
            },
            "data": {
                "maxCount": 10,
                "allData": "其数据是——",
                "partialData": "其中，前{displayCnt}项是——",
                "withName": "{name}的数据是{value}",
                "withoutName": "{value}",
                "separator": {
                    "middle": "，",
                },
            },
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_aria_decal_options_remove_none(self):
        option = AriaDecalOpts()
        expected = {
            "show": False,
            "decals": {
                "symbol": "rect",
                "symbolSize": 1,
                "symbolKeepAspect": True,
                "color": "rgba(0, 0, 0, 0.2)",
                "dashArrayX": 5,
                "dashArrayY": 5,
                "rotation": 0,
                "maxTileWidth": 512,
                "maxTileHeight": 512,
            },
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_init_options_remove_none(self):
        option = InitOpts(animation_opts={}, aria_opts={})
        expected = {
            "animationOpts": {},
            "height": "500px",
            "page_title": "Awesome-pyecharts",
            "renderer": "canvas",
            "theme": "white",
            "width": "900px",
            "ariaOpts": {},
            "fill_bg": False,
            "is_horizontal_center": False,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_toolbox_feature_options_remove_none(self):
        save_as_image = ToolBoxFeatureSaveAsImageOpts()
        restore = ToolBoxFeatureRestoreOpts()
        data_view = ToolBoxFeatureDataViewOpts()
        data_zoom = ToolBoxFeatureDataZoomOpts()
        magic_type = ToolBoxFeatureMagicTypeOpts()
        brush = ToolBoxFeatureBrushOpts()

        option = ToolBoxFeatureOpts(
            save_as_image=save_as_image,
            restore=restore,
            data_view=data_view,
            data_zoom=data_zoom,
            magic_type=magic_type,
            brush=brush,
        )
        expected = {
            "saveAsImage": save_as_image,
            "restore": restore,
            "dataView": data_view,
            "dataZoom": data_zoom,
            "magicType": magic_type,
            "brush": brush,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_toolbox_options_remove_none(self):
        option = ToolboxOpts(feature={})
        expected = {
            "show": True,
            "orient": "horizontal",
            "itemSize": 15,
            "itemGap": 10,
            "left": "80%",
            "feature": {},
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_brush_options_remove_none(self):
        option = BrushOpts()
        expected = {
            "brushMode": "single",
            "brushStyle": {
                "borderColor": "rgba(120,140,180,0.8)",
                "borderWidth": 1,
                "color": "rgba(120,140,180,0.3)",
            },
            "brushType": "rect",
            "removeOnClick": True,
            "throttleDelay": 0,
            "throttleType": "fixRate",
            "toolbox": ["rect", "polygon", "keep", "clear"],
            "transformable": True,
            "z": 10000,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_data_zoom_options_remove_none(self):
        option = DataZoomOpts()

        # slider
        slider_expected = {
            "end": 80,
            "filterMode": "filter",
            "orient": "horizontal",
            "realtime": True,
            "show": True,
            "start": 20,
            "type": "slider",
            "zoomLock": False,
            "showDetail": True,
            "showDataShadow": True,
        }
        self.assertEqual(slider_expected, remove_key_with_none_value(option.opts))

        # insider
        option_1 = DataZoomOpts(type_="inside")
        inside_expected = {
            "end": 80,
            "filterMode": "filter",
            "orient": "horizontal",
            "realtime": True,
            "show": True,
            "start": 20,
            "type": "inside",
            "zoomLock": False,
            "showDetail": True,
            "showDataShadow": True,
            "disabled": False,
            "zoomOnMouseWheel": True,
            "moveOnMouseMove": True,
            "moveOnMouseWheel": True,
            "preventDefaultMouseMove": True,
        }
        self.assertEqual(inside_expected, remove_key_with_none_value(option_1.opts))

    def test_data_zoom_values_replace_the_default_range(self):
        option = DataZoomOpts(start_value="2024-03-01", end_value="2024-03-31").opts
        self.assertEqual(option["startValue"], "2024-03-01")
        self.assertEqual(option["endValue"], "2024-03-31")
        self.assertIsNone(option["start"])
        self.assertIsNone(option["end"])

    def test_data_zoom_with_one_value_keeps_the_other_default(self):
        option = DataZoomOpts(start_value=0).opts
        self.assertIsNone(option["start"])
        self.assertEqual(option["end"], 80)
        option = DataZoomOpts(end_value=0).opts
        self.assertEqual(option["start"], 20)
        self.assertIsNone(option["end"])

    def test_data_zoom_keeps_an_explicit_range_next_to_values(self):
        for start, end in [(0, 100), (20, 80), (None, 80), (20, None), (None, None)]:
            option = DataZoomOpts(
                range_start=start, range_end=end, start_value=3, end_value=5
            ).opts
            self.assertEqual((option["start"], option["end"]), (start, end))
            self.assertEqual((option["startValue"], option["endValue"]), (3, 5))

    def test_data_zoom_range_mode_picks_percent_or_value_for_each_side(self):
        for mode, expected in [
            (["percent", "percent"], (20, 80)),
            (["percent", "value"], (20, None)),
            (["value", "percent"], (None, 80)),
            (["value", "value"], (None, None)),
        ]:
            option = DataZoomOpts(start_value=0, end_value=5, range_mode=mode).opts
            self.assertEqual((option["start"], option["end"]), expected)
            self.assertEqual(option["rangeMode"], mode)

    def test_data_zoom_default_range_without_values(self):
        for mode in (None, ["percent", "percent"], ["value", "value"]):
            option = DataZoomOpts(range_mode=mode).opts
            self.assertEqual((option["start"], option["end"]), (20, 80))
        option = DataZoomOpts(range_start=None, range_end=None).opts
        self.assertEqual((option["start"], option["end"]), (None, None))

    def test_legend_options_remove_none(self):
        option = LegendOpts()
        expected = {
            "show": True,
            "padding": 5,
            "itemGap": 10,
            "itemWidth": 25,
            "itemHeight": 14,
            "backgroundColor": "transparent",
            "borderColor": "#ccc",
            "borderRadius": 0,
            "pageButtonItemGap": 5,
            "pageButtonPosition": "end",
            "pageFormatter": "{current}/{total}",
            "pageIconColor": "#2f4554",
            "pageIconInactiveColor": "#aaa",
            "pageIconSize": 15,
            "animationDurationUpdate": 800,
            "selector": False,
            "selectorPosition": "auto",
            "selectorItemGap": 7,
            "selectorButtonGap": 10,
            "triggerEvent": False,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_emphasis_and_blur_label_line_show_is_optional(self):
        for cls in (EmphasisOpts, BlurOpts):
            with self.subTest(cls=cls.__name__):
                # Not given: the state keeps the label line of the series
                self.assertIsNone(cls().opts["labelLine"]["show"])
                for is_show in (True, False):
                    option = cls(is_show_label_line=is_show).opts
                    self.assertIs(option["labelLine"]["show"], is_show)

    def test_visual_map_options_remove_none(self):
        option = VisualMapOpts(range_opacity=0.1)
        expected = {
            "calculable": True,
            "inRange": {"color": ["#50a3ba", "#eac763", "#d94e5d"], "opacity": 0.1},
            "itemHeight": 140,
            "itemWidth": 20,
            "max": 100,
            "min": 0,
            "orient": "vertical",
            "show": True,
            "showLabel": True,
            "inverse": False,
            "splitNumber": 5,
            "type": "continuous",
            "hoverLink": True,
            "padding": 5,
            "borderWidth": 0,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_visual_map_item_size(self):
        for is_piecewise, sizes, expected in (
            (False, {}, (20, 140)),
            (False, {"item_width": 30}, (30, 140)),
            (False, {"item_height": 200}, (20, 200)),
            (True, {}, (20, 14)),
            (True, {"item_width": 30}, (30, 14)),
            (True, {"item_height": 20}, (20, 20)),
            (True, {"item_width": 30, "item_height": 20}, (30, 20)),
        ):
            with self.subTest(is_piecewise=is_piecewise, sizes=sizes):
                option = VisualMapOpts(is_piecewise=is_piecewise, **sizes).opts
                self.assertEqual(
                    (option["itemWidth"], option["itemHeight"]), expected
                )

    def test_visual_map_item_size_none_is_left_to_the_theme(self):
        for is_piecewise, height in ((False, 140), (True, 14)):
            for item_width, item_height, expected in (
                (None, None, {}),
                (None, 80, {"itemHeight": 80}),
                (30, None, {"itemWidth": 30}),
                (None, 0, {"itemHeight": height}),
                (0, None, {"itemWidth": 20}),
            ):
                with self.subTest(
                    is_piecewise=is_piecewise,
                    item_width=item_width,
                    item_height=item_height,
                ):
                    option = remove_key_with_none_value(
                        VisualMapOpts(
                            is_piecewise=is_piecewise,
                            item_width=item_width,
                            item_height=item_height,
                        ).opts
                    )
                    sizes = {
                        k: option[k] for k in ("itemWidth", "itemHeight") if k in option
                    }
                    self.assertEqual(sizes, expected)

    def test_visual_map_continuous_options(self):
        option = VisualMapOpts(
            type_="continuous",
            range_color=["red", "yellow"]
        )
        self.assertEqual(
            option.opts.get("inRange").get("color"),
            ["red", "yellow"],
        )

    def test_tool_tip_options_remove_none(self):
        option = TooltipOpts(textstyle_opts=None)
        expected = {
            "alwaysShowContent": False,
            "axisPointer": {"type": "line"},
            "borderWidth": 0,
            "hideDelay": 100,
            "confine": False,
            "displayTransition": True,
            "enterable": False,
            'order': 'seriesAsc',
            "padding": 5,
            "show": True,
            "showContent": True,
            "showDelay": 0,
            "trigger": "item",
            "appendToBody": False,
            "transitionDuration": 0.4,
            "triggerOn": "mousemove|click",
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_axis_tick_options_remove_none(self):
        option = AxisTickOpts()
        expected = {
            "show": True,
            "alignWithLabel": False,
            "inside": False,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_parallel_axis_options_remove_none(self):
        option = ParallelAxisOpts(dim=1)
        expected = {
            "dim": 1,
            "parallelIndex": 0,
            "realtime": True,
            "inverse": False,
            "scale": False,
            "logBase": 10,
            "silent": False,
            "triggerEvent": False,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_calendar_year_label_options_remove_none(self):
        option = CalendarYearLabelOpts()
        expected = {
            "show": True,
            "color": "#000",
            "fontStyle": "normal",
            "fontWeight": "normal",
            "fontFamily": "sans-serif",
            "fontSize": 12,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_angle_axis_item_remove_none(self):
        item = AngleAxisItem(textstyle_opts=None)
        expected = {}
        self.assertEqual(expected, remove_key_with_none_value(item.opts))

    def test_angle_axis_options_remove_none(self):
        mock_data = [AngleAxisItem(value="1"), AngleAxisItem(value="2")]
        option = AngleAxisOpts(data=mock_data)
        expected = {
            "data": mock_data,
            "startAngle": 90,
            "clockwise": False,
            "scale": False,
            "splitNumber": 5,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_radius_axis_item_remove_none(self):
        item = RadiusAxisItem()
        expected = {}
        self.assertEqual(expected, remove_key_with_none_value(item.opts))

    def test_radius_axis_options_remove_none(self):
        mock_data = [RadiusAxisItem(value="1"), RadiusAxisItem(value="2")]
        option = RadiusAxisOpts(data=mock_data)
        expected = {
            "data": mock_data,
            "nameGap": 15,
            "inverse": False,
            "scale": False,
            "splitNumber": 5,
            "minInterval": 0,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_dataset_transform_options_remove_none(self):
        option = DatasetTransformOpts()
        expected = {"type": "filter", "print": False}
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_emphasis_3d_options_remove_none(self):
        option = Emphasis3DOpts()
        expected = {}
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_blur_options_remove_none(self):
        option = BlurOpts()
        expected = {"labelLine": {}}
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_select_opts_remove_none(self):
        option = SelectOpts()
        expected = {}
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_axis_break_opts_remove_none(self):
        option = AxisBreakOpts()
        expected = {}
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_axis_break_area_opts_remove_none(self):
        option = AxisBreakAreaOpts()
        expected = {}
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_axis_break_label_layout_opts_remove_none(self):
        option = AxisBreakLabelLayoutOpts()
        expected = {}
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_grid_outer_opts_remove_none(self):
        option = GridOuterOpts()
        expected = {}
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_matrix_divider_line_style_opts_remove_none(self):
        option = MatrixDividerLineStyleOpts()
        expected = {
            "color": "#aaa",
            "width": 1,
            "type": "solid",
            "dashOffset": 0,
            "cap": "butt",
            "join": "bevel",
            "miterLimit": 10,
            "opacity": 1,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_matrix_axis_data_opts_remove_none(self):
        option = MatrixAxisDataOpts()
        expected = {}
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_matrix_axis_opts_remove_none(self):
        option = MatrixAxisOpts()
        expected = {
            "show": True,
            "silent": False,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_matrix_body_data_opts_remove_none(self):
        option = MatrixBodyDataOpts()
        expected = {}
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_matrix_body_or_corner_opts_remove_none(self):
        option = MatrixBodyOrCornerOpts()
        expected = {"silent": False}
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_matrix_background_style_opts_remove_none(self):
        option = MatrixBackgroundStyleOpts()
        expected = {
            "borderColor": "#ccc",
            "borderWidth": 1,
            "borderType": "solid",
            "borderRadius": 0,
            "borderCap": "butt",
            "borderJoin": "bevel",
            "borderMiterLimit": 10,
            "shadowOffsetX": 0,
            "shadowOffsetY": 0,
            "opacity": 1,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_matrix_opts_remove_none(self):
        option = MatrixOpts()
        expected = {"zlevel": 0, "z": 2}
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_thumbnail_window_style_opts_remove_none(self):
        option = ThumbnailWindowStyleOpts()
        expected = {
            "color": "#9ea0a5",
            "borderColor": "#b7b9be",
            "borderWidth": 1,
            "borderType": "solid",
            "borderDashOffset": 0,
            "borderCap": "butt",
            "borderJoin": "bevel",
            "borderMiterLimit": 10,
            "shadowOffsetX": 0,
            "shadowOffsetY": 0,
            "opacity": 0.3,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))

    def test_thumbnail_opts_remove_none(self):
        option = ThumbnailOpts()
        expected = {
            "show": True,
            "zlevel": 0,
            "z": 2,
        }
        self.assertEqual(expected, remove_key_with_none_value(option.opts))
