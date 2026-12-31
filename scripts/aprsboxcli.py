#!/usr/bin/env python3
"""Local, read-only APRSBox console. Kept independent of the web runtime."""
import argparse
from contextlib import closing
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

HELP = '''Commands:
  /help, ?              Show this help
  /ps                   Show service status
  /msg [N], lm [N]      List recent messages (default 20, maximum 200)
  /msg r ID, r ID, rID  Read a message by its database ID
  /stations, ls         List recent heard stations
  /packets, lp          List recent received packets
  /quit, /exit, q       Exit'''


def clean(value):
    # Data received over the air must not control the terminal.
    return ''.join(c if c.isprintable() else ' ' for c in str(value if value is not None else ''))


def connect(path):
    uri = Path(path).expanduser().absolute().as_uri() + '?mode=ro'
    db = sqlite3.connect(uri, uri=True, timeout=5)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA query_only=ON')
    return db


def service_status():
    services = ('aprsbox-core', 'aprsbox-web', 'aprsbox-http-redirect')
    if Path('/run/systemd/system').is_dir() and shutil.which('systemctl'):
        for name in services:
            try:
                result = subprocess.run(['systemctl', 'show', name + '.service', '--property=LoadState', '--property=ActiveState', '--property=SubState'], capture_output=True, text=True, timeout=5, check=False)
                values = dict(line.split('=', 1) for line in result.stdout.splitlines() if '=' in line)
                if result.returncode or not all(k in values for k in ('LoadState', 'ActiveState', 'SubState')):
                    print(f'{name}: status unavailable')
                else:
                    print(f"{name}: {clean(values['LoadState'])} / {clean(values['ActiveState'])} / {clean(values['SubState'])}")
            except (OSError, subprocess.TimeoutExpired):
                print(f'{name}: status unavailable')
    elif Path('/run/openrc').is_dir() and shutil.which('rc-service'):
        for name in services:
            try:
                result = subprocess.run(['rc-service', name, 'status'], capture_output=True, text=True, timeout=5, check=False)
                # Preserve the manager's own diagnosis; an error code alone is ambiguous.
                output = clean(result.stdout.strip() or result.stderr.strip())
                print(f'{name}: {output or "status unavailable"}')
            except (OSError, subprocess.TimeoutExpired):
                print(f'{name}: status unavailable')
    else:
        print('Service status unavailable: no supported running service manager detected.')
    print('Connection and individual process status are not available in this console.')


def show_rows(rows, fields):
    if not rows:
        print('No results.')
        return
    for row in rows:
        print(' | '.join(f'{label}: {clean(row[key])}' for key, label in fields))


