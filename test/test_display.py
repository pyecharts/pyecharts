import ssl
import traceback
import unittest
from unittest.mock import MagicMock, patch

from pyecharts.render.display import HTML, Javascript


class TestDisplay(unittest.TestCase):

    def test_display_html(self):
        html_content = "<p>hello world<p/>"
        obj = HTML(html_content)
        self.assertEqual(obj.data, html_content)
        self.assertEqual(obj.__html__(), html_content)

    def test_display_javascript(self):
        js_content = "console.log('hello world')"
        obj = Javascript(js_content)
        self.assertEqual(obj.data, js_content)
        self.assertEqual(obj._repr_javascript_(), js_content)

    def test_display_javascript_v1(self):
        js_content = "console.log('hello world')"
        obj = Javascript(js_content, lib="test lib", css="test css")
        self.assertEqual(obj.data, js_content)

        obj_1 = Javascript(
            data=js_content,
            lib=["lib1", "lib2"],
            css=["css1", "css2"],
        )
        self.assertEqual(obj_1.data, js_content)
        rendered = obj_1._repr_javascript_()
        self.assertIn(js_content, rendered)
        self.assertEqual(rendered.count('link.rel = "stylesheet";'), 2)
        self.assertIn('link.href = "css1";', rendered)
        self.assertIn('link.href = "css2";', rendered)

    @patch("pyecharts.render.display.http.client.HTTPSConnection")
    def test_display_javascript_v2(self, mock_https_conn_cls):
        ok_resp = MagicMock()
        ok_resp.status = 200
        ok_resp.read.return_value = b"/* echarts */ var echarts = {};"
        missing_resp = MagicMock()
        missing_resp.status = 404

        mock_conn = MagicMock()
        mock_conn.getresponse.side_effect = [ok_resp, missing_resp]
        mock_https_conn_cls.return_value = mock_conn

        url = "https://assets.pyecharts.org/assets/v5/echarts.min.js"
        obj = Javascript(lib=[url])
        obj.load_javascript_contents()
        self.assertIn("echarts", obj.javascript_contents[url])

        obj_1 = Javascript(
            lib=["https://assets.pyecharts.org/assets/v4/echarts.min.js"]
        )
        with self.assertRaises(RuntimeError):
            obj_1.load_javascript_contents()

    @patch("pyecharts.render.display.http.client.HTTPConnection")
    def test_display_javascript_keeps_query_string(self, mock_http_conn_cls):
        mock_resp = MagicMock()
        mock_resp.status = 200
        mock_resp.read.return_value = b"var BMap = {};"

        mock_conn = MagicMock()
        mock_conn.getresponse.return_value = mock_resp
        mock_http_conn_cls.return_value = mock_conn

        url = "http://localhost:8080/api?v=2.0&ak=FAKE_AK"
        obj = Javascript(lib=[url])
        obj.load_javascript_contents()

        mock_conn.request.assert_called_once_with("GET", "/api?v=2.0&ak=FAKE_AK")
        self.assertEqual(obj.javascript_contents[url], "var BMap = {};")

    @patch("pyecharts.render.display.http.client.HTTPSConnection")
    def test_display_javascript_error_hides_query_credentials(
        self, mock_https_conn_cls
    ):
        mock_resp = MagicMock()
        mock_resp.status = 401
        mock_conn = MagicMock()
        mock_conn.getresponse.return_value = mock_resp
        mock_https_conn_cls.return_value = mock_conn

        url = "https://user:secret@api.map.baidu.com/api?v=2.0&ak=DUMMY_AK_123"
        obj = Javascript(lib=[url])
        with self.assertRaises(RuntimeError) as ctx:
            obj.load_javascript_contents()

        # The request still sends the key ...
        mock_conn.request.assert_called_once_with("GET", "/api?v=2.0&ak=DUMMY_AK_123")
        # ... but the error message does not.
        message = str(ctx.exception)
        self.assertNotIn("DUMMY_AK_123", message)
        self.assertNotIn("ak=", message)
        self.assertNotIn("secret", message)
        self.assertIn("https://api.map.baidu.com/api", message)
        self.assertIn("401", message)

    @patch("pyecharts.render.display.http.client.HTTPConnection")
    def test_display_javascript_v3_http(self, mock_http_conn_cls):
        mock_resp = MagicMock()
        mock_resp.status = 200
        mock_resp.read.return_value = b"var echarts = {};"

        mock_conn = MagicMock()
        mock_conn.getresponse.return_value = mock_resp
        mock_http_conn_cls.return_value = mock_conn

        url = "http://localhost:8080/assets/echarts.min.js"
        obj = Javascript(lib=[url])
        obj.load_javascript_contents()

        mock_http_conn_cls.assert_called_once_with("localhost", 8080)
        mock_conn.request.assert_called_once_with(
            "GET", "/assets/echarts.min.js"
        )
        self.assertEqual(obj.javascript_contents[url], "var echarts = {};")

    @patch("pyecharts.render.display.http.client.HTTPSConnection")
    def test_display_javascript_https_verifies_tls(self, mock_https_conn_cls):
        mock_resp = MagicMock()
        mock_resp.status = 200
        mock_resp.read.return_value = b"var echarts = {};"

        mock_conn = MagicMock()
        mock_conn.getresponse.return_value = mock_resp
        mock_https_conn_cls.return_value = mock_conn

        url = "https://example.com/assets/echarts.min.js"
        obj = Javascript(lib=[url])
        obj.load_javascript_contents()

        mock_https_conn_cls.assert_called_once()
        context = mock_https_conn_cls.call_args[1]["context"]
        self.assertIsInstance(context, ssl.SSLContext)
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(context.check_hostname)
        self.assertEqual(obj.javascript_contents[url], "var echarts = {};")

    def _assert_secret_not_shown(self, exc, secret):
        self.assertNotIn(secret, str(exc))
        self.assertNotIn(secret, repr(exc))
        shown = "".join(
            traceback.format_exception(type(exc), exc, exc.__traceback__)
        )
        self.assertNotIn(secret, shown)
        # No chained exception keeps the original (unredacted) error either.
        self.assertIsNone(exc.__cause__)
        self.assertIsNone(exc.__context__)

    @patch(
        "http.client.HTTPSConnection.connect",
        side_effect=OSError("TEST: network blocked"),
    )
    def test_display_javascript_invalid_url_hides_query_credentials(
        self, mock_connect
    ):
        # A space in the query makes http.client raise InvalidURL, whose
        # message repeats the whole query. No network access happens here.
        url = "https://assets.invalid/script.js?api_key=FAKE_REVIEW_KEY invalid"
        obj = Javascript(lib=[url])
        with self.assertRaises(RuntimeError) as ctx:
            obj.load_javascript_contents()

        self._assert_secret_not_shown(ctx.exception, "FAKE_REVIEW_KEY")
        self.assertIn("https://assets.invalid/script.js", str(ctx.exception))

    @patch(
        "http.client.HTTPSConnection.connect",
        side_effect=OSError("TEST: network blocked"),
    )
    def test_display_javascript_connect_error_hides_query_credentials(
        self, mock_connect
    ):
        url = "https://user:secret@assets.invalid/api?v=2.0&ak=FAKE_REVIEW_KEY"
        obj = Javascript(lib=[url])
        with self.assertRaises(RuntimeError) as ctx:
            obj.load_javascript_contents()

        mock_connect.assert_called_once()
        self._assert_secret_not_shown(ctx.exception, "FAKE_REVIEW_KEY")
        self._assert_secret_not_shown(ctx.exception, "secret")
        message = str(ctx.exception)
        self.assertIn("https://assets.invalid/api", message)
        self.assertIn("OSError", message)
