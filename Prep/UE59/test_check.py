"""Offline protocol fixtures. No sockets, no editor, no real project."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
import check_ue59 as probe


class ProbeTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name).resolve() / "JinCi.uproject"
        self.path.touch()
        self.info = {"engineVersion": "5.9.0-61469031+++UE5+Release-5.9",
                     "projectName": "JinCi", "projectFile": str(self.path)}
        self.tools = ["list_toolsets", "describe_toolsets", "describe_tools", "call_tool"]
        self.hello = {"serverInfo": {"name": "unreal-mcp"}, "protocolVersion": "2025-06-18",
                      "_meta": {probe.META: self.info}}
        self.sent = []

    def send(self, method, path, body, headers):
        self.assertEqual((method, path), ("POST", "/mcp"))
        call = json.loads(body)
        self.sent.append(call["method"])
        self.assertEqual(headers["Origin"], "http://127.0.0.1")
        if len(self.sent) > 1:
            self.assertEqual(headers["Mcp-Session-Id"], "fixture")
            self.assertEqual(headers["MCP-Protocol-Version"], "2025-06-18")

    def receive(self):
        reply = unittest.mock.Mock()
        reply.status = 202 if len(self.sent) == 2 else 200
        reply.getheader.return_value = "fixture"
        result = self.hello if len(self.sent) == 1 else {"tools": [{"name": t} for t in self.tools]}
        if len(self.sent) == 4:
            result = {"structuredContent": {"returnValue": "/Game/Maps/L_FishPond"}}
        reply.read.return_value = json.dumps({"jsonrpc": "2.0", "id": max(1, len(self.sent)-1),
                                             "result": result}).encode()
        return reply

    def probe(self, level=None):
        with patch("http.client.HTTPConnection") as http, redirect_stdout(StringIO()):
            http.return_value.request.side_effect = self.send
            http.return_value.getresponse.side_effect = self.receive
            return probe.check_editor(self.path, 8000, level)

    def test_discovery(self):
        self.assertEqual(self.probe(), 0)
        self.assertEqual(self.sent, ["initialize", "notifications/initialized", "tools/list"])

    def test_reject_another_checkout(self):
        self.info["projectFile"] = "/different/JinCi.uproject"
        self.assertRaises(ValueError, self.probe)
        self.assertEqual(self.sent, ["initialize"])

    def test_map(self):
        self.assertEqual(self.probe("/Game/Maps/L_FishPond"), 0)
        self.assertEqual(self.sent[-1], "tools/call")

    def test_wrong_map(self):
        self.assertRaises(ValueError, self.probe, "/Game/Maps/Other")

    def test_reject_58(self):
        self.info["engineVersion"] = "5.8.4"
        self.assertRaises(ValueError, self.probe)
        self.assertEqual(self.sent, ["initialize"])

    def test_reject_unknown_server(self):
        self.hello["serverInfo"]["name"] = "unrelated"
        self.assertRaises(ValueError, self.probe)
        self.assertEqual(self.sent, ["initialize"])

    def test_missing_tool(self):
        self.tools.remove("describe_tools")
        self.assertRaises(ValueError, self.probe)

    def test_reject_missing_identity(self):
        del self.hello["_meta"]
        self.assertRaises(KeyError, self.probe)


if __name__ == "__main__":
    unittest.main()
