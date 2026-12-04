"""Command line for the Proton MCP server: ``protonlite-mcp [command]``.

With no command it speaks MCP over stdio, which is what an MCP client launches,
so ``protonlite-mcp`` and ``uvx protonlite-mcp`` are enough to run the server.

The ``policy`` commands are the other half: they write the parts of the send
policy that no tool can change, so they are meant for a person at a terminal.
The agent-facing half of the same policy lives in the ``email_policy_status``,
``email_allow`` and ``set_send_confirmation`` tools.
"""

from __future__ import annotations

import argparse
import sys


def _cmd_serve(_args: argparse.Namespace | None = None) -> int:
    # The mcp SDK is imported here rather than at module level so `policy`
    # keeps working if the SDK is missing or broken.
    from .server import main as serve

    serve()
    return 0


def _print_policy() -> int:
    # Print the same status text the agent sees from email_policy_status, so a
    # person and the model never read two different descriptions of the policy.
    from . import tools

    print(tools.email_policy_status())
    return 0


def _cmd_policy_show(_args: argparse.Namespace) -> int:
    return _print_policy()


def _cmd_policy_allow(args: argparse.Namespace) -> int:
    from . import policy

    policy.set_allowed(args.recipients)
    return _print_policy()


def _cmd_policy_ceiling(args: argparse.Namespace) -> int:
    from . import policy

    if args.clear:
        policy.set_locked(ceiling=None)
    elif args.recipients:
        policy.set_locked(ceiling=args.recipients)
    else:
        print("give one or more addresses/globs, or --clear to remove the ceiling", file=sys.stderr)
        return 1
    return _print_policy()


def _cmd_policy_require_confirm(args: argparse.Namespace) -> int:
    from . import policy

    policy.set_locked(require_confirmation=(args.state == "on"))
    return _print_policy()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="protonlite-mcp",
        description="Run the Proton MCP server over stdio, or manage its send policy.",
    )
    sub = parser.add_subparsers(dest="command")

    serve = sub.add_parser("serve", help="speak MCP over stdio (the default with no command)")
    serve.set_defaults(func=_cmd_serve)

    policy_p = sub.add_parser("policy", help="manage the send policy (allowlist and confirmation)")
    psub = policy_p.add_subparsers(dest="policy_command", required=True)

    p_show = psub.add_parser("show", help="print the current send policy")
    p_show.set_defaults(func=_cmd_policy_show)

    p_allow = psub.add_parser(
        "allow",
        help="set the recipient allowlist (addresses or globs; '*' opens it, none blocks all)",
    )
    p_allow.add_argument("recipients", nargs="*", help="addresses or globs; omit to block all sends")
    p_allow.set_defaults(func=_cmd_policy_allow)

    p_ceiling = psub.add_parser(
        "ceiling",
        help="set a HARD recipient ceiling the agent cannot loosen (--clear removes it)",
    )
    p_ceiling.add_argument("recipients", nargs="*", help="addresses or globs the agent may never exceed")
    p_ceiling.add_argument("--clear", action="store_true", help="remove the hard ceiling")
    p_ceiling.set_defaults(func=_cmd_policy_ceiling)

    p_rc = psub.add_parser(
        "require-confirm",
        help="on: the agent can no longer send (a person sends with `protonlite send`); off: lift it",
    )
    p_rc.add_argument("state", choices=["on", "off"])
    p_rc.set_defaults(func=_cmd_policy_require_confirm)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    # An MCP client starts the bare command and expects stdio, so no arguments
    # means serve. Anything else goes through the parser, which keeps --help.
    if not args:
        return _cmd_serve()
    parsed = build_parser().parse_args(args)
    if not hasattr(parsed, "func"):
        return _cmd_serve()
    try:
        return int(parsed.func(parsed))
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
