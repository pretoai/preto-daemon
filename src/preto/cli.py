"""Preto daemon CLI — argparse-based command interface.

Commands:
  init           Interactive setup wizard
  start          Start daemon (installs auto-start on macOS/Linux)
  stop           Stop background daemon
  status         Show daemon status, API health, and last sync
  sync           Force-sync all tool logs immediately
  login          Authenticate with the preto API
  logout         Remove stored credentials
  doctor         Run self-diagnostics
  daemon-run     Run daemon in foreground (used internally by auto-start)
  config get [key]        Print config value
  config set <key> <val>  Set a config value
  uninstall      Remove daemon and all config/state files
"""

from __future__ import annotations

import argparse
import getpass
import logging
import os
import sys
from pathlib import Path

from preto import __version__
from preto.config import Config


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    if not hasattr(args, "func"):
        parser.print_help()
        sys.exit(0)

    # Configure logging
    level = logging.DEBUG if getattr(args, "verbose", False) else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )

    # Allow caller to override the API base URL without touching config on disk.
    # Setting the env var here means Config.api_url picks it up in every command.
    if getattr(args, "api_url", None):
        os.environ["PRETO_API_URL"] = args.api_url

    args.func(args)


# ---------------------------------------------------------------------------
# Parser construction
# ---------------------------------------------------------------------------


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="preto",
        description="Preto — AI coding tool telemetry daemon",
    )
    p.add_argument("--version", action="version", version=f"preto {__version__}")
    p.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    p.add_argument("--api-url", metavar="URL", help="Override API base URL (e.g. http://localhost:8000/api/v1)")

    sub = p.add_subparsers(dest="command")

    sub.add_parser("init", help="Interactive setup wizard")
    sub.add_parser("start", help="Start daemon (installs auto-start on macOS/Linux)")
    sub.add_parser("stop", help="Stop background daemon")
    sub.add_parser("status", help="Show daemon status, API health, and last sync")
    sub.add_parser("sync", help="Force-sync all tool logs now")
    sub.add_parser("login", help="Authenticate with the preto API")
    sub.add_parser("logout", help="Remove stored credentials")
    sub.add_parser("doctor", help="Run self-diagnostics")
    sub.add_parser("daemon-run", help="Run daemon in foreground (internal)")

    uninstall = sub.add_parser("uninstall", help="Remove daemon and all data")
    uninstall.add_argument("--yes", action="store_true", help="Skip confirmation")

    config_cmd = sub.add_parser("config", help="Read or write config values")
    config_sub = config_cmd.add_subparsers(dest="config_action")
    cfg_get = config_sub.add_parser("get", help="Get a config value")
    cfg_get.add_argument("key", nargs="?", help="Dotted key (e.g. tools.claude_code.enabled)")
    cfg_set = config_sub.add_parser("set", help="Set a config value")
    cfg_set.add_argument("key", help="Dotted key")
    cfg_set.add_argument("value", help="New value")

    # Bind handlers
    for name, fn in [
        ("init", cmd_init),
        ("start", cmd_start),
        ("stop", cmd_stop),
        ("status", cmd_status),
        ("sync", cmd_sync),
        ("login", cmd_login),
        ("logout", cmd_logout),
        ("doctor", cmd_doctor),
        ("daemon-run", cmd_daemon_run),
        ("uninstall", cmd_uninstall),
        ("config", cmd_config),
    ]:
        action = sub.choices.get(name)
        if action:
            action.set_defaults(func=fn)

    return p


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------


def cmd_init(args: argparse.Namespace) -> None:
    """Interactive setup wizard."""
    from preto.sync import PretoClient

    print(f"Preto daemon {__version__} — setup wizard\n")

    config = Config()

    if config.is_configured():
        print(f"  Already configured (api_key: ...{config.api_key[-8:]})")
        redo = input("  Re-configure? [y/N] ").strip().lower()
        if redo != "y":
            print("Keeping existing configuration.")
            return

    print("  Get your API key at https://app.preto.ai/settings/api-keys\n")
    api_key = input("  Paste your API key (pk_live_...): ").strip()
    if not api_key.startswith("pk_live_") and not api_key.startswith("pk_test_"):
        print("  Warning: key doesn't look like a preto API key — saving anyway.")

    config.set("api_key", api_key)

    # Validate key against the API before proceeding
    print("  Validating API key...")
    client = PretoClient(config)
    ok, msg = client.auth_check()
    client.close()
    if not ok:
        print(f"  Error: {msg}")
        print("  Check your API key and try again.")
        sys.exit(1)
    print(f"  Authenticated as {msg}")

    print("\n  Which AI coding tools do you use?")
    for tool, label in [("claude_code", "Claude Code"), ("codex", "Codex CLI (experimental)")]:
        ans = input(f"    Enable {label}? [Y/n] ").strip().lower()
        config.set(f"tools.{tool}.enabled", ans != "n")

    print("\n  Retroactive import: scanning existing logs for the last 7 days...")
    _retroactive_import(config)

    print("\nSetup complete! Run `preto start` to begin.")


