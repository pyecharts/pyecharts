from typing import Sequence

import simplejson as json

from ... import options as opts
from ... import types
from ...charts.base import default
from ...charts.chart import Base
from ...commons.utils import remove_key_with_none_value
from ...globals import ChartType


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


class Timeline(Base):
    """
    `Timeline` provides functions like switching and playing between multiple charts.
    """

    def __init__(
        self,
        init_opts: types.Init = opts.InitOpts(),
        render_opts: types.RenderInit = opts.RenderOpts(),
    ):
        super().__init__(init_opts=init_opts, render_opts=render_opts)
        self.options = {"baseOption": {"series": [], "timeline": {}}, "options": []}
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
            return
        base.get("timeline").update(replaceMerge=replace)
        # Series of the last chart would stay in the first frame, and ECharts can't
        # create a themeRiver series without its singleAxis
        base.update(series=[])
