#!/usr/bin/env python3
"""Add one local MCP server to the Claude Desktop config, safely.

The Claude Desktop config file also holds the app's own settings, so editing
it by hand is easy to get wrong. This script:

- finds the config file for macOS, Windows or Linux (or takes --config),
- makes a timestamped backup next to it before changing anything,
- adds a single entry under "mcpServers" and leaves every other key alone,
- refuses to overwrite an entry that already exists,
- refuses to touch a file that is not valid JSON.

Quit Claude Desktop before running it, then open it again afterwards.

Examples:

    # The read-only Garmin community server, as described in references/devices.md
    python3 add_mcp_server.py --preset garmin-readonly

    # Any other local server. Everything after "--" is passed to the command.
    python3 add_mcp_server.py --name myserver --command npx \\
        --env SOME_SETTING=value -- -y some-package

    # See what would change without writing anything
    python3 add_mcp_server.py --preset garmin-readonly --dry-run

Never put passwords, API keys or tokens on the command line: they end up in
your shell history and in the config file. Servers that need a login should
sign in through their own tool first (see references/devices.md).

Standard library only. Exit codes: 0 added (or dry run), 1 refused, 2 bad usage.
"""

import argparse
import datetime
import json
import os
import platform
import shutil
import sys
import tempfile

GARMIN_MCP_COMMIT = "8358db9d56a519317652468096f88cf0877d0988"

GARMIN_READONLY_TOOLS = [
    "get_activities",
    "get_activities_by_date",
    "get_activity",
    "get_activity_splits",
    "get_body_battery",
    "get_daily_steps",
    "get_heart_rates_summary",
    "get_hrv_data",
    "get_sleep_data",
    "get_sleep_summary",
    "get_stats",
    "get_stress_summary",
    "get_training_readiness",
    "get_training_status",
    "get_user_summary",
    "get_unit_system",
    "get_heart_rate_zones",
]

PRESETS = {
    "garmin-readonly": {
        "name": "garmin",
        "entry": {
            "command": "uvx",
            "args": [
                "--python",
                "3.12",
                "--from",
                "git+https://github.com/Taxuspt/garmin_mcp@" + GARMIN_MCP_COMMIT,
                "garmin-mcp",
            ],
            "env": {"GARMIN_ENABLED_TOOLS": ",".join(GARMIN_READONLY_TOOLS)},
        },
    },
}

SECRET_HINTS = ("PASSWORD", "SECRET", "TOKEN", "API_KEY", "APIKEY")


def default_config_path(system=None, environ=None, home=None):
    """Return the Claude Desktop config path for this operating system."""
    system = system or platform.system()
    environ = os.environ if environ is None else environ
    home = home or os.path.expanduser("~")
    if system == "Darwin":
        return os.path.join(
            home, "Library", "Application Support", "Claude", "claude_desktop_config.json"
        )
    if system == "Windows":
        appdata = environ.get("APPDATA") or os.path.join(home, "AppData", "Roaming")
        return os.path.join(appdata, "Claude", "claude_desktop_config.json")
    config_home = environ.get("XDG_CONFIG_HOME") or os.path.join(home, ".config")
    return os.path.join(config_home, "Claude", "claude_desktop_config.json")


class Refused(Exception):
    """The script will not make this change."""


def load_config(path):
    if not os.path.exists(path):
        return {}, False
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if not text.strip():
        return {}, True
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise Refused(
            "The config file is not valid JSON (line %d), so it was not changed. "
            "Fix or restore it first." % exc.lineno
        )
    if not isinstance(data, dict):
        raise Refused("The config file does not hold a JSON object, so it was not changed.")
    return data, True


def add_server(config, name, entry):
    """Return a new config with the server added. Raises Refused on conflict."""
    servers = config.get("mcpServers", {})
    if not isinstance(servers, dict):
        raise Refused('"mcpServers" in the config is not an object, so it was not changed.')
    if name in servers:
        raise Refused(
            'A server called "%s" is already in the config. Nothing was changed. '
            "Remove it first, or pick another --name." % name
        )
    new_config = dict(config)
    new_servers = dict(servers)
    new_servers[name] = entry
    new_config["mcpServers"] = new_servers
    return new_config


def backup_path_for(path, now=None):
    now = now or datetime.datetime.now()
    return "%s.backup-%s" % (path, now.strftime("%Y%m%d-%H%M%S"))


def write_config(path, config, existed, now=None):
    """Back up the old file (if any), then write the new one atomically."""
    backup = None
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    if existed:
        backup = backup_path_for(path, now)
        n = 1
        while os.path.exists(backup):
            backup = "%s-%d" % (backup_path_for(path, now), n)
            n += 1
        shutil.copy2(path, backup)
    fd, tmp = tempfile.mkstemp(dir=folder or ".", prefix=".claude_config_", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
            f.write("\n")
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
    return backup


def parse_env(pairs):
    env = {}
    for pair in pairs:
        if "=" not in pair:
            raise ValueError("--env needs KEY=VALUE, got %r" % pair)
        key, value = pair.split("=", 1)
        if not key:
            raise ValueError("--env needs a key before '=', got %r" % pair)
        if any(hint in key.upper() for hint in SECRET_HINTS):
            raise ValueError(
                "%s looks like a password or key. Do not put secrets in the config; "
                "sign in with the server's own login tool instead." % key
            )
        env[key] = value
    return env


def build_parser():
    p = argparse.ArgumentParser(
        description="Add one local MCP server to the Claude Desktop config, with a backup."
    )
    p.add_argument("--preset", choices=sorted(PRESETS), help="A ready-made server entry")
    p.add_argument("--name", help="Server name (required without --preset)")
    p.add_argument("--command", help="Program to run, e.g. uvx or npx")
    p.add_argument("--arg", action="append", default=[],
                   help="One argument; repeat for more. For arguments that start "
                        "with '-', put them after '--' instead")
    p.add_argument("--env", action="append", default=[], help="KEY=VALUE; repeat for more")
    p.add_argument("--config", help="Config file path (default: this OS's Claude Desktop path)")
    p.add_argument("--dry-run", action="store_true", help="Show the change, write nothing")
    return p


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    extra = []
    if "--" in argv:
        cut = argv.index("--")
        argv, extra = argv[:cut], argv[cut + 1:]
    args = build_parser().parse_args(argv)
    args.arg = list(args.arg) + extra

    if args.preset:
        if args.command or args.arg or args.env:
            print("Use either --preset or --command/--arg/--env, not both.", file=sys.stderr)
            return 2
        preset = PRESETS[args.preset]
        name = args.name or preset["name"]
        entry = json.loads(json.dumps(preset["entry"]))
    else:
        if not args.name or not args.command:
            print("Give --preset, or both --name and --command.", file=sys.stderr)
            return 2
        name = args.name
        try:
            env = parse_env(args.env)
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        entry = {"command": args.command, "args": list(args.arg)}
        if env:
            entry["env"] = env

    path = args.config or default_config_path()

    try:
        config, existed = load_config(path)
        new_config = add_server(config, name, entry)
    except Refused as exc:
        print(str(exc), file=sys.stderr)
        return 1

    if args.dry_run:
        print("Dry run. This entry would be added to %s:" % path)
        print(json.dumps({name: entry}, indent=2))
        return 0

    backup = write_config(path, new_config, existed)
    print('Added "%s" to %s' % (name, path))
    if backup:
        print("Backup of the old file: %s" % backup)
        print("To undo, copy the backup back over the config file.")
    print("Servers now: %s" % ", ".join(new_config["mcpServers"]))
    print("Now open Claude Desktop again and check the tools menu.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
