from typing import Optional, Sequence

import simplejson as json

from ... import options as opts
from ... import types
from ...options.series_options import BasicOpts
from ...charts.base import default
from ...charts.chart import Base, _dataset_id
from ...commons.utils import remove_key_with_none_value
from ...globals import ChartType, ThemeType
from ...options.global_options import DefaultAnimationOpts


def _word_cloud_options(frame: dict) -> list:
    """
    Get the options of the word clouds in a frame, without their names and words
    """
    return [
        json.dumps(
            remove_key_with_none_value({**series, "name": None, "data": None}),
            default=default,
            ignore_nan=True,
            sort_keys=True,
        )
        for series in frame.get("series") or []
        if series.get("type") == ChartType.WORDCLOUD
    ]


def _given_keys(frame: dict, component: str, *path: str) -> list:
    """
    Get the keys that each item of a component sets at a path, such as
    `splitArea.areaStyle`. ECharts takes the ones that are left out from the frame
    shown before, and not from the theme or the normal state.
    """
    result = []
    for item in _as_list(frame.get(component)):
        for key in path:
            item = getattr(item, "opts", item)
            item = item.get(key) if isinstance(item, dict) else None
        item = getattr(item, "opts", item)
        given = item if isinstance(item, dict) else {}
        result.append({key for key, value in given.items() if value is not None})
    return result


# Components that are only replaced if the frames have different ones
_FRAME_COMPONENTS = ("geo3D", "globe", "axisPointer", "brush")


def _structure(component):
    """
    Get which options of a component are set. Merging replaces their values, but it
    doesn't remove an option that the next frame leaves out. A component with another
    `id`, or one that is missing in a list, would stay as well.
    """
    if component is None:
        return []
    if isinstance(component, (list, tuple)):
        return [(_component_id(item), _option_keys(item)) for item in component]
    return _structure([component])


def _component_id(component) -> Optional[str]:
    if isinstance(component, BasicOpts):
        component = component.opts
    # ECharts compares IDs as strings
    value = component.get("id") if isinstance(component, dict) else None
    return None if value is None else str(value)


def _option_keys(component):
    if isinstance(component, BasicOpts):
        component = component.opts
    if isinstance(component, dict):
        return {k: _option_keys(v) for k, v in component.items() if v is not None}
    return True


