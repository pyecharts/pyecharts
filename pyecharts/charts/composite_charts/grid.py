import copy
from itertools import chain
from typing import Optional

from ... import options as opts
from ... import types
from ...globals import ThemeType
from ...options.series_options import BasicOpts
from ..basic_charts.heatmap import HeatMap
from ..basic_charts.scatter import _IndexedScatterData
from ..chart import Base, Chart, RectChart, _merge_datasets

# Components that series or axes refer to by index, with the axes that belong to them
_INDEXED_COMPONENTS = {
    "radar": (),
    "polar": ("radiusAxis", "angleAxis"),
    "calendar": (),
    "singleAxis": (),
    "parallel": ("parallelAxis",),
}


def _component_list(options: dict, key: str) -> list:
    components = options.get(key)
    if components is None:
        return []
    if not isinstance(components, (list, tuple)):
        components = [components]
    return [
        dict(item.opts if isinstance(item, BasicOpts) else item)
        for item in components
    ]


def _merge_components(options: dict, chart_options: dict, series: list):
    """
    Add the components of a later chart to those of the Grid.

    A series without an index or ID gets the first component of its own chart. A given
    index, including 0, counts all components of the Grid, so series can share one.
    """
    for key, axis_keys in _INDEXED_COMPONENTS.items():
        components = _component_list(chart_options, key)
        if not components:
            continue
        current = _component_list(options, key)
        axes = {k: _component_list(chart_options, k) for k in axis_keys}
        if current:
            for item in series:
                if item.get(f"{key}Id") is None and item.get(f"{key}Index") is None:
                    item[f"{key}Index"] = len(current)
            for item in chain(*axes.values()):
                # The axes belong to the components of their chart. Their index is 0
                # by default, so it can't tell that another component is meant.
                index = item.get(f"{key}Index") or 0
                if item.get(f"{key}Id") is None and index in range(len(components)):
                    item[f"{key}Index"] = index + len(current)
        options[key] = current + components
        for axis_key, items in axes.items():
            options[axis_key] = _component_list(options, axis_key) + items


class Grid(Base):
    """
    `Gird` Drawing grid in rectangular coordinate. In a single grid,
    at most two X and Y axes each is allowed. Line chart, bar chart,
    and scatter chart (bubble chart) can be drawn in grid.

    Radar, polar, calendar, single axis and parallel components of all charts are kept.
    A series uses the one of its own chart, unless it has an index such as
    `radar_index`. That index counts the components of all charts in the grid.
    """

    def __init__(
        self,
        init_opts: types.Optional[types.Init] = None,
        render_opts: types.RenderInit = opts.RenderOpts(),
    ):
        super().__init__(init_opts=init_opts, render_opts=render_opts)
        self.options: types.Optional[dict] = None
        self._axis_index: int = 0
        self._grow_grid_index: int = 0

    def add(
        self,
        chart: Chart,
        grid_opts: types.Union[opts.GridOpts, dict],
        *,
        grid_index: Optional[int] = None,
        is_control_axis_index: bool = False,
    ):
        self._add_custom_maps(chart)
        if self.options is None:
            self.options = copy.deepcopy(chart.options)
            self.options.update(grid=[], title=[])

            # Priority Order: Grid > Other Chart
            self.options.update(backgroundColor=self.bg_color)

            # 如果是第一个添加的图表，则初始化 dataZoom 和 visualMap 配置
            self.options.update({"dataZoom": None, "visualMap": None})

            series = self.options["series"]
        else:
            # Keep grid indices local without copying the underlying series data.
            series = [item.copy() for item in chart.options["series"]]
            self.options["series"].extend(series)
            _merge_datasets(self.options, chart.options, series)

        for key in ("visualMap", "dataZoom"):
            value = chart.options.get(key)
            if value is not None:
                if self.options[key] is None:
                    self.options[key] = []
                self.options[key].extend(value if isinstance(value, list) else [value])

        # title 配置添加
        title = chart.options.get("title", opts.TitleOpts().opts)
        if isinstance(title, opts.TitleOpts):
            title = title.opts
        if not isinstance(title, types.Sequence):
            title = (title,)
        self.options.get("title").extend(title)

        if not is_control_axis_index:
            for s in series:
                s.update(xAxisIndex=self._axis_index, yAxisIndex=self._axis_index)

        for dep in chart.js_dependencies.items:
            self.js_dependencies.add(dep)

        if chart.options.get("geo") is not None:
            _grid_geo_option = self.options.get("geo")
            if _grid_geo_option is None or isinstance(_grid_geo_option, dict):
                self.options.update(geo=[chart.options.get("geo")])
            else:
                _grid_geo_option.append(chart.options.get("geo"))

        if isinstance(chart, RectChart):
            if grid_index is None:
                grid_index = self._grow_grid_index

            for key in ("xAxis", "yAxis"):
                if self._axis_index == 0:
                    axes = self.options[key]
                else:
                    axes = [axis.copy() for axis in chart.options[key]]
                    self.options[key].extend(axes)
                for axis in axes:
                    if axis.get("gridIndex") is None:
                        axis["gridIndex"] = grid_index
                if key == "yAxis" and is_control_axis_index:
                    offset = len(self.options[key]) - len(axes)
                    if offset and isinstance(chart, HeatMap):
                        chart._bind_grid_yaxes(axes, offset)

            # Resolve the final global index against the assembled Grid axes.
            # A scatter series may have been overlapped onto another chart.
            x_axes = self.options["xAxis"]
            for item in series:
                data = item.get("data")
                if isinstance(data, _IndexedScatterData):
                    item["data"] = data.for_grid(
                        x_axes, item.get("xAxisIndex"), item.get("xAxisId")
                    )
            self._grow_grid_index += 1

        if self._axis_index > 0:
            self.options.get("legend").extend(chart.options.get("legend"))
            _merge_components(self.options, chart.options, series)

        self.options.get("grid").append(grid_opts)
        self._axis_index += 1
        return self
