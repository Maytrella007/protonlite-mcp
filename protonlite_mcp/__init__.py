"""An MCP server that exposes a Proton account (Mail, Calendar, Contacts, Drive)
to any MCP client, built on the `protonlite <https://pypi.org/project/protonlite/>`_
library.

Install with ``pip install protonlite-mcp``; the library comes along as a
dependency. Sign in once with ``protonlite login``, then point the client at
``protonlite-mcp``.
"""

__version__ = "0.2.0"

__all__ = ["__version__"]
