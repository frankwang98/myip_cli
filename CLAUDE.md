# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

MyIP CLI is a cross-platform IP address query tool written in Python. It provides commands to look up local IP, public IP, IP geolocation info, DNS status, network connectivity, and domain resolution.

## Commands

```bash
# Install dependencies
pip install -e .

# Run directly
python myip_cli.py

# Run as installed CLI (after pip install)
myip local
myip public
myip info
myip info 8.8.8.8
myip dns
myip connect
myip resolve github.com
myip all

# With JSON output
myip local --json
```

## Architecture

- **`myip_cli.py`** - Main CLI logic containing all commands and functions
- **`myip/__main__.py`** - Entry point wrapper that calls main() from myip_cli.py
- **`pyproject.toml`** / **`setup.py`** - Package configuration

The CLI uses argparse with subcommands. Each command is implemented as a function (`cmd_local`, `cmd_public`, etc.) that handles the logic and output formatting.

## Key Functions

| Function | Purpose |
|----------|---------|
| `get_local_ip()` | Get local IPv4/IPv6 via socket connection |
| `get_public_ip()` | Fetch public IP from external APIs |
| `query_ip_info()` | Get geolocation info from ipapi.co |
| `check_dns()` | Test DNS server availability |
| `check_connectivity()` | Verify network connectivity to common sites |
| `resolve_domain()` | DNS domain resolution |

## Dependencies

- Python 3.8+
- requests >= 2.28.0