def dispatch(command, path):
    words = command.strip().split()
    if not words:
        return True
    cmd = words[0].lower()
    if cmd in ('q', '/quit', '/exit') and len(words) == 1:
        return False
    if cmd in ('?', '/help') and len(words) == 1:
        print(HELP)
        return True
    if cmd == '/ps' and len(words) == 1:
        service_status()
        return True
    compact = re.fullmatch(r'r([0-9]+)', cmd)
    if compact and len(words) == 1:
        words = ['r', compact.group(1)]
        cmd = 'r'
    if cmd == '/msg' and len(words) > 1 and words[1].lower() == 'r':
        words = ['r'] + words[2:]
        cmd = 'r'
    if cmd == 'r':
        if len(words) != 2 or not words[1].isascii() or not words[1].isdigit() or len(words[1]) > 19 or not 0 < int(words[1]) <= 9223372036854775807:
            print('Usage: r ID (ID must be a positive message ID).')
            return True
        query = 'SELECT id, created_at, direction, sender, addressee, status, path, message_text FROM aprs_messages WHERE id = ?'
        params = (int(words[1]),)
        fields = [('id', 'ID'), ('created_at', 'Time'), ('direction', 'Direction'), ('sender', 'From'), ('addressee', 'To'), ('status', 'Status'), ('path', 'Path'), ('message_text', 'Text')]
    elif cmd in ('/msg', 'lm'):
        if len(words) > 2 or (len(words) == 2 and (not words[1].isascii() or not words[1].isdigit() or len(words[1]) > 3 or not 1 <= int(words[1]) <= 200)):
            print('Usage: /msg [N] (N must be between 1 and 200).')
            return True
        query = 'SELECT id, created_at, direction, sender, addressee, status, message_text FROM aprs_messages ORDER BY created_at DESC, id DESC LIMIT ?'
        params = (int(words[1]) if len(words) == 2 else 20,)
        fields = [('id', 'ID'), ('created_at', 'Time'), ('direction', 'Direction'), ('sender', 'From'), ('addressee', 'To'), ('status', 'Status'), ('message_text', 'Text')]
    elif cmd in ('/packets', 'lp') and len(words) == 1:
        query = "SELECT id, created_at, source, source_kind, line FROM traffic_frames WHERE format = 'TNC2' AND LOWER(COALESCE(direction, 'rx')) = 'rx' ORDER BY created_at DESC, id DESC LIMIT 20"
        params = ()
        fields = [('id', 'ID'), ('created_at', 'Time'), ('source', 'Interface'), ('source_kind', 'Source'), ('line', 'Packet')]
    elif cmd in ('/stations', 'ls') and len(words) == 1:
        query = 'SELECT station_key, last_heard_at, snapshot_json FROM map_station_state WHERE is_deleted = 0 AND last_heard_at IS NOT NULL AND snapshot_json IS NOT NULL ORDER BY last_heard_at DESC, station_key LIMIT 20'
        params = ()
        fields = None
    else:
        print('Unknown command or invalid arguments. Type /help for help.')
        return True
    try:
        with closing(connect(path)) as db:
            if fields is None:
                ready = db.execute('SELECT is_ready FROM map_station_state_meta WHERE id = 1').fetchone()
                if not ready or not ready['is_ready']:
                    print('Station snapshot is not available yet; the application must build it.')
                    return True
            rows = db.execute(query, params).fetchall()
            if fields is not None:
                show_rows(rows, fields)
            elif not rows:
                print('No results.')
            else:
                for row in rows:
                    try:
                        snapshot = json.loads(row['snapshot_json'])
                        if not isinstance(snapshot, dict):
                            raise ValueError('invalid snapshot')
                    except (ValueError, TypeError):
                        print(f"Station {clean(row['station_key'])}: snapshot unavailable")
                        continue
                    print(f"Station: {clean(row['station_key'])} | Heard: {clean(row['last_heard_at'])} | Source: {clean(snapshot.get('source_kind'))} | Interface: {clean(snapshot.get('source'))} | Path: {clean(snapshot.get('path'))}")
    except (sqlite3.Error, OSError, ValueError) as exc:
        print(f'Database unavailable or incompatible: {clean(exc)}')
    return True


def main():
    if not hasattr(os, 'geteuid') or os.geteuid() != 0:
        print('This console requires root privileges. Run it with sudo or doas.', file=sys.stderr)
        return 1
    parser = argparse.ArgumentParser(description='Local read-only APRSBox console')
    default_root = Path(__file__).absolute().parent if Path(__file__).name == 'aprsboxcli' else Path('/opt/aprsbox')
    default_db = default_root / 'data' / 'aprsbox.db'
    parser.add_argument('--db-path', default=os.environ.get('APRSBOX_DB_PATH', str(default_db)), help='SQLite database path (default: APRSBOX_DB_PATH or data/aprsbox.db under the installation root)')
    args = parser.parse_args()
    print('APRSBox read-only console. Type /help for commands.')
    print(f'Database: {clean(args.db_path)} (use --db-path if your service uses a different path)')
    try:
        with closing(connect(args.db_path)) as db:
            db.execute('SELECT name FROM sqlite_master LIMIT 1').fetchone()
    except (sqlite3.Error, OSError, ValueError) as exc:
        print(f'Database unavailable or incompatible: {clean(exc)}')
    while True:
        try:
            if not dispatch(input('aprsbox> '), args.db_path):
                break
        except (EOFError, KeyboardInterrupt):
            print('\nGoodbye.')
            break
    return 0


if __name__ == '__main__':
    sys.exit(main())
