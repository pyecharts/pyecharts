from collections import Counter
from collections.abc import Iterable
from itertools import chain
from numbers import Number, Real

from .. import options as opts
from .. import types
from ..charts.base import Base
from ..commons.utils import find_axis_index
from ..globals import ChartType, RenderType, ThemeType, ToolTipFormatterType
from ..types import Optional, Sequence

_POINT_CHART_TYPES = (ChartType.LINE, ChartType.SCATTER, ChartType.EFFECT_SCATTER)


def _dataset_id(value) -> Optional[str]:
    # ECharts compares IDs as strings, and JavaScript writes 7.0 as "7"
    if isinstance(value, Real) and value == value // 1:
        value = int(value)
    return None if value is None else str(value)


def _has_plain_text(value) -> bool:
    # whether JavaScript writes the number the same way as _dataset_id()
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    return abs(value) <= 2**53 and "e" not in str(_dataset_id(value))


def _merge_datasets(options: dict, chart_options: dict, series: list):
    """
    Add the datasets of a chart to the options of the chart or Grid it is put in.

    Args:
        options (dict): Options of the combined chart, updated in place.
        chart_options (dict): Options of the added chart, left unchanged.
        series (list): Copies of the series of the added chart, updated in place.

    A reference to an ID means the dataset of the added chart, if it has one with
    this ID, and otherwise the one of the combined chart. ECharts doesn't allow
    duplicate IDs, so an added dataset loses an ID that is already in use, and the
    references to it use the index instead.
    """

    def as_list(datasets) -> list:
        if datasets is None:
            return []
        return [datasets] if isinstance(datasets, dict) else list(datasets)

    def is_empty(dataset: dict) -> bool:
        # add_dataset() without data only says that the data is in another chart
        keys = (
            "source",
            "transform",
            "fromDatasetIndex",
            "fromDatasetId",
            "fromTransformResult",
        )
        return all(dataset.get(key) is None for key in keys)

    datasets = as_list(chart_options.get("dataset"))
    if all(is_empty(dataset) for dataset in datasets):
        return

    current = as_list(options.get("dataset"))
    offset = len(current)
    used_ids = {_dataset_id(dataset.get("id")) for dataset in current} - {None}
    # New index of the datasets that lose their ID
    replaced_ids = {}
    for i, dataset in enumerate(datasets):
        dataset_id = _dataset_id(dataset.get("id"))
        if dataset_id in used_ids and not is_empty(dataset):
            replaced_ids.setdefault(dataset_id, i + offset)

    def move(item: dict, index_key: str, id_key: str):
        # ECharts prefers the index to the ID, and uses the first dataset without both
        index = item.get(index_key)
        dataset_id = _dataset_id(item.get(id_key))
        if index is None and dataset_id is not None:
            if dataset_id in replaced_ids:
                item[index_key] = replaced_ids[dataset_id]
                item[id_key] = None
            return
        index = index or 0
        # Any other index already refers to a dataset of the combined chart
        if index in range(len(datasets)) and not is_empty(datasets[int(index)]):
            item[index_key] = index + offset

    merged = [dict(dataset) for dataset in datasets]
    if offset:
        for dataset in merged:
            if _dataset_id(dataset.get("id")) in used_ids:
                dataset["id"] = None
            if any(
                dataset.get(key) is not None
                for key in (
                    "transform",
                    "fromDatasetIndex",
                    "fromDatasetId",
                    "fromTransformResult",
                )
            ):
                move(dataset, "fromDatasetIndex", "fromDatasetId")
        for item in series:
            if item.get("data") is None:
                move(item, "datasetIndex", "datasetId")
    options["dataset"] = current + merged