def _retroactive_import(config: Config) -> None:
    """Scan existing log files and upload historical events."""
    from preto.parsers.claude_code import ClaudeCodeParser
    from preto.sync import PretoClient, SyncState

    client = PretoClient(config)
    if not client.health_check():
        print("  Warning: API unreachable — skipping retroactive import.")
        return

    sync_state = SyncState()

    if config.tool_enabled("claude_code"):
        log_path = config.tool_log_path("claude_code")
        if log_path and log_path.exists():
            parser = ClaudeCodeParser(
                log_root=log_path,
                plan_type=config.tool_plan("claude_code"),
                billing_mode=config.tool_billing_mode("claude_code"),
            )
            files = parser.log_paths()
            print(f"  Found {len(files)} Claude Code session files")
            total = 0
            for path in files:
                events = []
                offset = sync_state.get_offset(path)
                for ev, new_offset in parser.parse_file(path, start_offset=offset):
                    if ev is not None:
                        events.append(ev)
                    offset = new_offset
                if events:
                    accepted, _ = client.send_events(events, "claude_code")
                    sync_state.set_offset(path, offset)
                    total += accepted
            print(f"  Imported {total} Claude Code events")

    client.close()


def cmd_start(args: argparse.Namespace) -> None:
    """Start daemon and install platform auto-start (LaunchAgent on macOS, systemd on Linux)."""
    import sys as _sys
    from preto import platform as pl

    config = Config()
    if not config.is_configured():
        print("Not configured. Run `preto init` first.")
        sys.exit(1)

    if pl.is_running():
        print("Daemon is already running.")
        return

    # Use platform auto-start mechanism where available so daemon survives reboots.
    # Falls back to a plain background process on unsupported platforms.
    if _sys.platform == "darwin" or _sys.platform.startswith("linux"):
        msg = pl.install_autostart()
    else:
        msg = pl.start_background()
    print(msg)


def cmd_stop(args: argparse.Namespace) -> None:
    """Stop background daemon."""
    from preto import platform as pl

    msg = pl.stop_background()
    print(msg)


def cmd_status(args: argparse.Namespace) -> None:
    """Print daemon status, API health, and last sync info."""
    from pathlib import Path
    from preto import platform as pl
    from preto.sync import PretoClient, SyncState

    config = Config()
    running = pl.is_running()
    configured = config.is_configured()

    print(f"Preto daemon {__version__}")
    print(f"  Process:    {'running' if running else 'stopped'}")
    print(f"  Configured: {'yes' if configured else 'no — run preto init'}")

    if configured:
        client = PretoClient(config)
        ok, msg = client.auth_check()
        client.close()
        print(f"  API:        {'ok (' + msg + ')' if ok else 'error — ' + msg}")
    else:
        print(f"  API:        not checked")

    # Last sync times from sync state
    sync_state = SyncState()
    last_times = {
        Path(k).name: v.get("last_sync_time", "never")
        for k, v in sync_state._state.items()
        if isinstance(v, dict)
    }
    if last_times:
        print()
        print("  Last sync:")
        for name, t in sorted(last_times.items()):
            print(f"    {name}: {t}")

    print()
    print("  Tools:")
    for tool, label in [("claude_code", "Claude Code"), ("codex", "Codex (experimental)")]:
        enabled = config.tool_enabled(tool)
        if enabled:
            log_path = config.tool_log_path(tool)
            path_ok = bool(log_path and log_path.exists())
            print(f"    {label}: enabled — log path {'found' if path_ok else 'NOT FOUND: ' + str(log_path)}")
        else:
            print(f"    {label}: disabled")


def cmd_sync(args: argparse.Namespace) -> None:
    """Force-sync all tool logs immediately."""
    from preto.config import Config
    from preto.daemon import Daemon

    config = Config()
    if not config.is_configured():
        print("Not configured. Run `preto init` first.")
        sys.exit(1)

    d = Daemon(config)
    counts = d.sync_now()
    print(f"Sync complete — accepted: {counts['accepted']}, rejected: {counts['rejected']}")