class Timeline(Base):
    """
    `Timeline` provides functions like switching and playing between multiple charts.

    A brush, axisPointer, geo3D or globe is only shown in the frames of the charts that
    have it. ECharts treats one with the same `id` in two frames as the same component,
    so it keeps its state and the options that the next chart leaves out. Give such an
    option in both charts, or use different IDs. The buttons of a brush are hidden with
    it, unless the toolbox of the next chart or its features are written as `JsCode`.

    A split area style that an axis leaves out is that of the theme, and not that of
    the last frame. This doesn't work for axes with the same `id` in two frames: ECharts
    keeps what the next one leaves out. Give the style in both charts then, or use
    different IDs.

    If the charts differ in their datasets or in how their series refer to them, each
    chart only uses its own datasets. A dataset then doesn't inherit options that it
    leaves out, such as `sourceHeader`, from one with the same ID in another chart.

    The `bg_color` of a chart is only used in its own frame, the others get that of the
    timeline. If a theme has its own background, set the `bg_color` of the timeline as
    well: ECharts can't return to the background of a theme after a frame with another.

    The animation options of ECharts apply unless `init_opts` has `animation_opts`.
    """

    def __init__(
        self,
        init_opts: types.Init = opts.InitOpts(),
        render_opts: types.RenderInit = opts.RenderOpts(),
    ):
        super().__init__(init_opts=init_opts, render_opts=render_opts)
        base_options = dict(self.options)
        if isinstance(init_opts, opts.InitOpts):
            init_opts = init_opts.opts
        animation_opts = init_opts.get("animationOpts", DefaultAnimationOpts())
        if isinstance(animation_opts, DefaultAnimationOpts):
            if animation_opts.is_unchanged():
                # ECharts keeps its own defaults, which differ from AnimationOpts
                for key in animation_opts.opts:
                    base_options.pop(key, None)
        self.options = {
            "baseOption": {**base_options, "series": [], "timeline": {}},
            "options": [],
        }
        self.add_schema()
        self._time_points: types.Sequence = []

    def add_schema(
        self,
        axis_type: str = "category",
        current_index: types.Numeric = 0,
        orient: str = "horizontal",
        symbol: types.Optional[str] = None,
        symbol_size: types.Optional[types.Numeric] = None,
        play_interval: types.Optional[types.Numeric] = None,
        control_position: str = "left",
        is_auto_play: bool = False,
        is_loop_play: bool = True,
        is_rewind_play: bool = False,
        is_timeline_show: bool = True,
        is_inverse: bool = False,
        pos_left: types.Optional[str] = None,
        pos_right: types.Optional[str] = None,
        pos_top: types.Optional[str] = None,
        pos_bottom: types.Optional[str] = "-5px",
        width: types.Optional[str] = None,
        height: types.Optional[str] = None,
        linestyle_opts: types.LineStyle = None,
        label_opts: types.Label = None,
        itemstyle_opts: types.ItemStyle = None,
        graphic_opts: types.Graphic = None,
        checkpointstyle_opts: types.TimeLinkCheckPoint = None,
        controlstyle_opts: types.TimeLineControl = None,
        progress_linestyle_opts: types.LineStyle = None,
        progress_itemstyle_opts: types.ItemStyle = None,
        progress_label_opts: types.Label = None,
        coordinate_system: types.Optional[str] = None,
        coordinate_system_usage: types.Optional[str] = None,
        coord: types.Optional[types.Union[
            Sequence, types.Numeric, str]
        ] = None,
        calendar_index: types.Optional[types.Numeric] = None,
        calendar_id: types.Optional[types.Numeric] = None,
        matrix_index: types.Optional[types.Numeric] = None,
        matrix_id: types.Optional[types.Numeric] = None,
    ):
        self.options.get("baseOption").get("timeline").update(
            {
                "axisType": axis_type,
                "currentIndex": current_index,
                "orient": orient,
                "autoPlay": is_auto_play,
                "controlPosition": control_position,
                "loop": is_loop_play,
                "rewind": is_rewind_play,
                "show": is_timeline_show,
                "inverse": is_inverse,
                "symbol": symbol,
                "symbolSize": symbol_size,
                "playInterval": play_interval,
                "left": pos_left,
                "right": pos_right,
                "top": pos_top,
                "bottom": pos_bottom,
                "width": width,
                "height": height,
                "lineStyle": linestyle_opts,
                "label": label_opts,
                "itemStyle": itemstyle_opts,
                "graphic": graphic_opts,
                "checkpointStyle": checkpointstyle_opts,
                "controlStyle": controlstyle_opts,
                "progress": {
                    "lineStyle": progress_linestyle_opts,
                    "itemStyle": progress_itemstyle_opts,
                    "label": progress_label_opts,
                },
                "coordinateSystem": coordinate_system,
                "coordinateSystemUsage": coordinate_system_usage,
                "coord": coord,
                "calendarIndex": calendar_index,
                "calendarId": calendar_id,
                "matrixIndex": matrix_index,
                "matrixId": matrix_id,
            }
        )
        return self

    def add(self, chart: Base, time_point: str):
        self._add_custom_maps(chart)
        for dep in chart.js_dependencies.items:
            self.js_dependencies.add(dep)
        self._time_points.append(time_point)

        self.options.get("baseOption").get("timeline").update(data=self._time_points)
        self.options.get("options").append(
            {
                "backgroundColor": chart.options.get("backgroundColor"),
                "legend": chart.options.get("legend"),
                "series": chart.options.get("series"),
                "grid": chart.options.get("grid"),
                "xAxis": chart.options.get("xAxis"),
                "yAxis": chart.options.get("yAxis"),
                "title": chart.options.get("title"),
                "tooltip": chart.options.get("tooltip"),
                "visualMap": chart.options.get("visualMap"),
                "color": chart.options.get("color"),
                "graphic": chart.options.get("graphic"),
                "bmap": chart.options.get("bmap"),
                "toolbox": chart.options.get("toolbox"),
                "dataset": chart.options.get("dataset"),
                "radiusAxis": chart.options.get("radiusAxis"),
                "angleAxis": chart.options.get("angleAxis"),
                "polar": chart.options.get("polar"),
                "radar": chart.options.get("radar"),
                "geo": chart.options.get("geo"),
                "parallel": chart.options.get("parallel"),
                "parallelAxis": chart.options.get("parallelAxis"),
                "calendar": chart.options.get("calendar"),
                "singleAxis": chart.options.get("singleAxis"),
                "xAxis3D": chart.options.get("xAxis3D"),
                "yAxis3D": chart.options.get("yAxis3D"),
                "zAxis3D": chart.options.get("zAxis3D"),
                "grid3D": chart.options.get("grid3D"),
                "geo3D": chart.options.get("geo3D"),
                "globe": chart.options.get("globe"),
                "axisPointer": chart.options.get("axisPointer"),
                "brush": chart.options.get("brush"),
            }
        )
        self.__check_components(chart)
        self.options.get("baseOption").update(series=chart.options.get("series"))
        self.__check_frame_components()
        return self

    def __check_components(self, chart: Base):
        components = [
            "grid",
            "xAxis",
            "yAxis",
            "polar",
            "radiusAxis",
            "geo",
            "angleAxis",
            "radar",
            "visualMap",
            "dataZoom",
            "legend",
        ]

        for component in components:
            c = chart.options.get(component, None)
            if c is not None:
                self.options.get("baseOption").update({component: c})

    def __check_frame_components(self):
        """
        Show calendar, singleAxis, parallel and parallelAxis in their own frame only.

        ECharts merges the first frame into `baseOption` and each other frame into the
        one shown before, so these would stay on the screen. Therefore `baseOption`
        doesn't have them, and `replaceMerge` replaces them when the frame changes.

        Word clouds with different options are replaced as well, but only without an `id`
        or with another `id` in each frame. ECharts merges series with the same `id`, so
        these keep the options that the next frame leaves out.

        geo3D, globe, axisPointer and brush are replaced if they differ in more than
        their values. This also needs no `id` or another `id` in each frame.
        """
        base = self.options.get("baseOption")
        # Which of them each frame has, for the parallel axes by name
        frames = [
            (
                frame.get("calendar") is not None,
                frame.get("singleAxis") is not None,
                [axis.get("name") for axis in frame.get("parallelAxis") or []],
            )
            for frame in self.options.get("options")
        ]
        series_counts = {
            len(frame.get("series") or []) for frame in self.options.get("options")
        }
        word_clouds = [
            word_cloud
            for word_cloud in map(_word_cloud_options, self.options.get("options"))
            if word_cloud
        ]
        # A series that the next frame doesn't have would stay, and a word cloud
        # would keep the options that only the frame before has, e.g. its font
        replace_series = len(series_counts) > 1 or any(
            word_cloud != word_clouds[0] for word_cloud in word_clouds
        )

        if any(frame != frames[0] for frame in frames):
            # A series left over from another frame would miss its coordinate system
            replace = ["calendar", "singleAxis", "parallel", "parallelAxis", "series"]
        elif any(frames[0]):
            # Replacing the same parallel axes would clear what the user selected on them
            replace = ["calendar", "singleAxis"]
            if replace_series:
                replace.append("series")
        elif replace_series:
            replace = base["timeline"].get("replaceMerge") or []
            if isinstance(replace, str):
                replace = [replace]
            if "series" not in replace:
                replace = [*replace, "series"]
        else:
            replace = []

        added = []
        if self.__has_different_datasets():
            # ECharts would merge a dataset and a reference to it with those of
            # another frame, for example a new datasetIndex with an old datasetId
            added += ["dataset", "series"]
        for key in _FRAME_COMPONENTS:
            structures = [
                _structure(frame.get(key)) for frame in self.options.get("options")
            ]
            if any(structure != structures[0] for structure in structures):
                added.append(key)
        if added:
            current = replace or base["timeline"].get("replaceMerge") or []
            if isinstance(current, str):
                current = [current]
            replace = [*current, *(key for key in added if key not in current)]

        # An axis that leaves out a style of its split area would keep the one of
        # another frame, also of the last one, which is in `baseOption`
        for axis in ("xAxis", "yAxis", "radiusAxis", "angleAxis"):
            styles = [
                _given_keys(frame, axis, "splitArea", "areaStyle")
                for frame in self.options.get("options")
            ]
            if any(style != styles[0] for style in styles):
                current = replace or base["timeline"].get("replaceMerge") or []
                if isinstance(current, str):
                    current = [current]
                replace = [*current, *([] if axis in current else [axis])]
                base.pop(axis, None)
        if not replace:
            return
        base.get("timeline").update(replaceMerge=replace)
        # Series of the last chart would stay in the first frame, and ECharts can't
        # create a themeRiver series without its singleAxis
        base.update(series=[])

    def __has_different_datasets(self) -> bool:
        """
        Whether the frames differ in their datasets, apart from the data in them, or
        in the datasets that their series use.
        """

        def describe(frame: dict) -> tuple:
            datasets = [
                {
                    # Merging replaces the data, but not a key that is missing
                    key: key in ("source", "dimensions") or str(value)
                    for key, value in dataset.items()
                    if value is not None
                }
                for dataset in _as_list(frame.get("dataset"))
            ]
            series = [
                (
                    item.get("datasetIndex"),
                    _dataset_id(item.get("datasetId")),
                    item.get("data") is None,
                )
                for item in frame.get("series") or []
            ]
            return datasets, series

        frames = self.options.get("options")
        if not any(frame.get("dataset") for frame in frames):
            return False
        first = describe(frames[0])
        return any(describe(frame) != first for frame in frames[1:])

    def __set_frame_backgrounds(self, options: dict):
        """
        Give each frame its background, in place.

        ECharts keeps the background of the frame before if a frame has none, so a
        chart without one gets that of the timeline.
        """
        frames = options["options"]
        if all(frame.get("backgroundColor") is None for frame in frames):
            return
        background = options["baseOption"].get("backgroundColor")
        if background is None and self.theme == ThemeType.WHITE:
            # The other themes can have a background of their own
            background = "transparent"
        if background is not None:
            for frame in frames:
                if frame.get("backgroundColor") is None:
                    frame["backgroundColor"] = background

    def get_options(self) -> dict:
        options = super().get_options()
        self.__set_frame_backgrounds(options)
        replace = options["baseOption"]["timeline"].get("replaceMerge") or []
        if "dataset" in replace:
            for frame in options["options"]:
                _use_dataset_indices(frame)
        if "brush" in replace:
            _hide_brush_buttons(options["options"])
        return options


