"""One end-to-end check: a real MCP client launches the installed command and
lists the tools.

This is the path every MCP client takes -- spawn `protonlite-mcp` with no
arguments, speak JSON-RPC over stdio -- and nothing else in the suite covers
it, because the other tests import modules instead of starting a process. It
needs the console script on PATH, so it is skipped when the package is not
installed.
"""

from __future__ import annotations

import asyncio
import os
import shutil
import tempfile
import unittest

HAVE_SCRIPT = shutil.which("protonlite-mcp") is not None


async def _list_tools(env: dict[str, str]) -> list[str]:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    params = StdioServerParameters(command="protonlite-mcp", args=[], env=env)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            listed = await session.list_tools()
            return sorted(t.name for t in listed.tools)


@unittest.skipUnless(HAVE_SCRIPT, "protonlite-mcp is not installed on PATH")
class StdioTests(unittest.TestCase):
    def test_a_client_can_list_the_tools(self):
        from tests.test_cli import EXPECTED_TOOLS  # noqa: PLC0415

        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ)
            # No session is needed to list tools, and the policy file stays in
            # a throwaway directory so the run cannot touch a real one.
            env["PROTONLITE_MCP_POLICY"] = os.path.join(tmp, "policy.json")
            names = asyncio.run(_list_tools(env))
        self.assertEqual(set(names), EXPECTED_TOOLS)


if __name__ == "__main__":
    unittest.main()