class Chart(Base):
    def __init__(
        self,
        init_opts: types.Init = opts.InitOpts(),
        render_opts: types.RenderInit = opts.RenderOpts(),
    ):
        if isinstance(init_opts, dict):
            temp_opts = opts.InitOpts()
            temp_opts.update(**init_opts)
            init_opts = temp_opts
        super().__init__(init_opts=init_opts, render_opts=render_opts)
        self.options.update(
            series=[],
            legend=[{"data": [], "selected": dict()}],
            tooltip=opts.TooltipOpts().opts,
        )
        self._chart_type: Optional[str] = None
        # set by RectChart.reversal_axis()
        self._is_reversed: bool = False
        # (reversed rows, original rows) of each series with reversed points
        self._reversed_points: list = []

    def set_dark_mode(
        self,
        dark_mode_colors: Optional[Sequence[str]] = None,
        dark_mode_bg_color: str = "#100C2A",
    ):
        # [Hard Code Here] The Echarts default Dark Mode Configurations
        if dark_mode_colors is None:
            dark_mode_colors = (
                "#4992ff #7cffb2 #fddd60 #ff6e76 #58d9f9 #05c091 #ff8a45 "
                "#8d48e3 #dd79ff"
            ).split()
        self.options.update(
            backgroundColor=dark_mode_bg_color,
            darkMode=True,
            color=dark_mode_colors,
        )
        self.theme = ThemeType.DARK
        return self

    def set_colors(self, colors: Sequence[str]):
        self.options.update(color=colors)
        return self

    def set_series_opts(
        self,
        label_opts: types.Label = None,
        linestyle_opts: types.LineStyle = None,
        splitline_opts: types.SplitLine = None,
        areastyle_opts: types.AreaStyle = None,
        axisline_opts: types.AxisLine = None,
        markpoint_opts: types.MarkPoint = None,
        markline_opts: types.MarkLine = None,
        markarea_opts: types.MarkArea = None,
        effect_opts: types.Effect = None,
        tooltip_opts: types.Tooltip = None,
        itemstyle_opts: types.ItemStyle = None,
        **kwargs,
    ):
        for s in self.options.get("series"):
            if label_opts:
                s.update(label=label_opts)

            if linestyle_opts:
                s.update(lineStyle=linestyle_opts)

            if splitline_opts:
                s.update(splitLine=splitline_opts)

            if areastyle_opts:
                s.update(areaStyle=areastyle_opts)

            if axisline_opts:
                s.update(axisLine=axisline_opts)

            if markpoint_opts:
                s.update(markPoint=markpoint_opts)

            if markline_opts:
                s.update(markLine=markline_opts)

            if markarea_opts:
                s.update(markArea=markarea_opts)

            if effect_opts:
                s.update(rippleEffect=effect_opts)

            if tooltip_opts:
                s.update(tooltip=tooltip_opts)

            if itemstyle_opts:
                s.update(itemStyle=itemstyle_opts)

            if len(kwargs) > 0:
                s.update(kwargs)

        return self

    def _append_legend(self, name):
        self.options.get("legend")[0].get("data").append(name)

    def _extend_unique_legend(self, names):
        legend = self.options["legend"][0]
        entries = {}
        for item in chain(legend["data"], names):
            name = item.get("name") if isinstance(item, dict) else item
            entries.setdefault(name, item)
        legend["data"] = list(entries.values())

    def _append_color(self, color: Optional[str]):
        if color:
            if self.options.get("color"):
                self.options.get("color").append(color)
            else:
                self.options.update(color=[color])

    def set_global_opts(
        self,
        title_opts: types.Title = opts.TitleOpts(),
        legend_opts: types.Legend = opts.LegendOpts(),
        tooltip_opts: types.Tooltip = None,
        toolbox_opts: types.Toolbox = None,
        brush_opts: types.Brush = None,
        xaxis_opts: types.Axis = None,
        yaxis_opts: types.Axis = None,
        visualmap_opts: types.VisualMap = None,
        datazoom_opts: types.DataZoom = None,
        graphic_opts: types.Graphic = None,
        axispointer_opts: types.AxisPointer = None,
        matrix_opts: types.Matrix = None,
        thumbnail_opts: types.Thumbnail = None,
    ):
        if tooltip_opts is None:
            tooltip_opts = opts.TooltipOpts(
                formatter=ToolTipFormatterType.get(self._chart_type, None)
            )

        self.options.update(
            title=title_opts,
            toolbox=toolbox_opts,
            tooltip=tooltip_opts,
            visualMap=visualmap_opts,
            dataZoom=datazoom_opts,
            graphic=graphic_opts,
            axisPointer=axispointer_opts,
            matrix=matrix_opts,
            thumbnail=thumbnail_opts,
        )

        if brush_opts is not None:
            self.options.update(brush=brush_opts)

        if isinstance(legend_opts, opts.LegendOpts):
            legend_opts = legend_opts.opts
        for _s in self.options["legend"]:
            # _s.update(legend_opts)
            _s.update(**{k: v for k, v in legend_opts.items() if v is not None})

        if xaxis_opts and self.options.get("xAxis", None):
            if isinstance(xaxis_opts, opts.AxisOpts):
                xaxis_opts = xaxis_opts.opts
            self.options["xAxis"][0].update(xaxis_opts)

        if yaxis_opts and self.options.get("yAxis", None):
            if isinstance(yaxis_opts, opts.AxisOpts):
                yaxis_opts = yaxis_opts.opts
            self.options["yAxis"][0].update(yaxis_opts)
            # the type of the Y axis decides whether the points are reversed
            if self._is_reversed or self._reversed_points:
                self._reverse_points()

        return self

    def add_dataset(
        self,
        source: types.Union[types.Sequence, types.JSFunc] = None,
        dimensions: types.Optional[types.Sequence] = None,
        source_header: types.Optional[bool] = None,
        transform: types.Optional[Sequence[opts.DatasetTransformOpts]] = None,
        from_dataset_index: types.Optional[types.Numeric] = None,
        from_dataset_id: types.Optional[types.Numeric] = None,
        from_transform_result: types.Optional[types.Numeric] = None,
    ):
        if self.options.get("dataset") is not None:
            self.options.get("dataset").append(
                {
                    "source": source,
                    "dimensions": dimensions,
                    "sourceHeader": source_header,
                    "transform": transform,
                    "fromDatasetIndex": from_dataset_index,
                    "fromDatasetId": from_dataset_id,
                    "fromTransformResult": from_transform_result,
                }
            )
        else:
            self.options.update(
                dataset=[
                    {
                        "source": source,
                        "dimensions": dimensions,
                        "sourceHeader": source_header,
                        "transform": transform,
                        "fromDatasetIndex": from_dataset_index,
                        "fromDatasetId": from_dataset_id,
                        "fromTransformResult": from_transform_result,
                    }
                ]
            )
        return self