def _as_list(datasets) -> list:
    if datasets is None:
        return []
    return [datasets] if isinstance(datasets, dict) else list(datasets)


def _hide_brush_buttons(frames: list):
    """
    Hide the brush buttons in the frames without a brush, in place.

    ECharts adds these buttons to the first toolbox of a frame with a brush, and the
    next frame would keep them. The other features and toolboxes stay as they are.
    A toolbox or feature written as `JsCode` isn't changed, so it keeps the buttons.
    """
    for i, frame in enumerate(frames):
        if frame.get("brush") not in (None, [], ()):
            continue
        toolbox = frame.get("toolbox")
        if isinstance(toolbox, list) and toolbox:
            # With IDs, the first toolbox of the other frame can be any of these
            toolbox = [_without_brush_buttons(item) for item in toolbox]
        else:
            toolbox = _without_brush_buttons(toolbox)
        frames[i] = {**frame, "toolbox": toolbox}


def _without_brush_buttons(toolbox):
    options = _opts_dict(toolbox)
    feature = None if options is None else _opts_dict(options.get("feature"))
    if feature is None:
        return toolbox
    if feature.get("brush") is None:
        feature["brush"] = {"type": []}
    return {**options, "feature": feature}


def _opts_dict(value) -> Optional[dict]:
    """Get a copy of the options, or None if they are something else like `JsCode`"""
    if isinstance(value, BasicOpts):
        value = remove_key_with_none_value(value.opts)
    if not value:
        return {}
    return dict(value) if isinstance(value, dict) else None


def _use_dataset_indices(frame: dict):
    """
    Replace the dataset IDs of a frame by indices, in place.

    When ECharts replaces datasets, one whose ID was in the previous frame stays at
    its old position, so an index could mean another dataset. Without IDs the
    datasets of each frame are in their own order.
    """
    datasets = _as_list(frame.get("dataset"))
    indices = {}
    for i, dataset in enumerate(datasets):
        dataset_id = _dataset_id(dataset.pop("id", None))
        if dataset_id is not None:
            indices.setdefault(dataset_id, i)

    def resolve(item: dict, index_key: str, id_key: str):
        index = indices.get(_dataset_id(item.get(id_key)))
        if index is not None:
            del item[id_key]
            # ECharts prefers the index if there are both
            item.setdefault(index_key, index)

    for dataset in datasets:
        resolve(dataset, "fromDatasetIndex", "fromDatasetId")
    for item in frame.get("series") or []:
        resolve(item, "datasetIndex", "datasetId")
        if datasets and all(
            item.get(key) is None for key in ("data", "datasetIndex", "datasetId")
        ):
            # ECharts uses the first dataset then, but a series with the same ID in
            # the previous frame would leave its index behind
            item["datasetIndex"] = 0
