import contextlib
import importlib.util
import io
import json
import os
import sqlite3
import tempfile
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('readonly_console', Path(__file__).resolve().parents[1] / 'scripts/aprsboxcli.py')
cli = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cli)


class ConsoleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'test.db'
        # Use the project's actual schema, without application initialization.
        from app.db import SCHEMA
        with sqlite3.connect(self.path) as db:
            db.executescript(SCHEMA)
            db.execute("INSERT INTO aprs_message_conversations (id,remote_callsign,created_at,updated_at) VALUES (1,'TEST','2026','2026')")
            db.execute("INSERT INTO aprs_messages (id,conversation_id,direction,sender,addressee,message_text,status,is_unread,created_at,updated_at) VALUES (45,1,'rx','TEST','ME','Hello','received',1,'2026','2026')")
            db.execute("INSERT INTO traffic_frames (source,source_kind,direction,format,line,length,created_at) VALUES ('radio','rf','rx','TNC2','TEST>APRS:hello',15,'2026')")
            db.execute("INSERT INTO traffic_frames (source,source_kind,direction,format,line,length,created_at) VALUES ('radio','rf','tx','TNC2-TX','TX ONLY',7,'2026')")
            db.execute("INSERT INTO map_station_state (station_key,snapshot_json,revision,last_heard_at,updated_at) VALUES (?,?,?,?,?)", ('TEST', json.dumps({'source_kind':'rf','path':'WIDE1-1','source':'radio'}),1,'2026','2026'))
            db.execute("UPDATE map_station_state_meta SET revision=1, is_ready=1 WHERE id=1")

    def run_command(self, command, path=None):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = cli.dispatch(command, path or self.path)
        return result, output.getvalue()

    def test_commands_and_no_writes(self):
        before = self.path.read_bytes()
        for command in ['/msg', 'lm 20', '/msg r 45', 'r 45', 'r45']:
            self.assertIn('Hello', self.run_command(command)[1])
        self.assertIn('WIDE1-1', self.run_command('ls')[1])
        packets = self.run_command('lp')[1]
        self.assertIn('TEST>APRS', packets)
        self.assertNotIn('TX ONLY', packets)
        self.assertEqual(before, self.path.read_bytes())
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute('SELECT is_unread FROM aprs_messages').fetchone()[0], 1)
        with cli.connect(self.path) as db:
            with self.assertRaises(sqlite3.OperationalError):
                db.execute('DELETE FROM aprs_messages')

    def test_errors_and_empty(self):
        self.assertIn('No results', self.run_command('r 46')[1])
        self.assertIn('Usage', self.run_command('r')[1])
        self.assertIn('Usage', self.run_command('lm 0')[1])
        self.assertIn('Unknown', self.run_command('wrong')[1])
        missing = self.path.parent / 'missing.db'
        self.assertIn('Database unavailable', self.run_command('lm', missing)[1])
        self.assertFalse(missing.exists())
        self.assertFalse(self.run_command('q')[0])

    def test_status_managers_and_empty_tables(self):
        with patch.object(cli.Path, 'is_dir', return_value=True), patch.object(cli.shutil, 'which', return_value='/bin/systemctl'), patch.object(cli.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, 'LoadState=loaded\nActiveState=active\nSubState=running\n', '')):
            self.assertIn('active / running', self.run_command('/ps')[1])
        with patch.object(cli.Path, 'is_dir', side_effect=[False, True]), patch.object(cli.shutil, 'which', side_effect=lambda cmd: '/sbin/rc-service' if cmd == 'rc-service' else None), patch.object(cli.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, ' * status: started', '')):
            self.assertIn('status: started', self.run_command('/ps')[1])
        with patch.object(cli.Path, 'is_dir', return_value=False):
            self.assertIn('unavailable', self.run_command('/ps')[1])
        with sqlite3.connect(self.path) as db:
            db.execute('DELETE FROM aprs_messages')
            db.execute('DELETE FROM traffic_frames')
            db.execute('DELETE FROM map_station_state')
        for command in ('lm', 'lp', 'ls'):
            self.assertIn('No results', self.run_command(command)[1])
        self.assertIn('Usage', self.run_command('r ' + '9' * 5000)[1])

    def test_installed_console_uses_installation_root_database(self):
        installed = self.path.parent / 'aprsboxcli'
        with patch.object(cli, '__file__', str(installed)), patch.object(cli.os, 'geteuid', return_value=0), patch.dict(os.environ, {}, clear=True), patch.object(sys, 'argv', ['aprsboxcli']), patch('builtins.input', side_effect=EOFError), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cli.main(), 0)
        self.assertIn(str(self.path.parent / 'data' / 'aprsbox.db'), out.getvalue())
        self.assertFalse((self.path.parent / 'data').exists())

    def test_root_check_and_interrupts(self):
        with patch.object(cli.os, 'geteuid', return_value=1000), contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(cli.main(), 1)
            self.assertIn('requires root', err.getvalue())
        for error in (EOFError, KeyboardInterrupt):
            with patch.object(cli.os, 'geteuid', return_value=0), patch.object(sys, 'argv', ['aprsboxcli', '--db-path', str(self.path)]), patch('builtins.input', side_effect=error), contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(cli.main(), 0)
                self.assertIn('Goodbye', out.getvalue())


if __name__ == '__main__':
    unittest.main()
