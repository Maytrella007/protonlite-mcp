# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres
to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-12-04

First release as its own package. The server was the `[mcp]` extra of
[protonlite](https://github.com/Maytrella007/protonlite) up to that project's 0.1.3; it
now installs with `pip install protonlite-mcp` (or runs with `uvx protonlite-mcp`) and
versions on its own. The version number continues protonlite's, so nothing looks like a
step backwards.

### Added
- `protonlite-mcp`, one command for both halves: with no arguments it speaks MCP over
  stdio, the way a client launches it, and `protonlite-mcp policy ...` manages the send
  policy a person sets out of band (`show`, `allow`, `ceiling`, `require-confirm`). The
  policy commands used to live in the library's CLI as `protonlite policy ...`, which keeps
  working as an alias.
- Tests for the command line and for the MCP wiring, including an end-to-end case in which
  a real MCP client spawns the installed command and lists its tools over stdio.

### Changed
- The policy messages and the status output now name `protonlite-mcp policy ...` as the
  command to run, since that is where those commands now live.
- The server reads the same policy file and env vars as before
  (`~/.config/protonlite/mcp_policy.json`, `PROTONLITE_MCP_POLICY`,
  `PROTON_ALLOWED_RECIPIENTS`, `PROTON_REQUIRE_SEND_CONFIRMATION`), so an existing setup
  keeps its policy.

### Fixed
- Replaced `datetime.utcfromtimestamp`, deprecated since Python 3.12, with timezone-aware
  calls. Message and event timestamps are unchanged.

### Requires
- `protonlite>=0.2`, the first library release that no longer bundles a copy of this
  package.
