# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

ipdisp is a cross-platform IP address query CLI tool written in Python. It provides commands to look up local IP, public IP, DNS status, network connectivity, and domain resolution.

## Commands

```bash
# Install dependencies
pip install -e .

# Run as installed CLI (after pip install)
ipdisp local
ipdisp public
ipdisp dns
ipdisp connect
ipdisp resolve github.com
ipdisp all

# With JSON output
ipdisp local --json
```

## Architecture

- **`ipdisp/__main__.py`** - Main CLI logic containing all commands and entry point
- **`ipdisp_cli.py`** - Quick entry point wrapper
- **`pyproject.toml`** - Package configuration (defines `ipdisp` command)

The CLI uses argparse with subcommands. Each command is implemented as a function (`cmd_local`, `cmd_public`, etc.) that handles the logic and output formatting.

## Key Functions

| Function | Purpose |
|----------|---------|
| `get_local_ip()` | Get local IPv4/IPv6 via socket connection |
| `get_public_ip()` | Fetch public IP from external APIs (DNS/API) |
| `check_dns()` | Test DNS server availability (parallel) |
| `check_connectivity()` | Verify network connectivity to common sites (parallel) |
| `resolve_domain()` | DNS domain resolution |

## Dependencies

- Python 3.8+
- requests >= 2.28.0