def cmd_login(args: argparse.Namespace) -> None:
    """Authenticate with the preto API."""
    print("Preto login — paste your API key from https://app.preto.ai/settings/api-keys")
    api_key = getpass.getpass("API key: ").strip()
    config = Config()
    config.set("api_key", api_key)
    print("API key saved.")


def cmd_logout(args: argparse.Namespace) -> None:
    """Remove stored API key."""
    config = Config()
    config.set("api_key", "")
    print("API key removed.")


def cmd_daemon_run(args: argparse.Namespace) -> None:
    """Run the daemon in the foreground (called by LaunchAgent / systemd)."""
    from preto.config import Config
    from preto.daemon import Daemon

    config = Config()
    if not config.is_configured():
        print("Not configured. Run `preto init` first.", file=sys.stderr)
        sys.exit(1)

    d = Daemon(config)
    d.start()


def cmd_uninstall(args: argparse.Namespace) -> None:
    """Remove daemon, auto-start config, and all preto data."""
    from preto import platform as pl
    import shutil

    if not getattr(args, "yes", False):
        confirm = input("Remove all preto data (~/.preto/)? [y/N] ").strip().lower()
        if confirm != "y":
            print("Aborted.")
            return

    pl.stop_background()
    pl.uninstall_autostart()

    preto_dir = Path.home() / ".preto"
    if preto_dir.exists():
        shutil.rmtree(preto_dir)
        print(f"Removed {preto_dir}")

    print("Preto uninstalled.")


def cmd_doctor(args: argparse.Namespace) -> None:
    """Run self-diagnostics and print a health report."""
    from preto import platform as pl
    from preto.sync import PretoClient

    checks: list[tuple[bool, str]] = []

    # Python version
    v = sys.version_info
    py_ok = v >= (3, 10)
    checks.append((py_ok, f"Python {v.major}.{v.minor}.{v.micro} — {'ok' if py_ok else 'need 3.10+'}"))

    # Config file
    config = Config()
    cfg_exists = config._path.exists()
    checks.append((cfg_exists, f"Config file {config._path} — {'found' if cfg_exists else 'missing, run preto init'}"))

    # API key set
    has_key = bool(config.api_key)
    checks.append((has_key, f"API key — {'set' if has_key else 'missing, run preto init'}"))

    # API key valid
    if has_key:
        client = PretoClient(config)
        auth_ok, auth_msg = client.auth_check()
        client.close()
        checks.append((auth_ok, f"API auth — {auth_msg}"))
    else:
        checks.append((False, "API auth — skipped (no API key)"))

    # Tool log paths for enabled tools
    for tool, label in [("claude_code", "Claude Code"), ("codex", "Codex")]:
        if config.tool_enabled(tool):
            log_path = config.tool_log_path(tool)
            path_ok = bool(log_path and log_path.exists())
            checks.append((path_ok, f"{label} log path {log_path} — {'found' if path_ok else 'not found'}"))

    # Daemon process
    running = pl.is_running()
    checks.append((running, f"Daemon process — {'running' if running else 'stopped, run preto start'}"))

    print(f"Preto daemon {__version__} — diagnostics\n")
    all_ok = True
    for ok, msg in checks:
        icon = "✓" if ok else "✗"
        print(f"  [{icon}] {msg}")
        if not ok:
            all_ok = False

    print()
    if all_ok:
        print("  All checks passed.")
    else:
        print("  Some checks failed — see above.")


def cmd_config(args: argparse.Namespace) -> None:
    """Get or set config values."""
    config = Config()
    action = getattr(args, "config_action", None)

    if action == "get":
        key = getattr(args, "key", None)
        if key:
            print(config.get(key))
        else:
            import yaml
            import io
            buf = io.StringIO()
            yaml.safe_dump(config._data, buf, default_flow_style=False)
            print(buf.getvalue())

    elif action == "set":
        key = args.key
        value = args.value
        # Attempt type coercion
        if value.lower() == "true":
            value = True
        elif value.lower() == "false":
            value = False
        else:
            try:
                value = int(value)
            except ValueError:
                try:
                    value = float(value)
                except ValueError:
                    pass
        config.set(key, value)
        print(f"Set {key} = {value!r}")
    else:
        print("Usage: preto config get [key] | preto config set <key> <value>")
