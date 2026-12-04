"""Tests for the command line and the MCP wiring.

The CLI has one job a client depends on: the bare command must serve, because
an MCP client launches `protonlite-mcp` with no arguments. The wiring test
asserts every tool reaches the server, which is the piece `tools.py`'s own
tests cannot see.
"""

from __future__ import annotations

import asyncio
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout

from protonlite_mcp import cli, server

EXPECTED_TOOLS = {
    "list_messages",
    "read_message",
    "search_messages",
    "send_message",
    "email_policy_status",
    "email_allow",
    "set_send_confirmation",
    "calendar",
    "contacts",
    "drive_list",
    "drive_download",
    "drive_upload",
    "drive_mkdir",
    "drive_move",
    "drive_rename",
    "drive_trash",
    "drive_share_link",
    "drive_unshare_link",
}


class ServerWiringTests(unittest.TestCase):
    def test_every_tool_is_registered(self):
        names = {t.name for t in asyncio.run(server.mcp.list_tools())}
        self.assertEqual(names, EXPECTED_TOOLS)

    def test_tools_describe_themselves(self):
        for tool in asyncio.run(server.mcp.list_tools()):
            self.assertTrue((tool.description or "").strip(), f"{tool.name} has no description")


class CliTests(unittest.TestCase):
    def setUp(self):
        # Point the policy at a throwaway file so the tests never touch the
        # policy of whoever runs them.
        fd, self.path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        os.remove(self.path)
        self._saved = os.environ.get("PROTONLITE_MCP_POLICY")
        os.environ["PROTONLITE_MCP_POLICY"] = self.path
        self.served = 0

        def _fake_serve():
            self.served += 1

        self._real_serve = server.main
        server.main = _fake_serve

    def tearDown(self):
        server.main = self._real_serve
        if self._saved is None:
            os.environ.pop("PROTONLITE_MCP_POLICY", None)
        else:
            os.environ["PROTONLITE_MCP_POLICY"] = self._saved
        if os.path.exists(self.path):
            os.remove(self.path)

    def test_no_arguments_serves(self):
        self.assertEqual(cli.main([]), 0)
        self.assertEqual(self.served, 1)

    def test_serve_command_serves(self):
        self.assertEqual(cli.main(["serve"]), 0)
        self.assertEqual(self.served, 1)

    def test_policy_show_prints_the_status(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(cli.main(["policy", "show"]), 0)
        self.assertIn("Recipient allowlist", out.getvalue())
        self.assertEqual(self.served, 0)

    def test_policy_ceiling_sets_and_clears(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(cli.main(["policy", "ceiling", "*@company.com"]), 0)
        self.assertIn("Hard ceiling set from the CLI", out.getvalue())

        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(cli.main(["policy", "ceiling", "--clear"]), 0)
        self.assertNotIn("Hard ceiling set from the CLI", out.getvalue())

    def test_policy_ceiling_without_addresses_is_an_error(self):
        self.assertEqual(cli.main(["policy", "ceiling"]), 1)

    def test_policy_require_confirm_turns_the_hard_rule_on_and_off(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(cli.main(["policy", "require-confirm", "on"]), 0)
        self.assertIn("ENFORCED from the CLI", out.getvalue())

        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(cli.main(["policy", "require-confirm", "off"]), 0)
        self.assertNotIn("ENFORCED", out.getvalue())

    def test_policy_allow_restricts_recipients(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(cli.main(["policy", "allow", "friend@example.com"]), 0)
        self.assertIn("restricted to: friend@example.com", out.getvalue())


if __name__ == "__main__":
    unittest.main()
