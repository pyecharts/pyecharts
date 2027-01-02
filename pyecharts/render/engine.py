import os

try:
    from collections.abc import Iterable
except ImportError:
    from collections import Iterable

from jinja2 import Environment

from ..commons import utils
from ..datasets import EXTRA, FILENAMES
from ..globals import CurrentConfig, NotebookType, RenderSepType
from ..types import Any, Optional
from .display import HTML, Javascript


def write_utf8_html_file(file_name: str, html_content: str):
    with open(file=file_name,
              mode="w+",
              encoding="utf-8",
              newline=RenderSepType.SepType) as html_file:
        html_file.write(html_content)


_SCRIPT_CHARSETS = {"echarts-gl": "utf-8"}

# Map provider SDK loaders (Baidu, AMap, Google) stay linked even with
# embed_js: they need a valid key, load more code from the provider when the
# page opens, and may resolve files from their own script URL, which an
# inline <script> does not have.
_LINKED_ONLY_PREFIXES = (
    "https://api.map.baidu.com",
    "https://webapi.amap.com",
    "https://maps.googleapis.com",
)


def _dependency_links(chart: Any):
    """
    Resolve the chart's dependencies into script links, stylesheet links
    and per-script charsets, the same way for linked and embedded rendering.
    """
    js_host = chart.js_host or CurrentConfig.ONLINE_HOST
    links = []
    css_links = []
    script_charsets = {}

    def add_dependency(dep, link, ext):
        if ext == "css":
            css_links.append(link)
        else:
            links.append(link)
            if dep in _SCRIPT_CHARSETS:
                script_charsets[link] = _SCRIPT_CHARSETS[dep]

    for dep in chart.js_dependencies.items:
        if dep.startswith(_LINKED_ONLY_PREFIXES):
            links.append(dep)
        if dep in FILENAMES:
            f, ext = FILENAMES[dep]
            _link = "{}{}.{}".format(js_host, f, ext)
            add_dependency(dep, _link, ext)
        else:
            for url, files in EXTRA.items():
                if dep in files:
                    f, ext = files[dep]
                    _link = "{}{}.{}".format(url, f, ext)
                    add_dependency(dep, _link, ext)
                    break
    return links, css_links, script_charsets


class RenderEngine:
    def __init__(self, env: Optional[Environment] = None):
        self.env = env or CurrentConfig.GLOBAL_ENV

    @staticmethod
    def generate_js_link(chart: Any) -> Any:
        if not chart.js_host:
            chart.js_host = CurrentConfig.ONLINE_HOST
        links, css_links, script_charsets = _dependency_links(chart)
        chart.dependencies = links
        chart._script_charsets = script_charsets
        if hasattr(chart, "css_libs"):
            chart.css_libs = chart.css_libs + css_links
        else:
            chart.css_libs = css_links
        return chart

    def render_chart_to_file(self, template_name: str, chart: Any, path: str, **kwargs):
        """
        Render a chart or page to local html files.

        :param chart: A Chart or Page object
        :param path: The destination file which the html code write to
        :param template_name: The name of template file.
        """
        tpl = self.env.get_template(template_name)
        html = utils.replace_placeholder(
            tpl.render(chart=self.generate_js_link(chart), **kwargs)
        )
        write_utf8_html_file(path, html)

    def render_chart_to_template(self, template_name: str, chart: Any, **kwargs) -> str:
        tpl = self.env.get_template(template_name)
        return utils.replace_placeholder(
            tpl.render(chart=self.generate_js_link(chart), **kwargs)
        )

    def render_chart_to_notebook(self, template_name: str, **kwargs) -> str:
        tpl = self.env.get_template(template_name)
        return utils.replace_placeholder(tpl.render(**kwargs))


def render(
    chart, path: str, template_name: str, env: Optional[Environment], **kwargs
) -> str:
    RenderEngine(env).render_chart_to_file(
        template_name=template_name, chart=chart, path=path, **kwargs
    )
    return os.path.abspath(path)


def render_embed(
    chart, template_name: str, env: Optional[Environment], **kwargs
) -> str:
    return RenderEngine(env).render_chart_to_template(
        template_name=template_name, chart=chart, **kwargs
    )


def render_notebook(self, notebook_template, lab_template):
    instance = self if isinstance(self, Iterable) else (self,)
    if CurrentConfig.NOTEBOOK_TYPE == NotebookType.JUPYTER_NOTEBOOK:
        require_config = utils.produce_require_dict(self.js_dependencies, self.js_host)
        return HTML(
            RenderEngine().render_chart_to_notebook(
                template_name=notebook_template,
                charts=instance,
                config_items=require_config["config_items"],
                libraries=require_config["libraries"],
            )
        )

    if CurrentConfig.NOTEBOOK_TYPE == NotebookType.JUPYTER_LAB:
        return HTML(
            RenderEngine().render_chart_to_notebook(
                template_name=lab_template, charts=instance
            )
        )

    if CurrentConfig.NOTEBOOK_TYPE == NotebookType.NTERACT:
        return HTML(self.render_embed())

    if CurrentConfig.NOTEBOOK_TYPE == NotebookType.ZEPPELIN:
        print("%html " + self.render_embed())


def load_javascript(chart):
    # All script links the template uses, including a custom js_host,
    # registered assets and map provider SDKs (e.g. for notebooks).
    scripts, _, _ = _dependency_links(chart)
    return Javascript(lib=scripts)


def load_embedded_javascript(chart):
    """Download the scripts that embed_js puts into the page.

    Map provider SDKs are not downloaded: the template links them instead.
    """
    javascript = load_javascript(chart)
    javascript.lib = [
        s for s in javascript.lib if not s.startswith(_LINKED_ONLY_PREFIXES)
    ]
    return javascript.load_javascript_contents()
