from ..types import Optional, Sequence, Union
from urllib.parse import urlparse, urlunparse
import http.client
import ssl


def _url_for_message(url: str) -> str:
    """Return the URL without user info, query string or fragment.

    Map API URLs carry the provider key in the query string (``ak=...``), so
    error messages must not include it.
    """
    parsed = urlparse(url)
    netloc = parsed.netloc.rpartition("@")[2]
    return urlunparse((parsed.scheme, netloc, parsed.path, "", "", ""))


class HTML:
    def __init__(self, data: Optional[str] = None):
        self.data = data

    def _repr_html_(self):
        return self.data

    def __html__(self):
        return self._repr_html_()


_lib_t1 = """new Promise(function(resolve, reject) {
    var script = document.createElement("script");
    script.onload = resolve;
    script.onerror = reject;
    script.src = "%s";
    document.head.appendChild(script);
}).then(() => {
"""

_lib_t2 = """
});"""

_css_t = """var link = document.createElement("link");
    link.rel = "stylesheet";
    link.type = "text/css";
    link.href = "%s";
    document.head.appendChild(link);
"""


class Javascript:
    def __init__(
        self,
        data: Optional[str] = None,
        lib: Optional[Union[str, Sequence]] = None,
        css: Optional[Union[str, Sequence]] = None,
    ):
        if isinstance(lib, str):
            lib = [lib]
        elif lib is None:
            lib = []
        if isinstance(css, str):
            css = [css]
        elif css is None:
            css = []
        self.lib = lib
        self.css = css
        self.data = data or ""
        self.javascript_contents = dict()

    def _repr_javascript_(self):
        r = ""
        for c in self.css:
            r += _css_t % c
        for d in self.lib:
            r += _lib_t1 % d
        r += self.data
        r += _lib_t2 * len(self.lib)
        return r

    def load_javascript_contents(self):
        # Keep the default TLS checks (certificate and hostname verification).
        ssl_context = ssl.create_default_context()

        for lib in self.lib:
            parsed_url = urlparse(lib)

            host: str = str(parsed_url.hostname)
            path: str = parsed_url.path or "/"
            if parsed_url.query:
                path = "{}?{}".format(path, parsed_url.query)
            scheme: str = parsed_url.scheme

            resp: Optional[http.client.HTTPResponse] = None
            failure: Optional[str] = None
            try:
                port: Optional[int] = parsed_url.port
                if scheme == "https":
                    conn = http.client.HTTPSConnection(
                        host, port, context=ssl_context
                    )
                else:
                    conn = http.client.HTTPConnection(host, port)
                conn.request("GET", path)
                resp = conn.getresponse()
                status = resp.status
                if status == 200:
                    contents = resp.read().decode("utf-8")
            except Exception as err:
                # The original error can repeat the full URL (for example
                # http.client.InvalidURL), map API key included, so keep only
                # its type. The new error is raised after this block so it has
                # no __context__ pointing back at the original one.
                failure = type(err).__name__
            finally:
                if resp is not None:
                    resp.close()

            # The request above keeps the full URL; the messages below leave out
            # credentials such as a map API key.
            if failure is not None:
                raise RuntimeError(
                    "Cannot load JavaScript lib: {} ({})".format(
                        _url_for_message(lib), failure
                    )
                ) from None
            if status != 200:
                raise RuntimeError(
                    "Cannot load JavaScript lib: {} (HTTP {})".format(
                        _url_for_message(lib), status
                    )
                )
            self.javascript_contents[lib] = contents
        return self