class RectChart(Chart):
    def __init__(
        self,
        init_opts: types.Init = opts.InitOpts(),
        render_opts: types.RenderInit = opts.RenderOpts(),
    ):
        super().__init__(init_opts=init_opts, render_opts=render_opts)
        self.options.update(xAxis=[opts.AxisOpts().opts], yAxis=[opts.AxisOpts().opts])

    def extend_axis(
        self,
        xaxis_data: Sequence = None,
        xaxis: types.Axis = None,
        yaxis: types.Axis = None,
    ):
        if xaxis is not None:
            if isinstance(xaxis, opts.AxisOpts):
                xaxis = xaxis.opts
            # copy, so the same options can be reused for other axes and charts
            self.options["xAxis"].append({**xaxis, "data": xaxis_data})
        if yaxis is not None:
            if isinstance(yaxis, opts.AxisOpts):
                yaxis = yaxis.opts
            self.options["yAxis"].append(dict(yaxis))
        return self

    def add_xaxis(self, xaxis_data: Sequence):
        self.options["xAxis"][0].update(data=xaxis_data)
        self._xaxis_data = xaxis_data
        return self

    def reversal_axis(self):
        self.options["yAxis"][0]["data"] = self._xaxis_data
        self.options["xAxis"][0]["data"] = None
        self._is_reversed = True
        self._reverse_points()
        return self

    def _axis_index(self, series: dict, axis: str) -> Optional[int]:
        index, axis_id = series.get(f"{axis}Index"), series.get(f"{axis}Id")
        if index is None and axis_id is not None:
            return find_axis_index(self.options[axis], axis_id)
        index = index or 0
        # 1.0 is a valid index in JavaScript, but not for a Python list
        is_valid = isinstance(index, Real) and index >= 0 and index % 1 == 0
        return int(index) if is_valid else None

    def _has_reversed_points(self, series: dict) -> bool:
        # Line, Scatter and EffectScatter store [x, y] rows instead of plain values
        if not self._is_reversed or not isinstance(self._xaxis_data, Iterable):
            return False
        if series.get("type") not in _POINT_CHART_TYPES:
            return False
        if not isinstance(series.get("data"), (list, tuple)):
            return False
        if series.get("coordinateSystem") not in (None, "cartesian2d"):
            return False
        # encode already says which value belongs to which axis
        if series.get("encode") is not None or self._axis_index(series, "xAxis") != 0:
            return False
        # an explicit type can keep the labels off the Y axis
        index, axes = self._axis_index(series, "yAxis"), self.options["yAxis"]
        axis = axes[index] if index is not None and index < len(axes) else {}
        if axis.get("type") is None:
            return axis.get("data") is not None
        return axis["type"] == "category"

    def _reverse_points(self):
        from .basic_charts.scatter import _same_data

        for series in self.options["series"]:
            data = series.get("data")
            original = next(
                (old for new, old in self._reversed_points if new is data), None
            )
            if self._has_reversed_points(series) == (original is not None):
                continue
            if original is not None:
                series["data"] = original
                continue
            # new list, the data can be shared with the chart passed to overlap()
            series["data"] = rows = list(data)
            self._reversed_points.append((rows, data))
            is_first_axis = self._axis_index(series, "yAxis") == 0
            labels = list(self._xaxis_data)
            counts = Counter(map(_dataset_id, labels))
            for i, (row, label) in enumerate(zip(rows, labels)):
                if not isinstance(row, list) or len(row) < 2:
                    continue
                if _same_data(row[0], label, same_nan=True):
                    position = row[0]
                    if is_first_axis and isinstance(label, Number):
                        # On an axis with labels, ECharts takes a number for an
                        # index. The text finds the label on any chart's axis.
                        text = _dataset_id(label)
                        is_text = counts[text] == 1 and _has_plain_text(label)
                        position = text if is_text else i
                    rows[i] = [row[1], position, *row[2:]]

    def overlap(self, chart: Base):
        from .basic_charts.scatter import _IndexedScatterData

        self.options.get("legend")[0].get("data").extend(
            chart.options.get("legend")[0].get("data")
        )
        if self.options.get("legend")[0].get("selected") is not None:
            self.options.get("legend")[0].get("selected").update(
                chart.options.get("legend")[0].get("selected")
            )
        x_axes = self.options.get("xAxis") or []
        # Keep set_series_opts() local to this chart without copying the data.
        series = [item.copy() for item in chart.options.get("series")]
        for item in series:
            data = item.get("data")
            if isinstance(data, _IndexedScatterData):
                item["data"] = data.for_axes(
                    x_axes, item.get("xAxisIndex"), item.get("xAxisId")
                )
        _merge_datasets(self.options, chart.options, series)
        self.options.get("series").extend(series)
        # the points of the added chart have to follow the axes of this one
        self._reversed_points.extend(getattr(chart, "_reversed_points", []))
        if self._is_reversed or self._reversed_points:
            self._reverse_points()
        self.js_dependencies.add(*chart.js_dependencies.items)
        # to merge colors of chart
        chart_colors = chart.options.get("color")
        if self.options.get("color") is None:
            if chart_colors:
                self.options.update(color=list(chart_colors))
        else:
            if chart_colors:
                self.options.get("color").extend(chart_colors)
        return self


class Chart3D(Chart):
    """
    `Chart3D`类是所有 3D 类图表的基类，继承自 `Chart` 类
    """

    def __init__(
        self,
        init_opts: types.Init = opts.InitOpts(),
        render_opts: types.RenderInit = opts.RenderOpts(),
    ):
        super().__init__(init_opts, render_opts)
        # echarts-gl only works with the canvas renderer
        self.renderer = RenderType.CANVAS
        self.js_dependencies.add("echarts-gl")
        self._3d_chart_type: Optional[str] = None  # 3d chart type,don't use it directly

    def add_globe(
        self,
        is_show: bool = True,
        globe_radius: types.Numeric = 100,
        globe_outer_radius: types.Numeric = 150,
        environment: str = "auto",
        base_texture: types.Union[str, types.JsCode, None] = None,
        height_texture: types.Union[str, types.JsCode, None] = None,
        displacement_texture: types.Union[str, types.JsCode, None] = None,
        displacement_scale: types.Numeric = 0,
        displacement_quality: str = "medium",
        shading: types.Optional[str] = None,
        realistic_material_opts: types.Optional[types.Map3DRealisticMaterial] = None,
        lambert_material_opts: types.Optional[types.Map3DLambertMaterial] = None,
        color_material_opts: types.Optional[types.Map3DColorMaterial] = None,
        light_opts: types.Optional[types.Map3DLight] = None,
        post_effect_opts: types.Optional[types.Map3DPostEffect] = None,
        is_enable_super_sampling: types.Union[str, bool] = "auto",
        view_control_opts: types.Optional[types.Map3DViewControl] = None,
        layers: types.Optional[types.GlobeLayers] = None,
        z_level: types.Numeric = -10,
        pos_left: types.Union[str, types.Numeric] = "auto",
        pos_top: types.Union[str, types.Numeric] = "auto",
        pos_right: types.Union[str, types.Numeric] = "auto",
        pos_bottom: types.Union[str, types.Numeric] = "auto",
        width: types.Union[str, types.Numeric] = "auto",
        height: types.Union[str, types.Numeric] = "auto",
    ):
        self.options.update(
            globe={
                "show": is_show,
                "globeRadius": globe_radius,
                "globeOuterRadius": globe_outer_radius,
                "environment": environment,
                "baseTexture": base_texture,
                "heightTexture": height_texture,
                "displacementTexture": displacement_texture,
                "displacementScale": displacement_scale,
                "displacementQuality": displacement_quality,
                "shading": shading,
                "realisticMaterial": realistic_material_opts,
                "lambertMaterial": lambert_material_opts,
                "colorMaterial": color_material_opts,
                "light": light_opts,
                "postEffect": post_effect_opts,
                "temporalSuperSampling": {"enable": is_enable_super_sampling},
                "viewControl": view_control_opts,
                "layers": layers,
                "zlevel": z_level,
                "left": pos_left,
                "top": pos_top,
                "right": pos_right,
                "bottom": pos_bottom,
                "width": width,
                "height": height,
            }
        )
        return self


class ThreeAxisChart(Chart3D):
    def add(
        self,
        series_name: str,
        data: Sequence,
        coordinate_system: Optional[str] = None,
        shading: Optional[str] = None,
        itemstyle_opts: types.ItemStyle = None,
        label_opts: types.Label = opts.LabelOpts(is_show=False),
        grid_3d_index: types.Numeric = 0,
        xaxis3d_opts: types.Axis3D = opts.Axis3DOpts(type_="value", name="X"),
        yaxis3d_opts: types.Axis3D = opts.Axis3DOpts(type_="value", name="Y"),
        zaxis3d_opts: types.Axis3D = opts.Axis3DOpts(type_="value", name="Z"),
        grid3d_opts: types.Grid3D = opts.Grid3DOpts(),
        encode: types.Union[types.JSFunc, dict, None] = None,
        emphasis_opts: types.Optional[types.Emphasis3D] = None,
        is_parametric: types.Optional[bool] = None,
        is_show_wire_frame: types.Optional[bool] = None,
        wire_frame_line_style_opts: types.Optional[opts.LineStyleOpts] = None,
        equation: types.Optional[dict] = None,
        parametric_equation: types.Optional[dict] = None,
    ):
        self.options.get("legend")[0].get("data").append(series_name)
        self.options.update(
            xAxis3D=xaxis3d_opts,
            yAxis3D=yaxis3d_opts,
            zAxis3D=zaxis3d_opts,
            grid3D=grid3d_opts,
        )

        if self._3d_chart_type == "surface":
            self.options.get("series").append(
                {
                    "type": self._3d_chart_type,
                    "name": series_name,
                    "coordinateSystem": coordinate_system,
                    "data": data,
                    "label": label_opts,
                    "shading": shading,
                    "grid3DIndex": grid_3d_index,
                    "itemStyle": itemstyle_opts,
                    "parametric": is_parametric,
                    "wireframe": {
                        "show": is_show_wire_frame,
                        "lineStyle": wire_frame_line_style_opts,
                    },
                    "equation": equation,
                    "parametricEquation": parametric_equation,
                }
            )
        else:
            self.options.get("series").append(
                {
                    "type": self._3d_chart_type,
                    "name": series_name,
                    "coordinateSystem": coordinate_system,
                    "data": data,
                    "label": label_opts,
                    "shading": shading,
                    "grid3DIndex": grid_3d_index,
                    "itemStyle": itemstyle_opts,
                    "emphasis": emphasis_opts,
                    "encode": encode,
                }
            )
        return self
