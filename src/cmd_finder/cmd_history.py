#!/usr/bin/env python3
"""
Command History Tracker - Core Module
Tracks and stores shell commands with metadata
"""

import sqlite3
import os
from datetime import datetime
from pathlib import Path
from typing import List, Tuple, Optional
import json


class CommandHistoryDB:
    """Manages command history storage in SQLite"""

    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            db_dir = Path.home() / ".cmd-finder"
            db_dir.mkdir(exist_ok=True)
            db_path = db_dir / "history.db"

        self.db_path = db_path
        self.conn = sqlite3.connect(str(db_path), timeout=5)
        self.conn.row_factory = sqlite3.Row
        # WAL mode allows concurrent reads while writing (important for background recording)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self._init_db()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False

    def _init_db(self):
        """Initialize database schema"""
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS commands (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                command TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                cwd TEXT,
                exit_code INTEGER,
                session_id TEXT,
                shell TEXT,
                hostname TEXT
            )
        """)

        # Create indexes for faster queries
        self.conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_command
            ON commands(command)
        """)
        self.conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_timestamp
            ON commands(timestamp DESC)
        """)
        self.conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_cwd
            ON commands(cwd)
        """)

        # FTS5 virtual table for fast full-text search
        try:
            self.conn.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS commands_fts
                USING fts5(command, content='commands', content_rowid='id',
                           tokenize='unicode61 tokenchars -._/')
            """)
            # Triggers to keep FTS in sync with the main table
            self.conn.execute("""
                CREATE TRIGGER IF NOT EXISTS commands_ai AFTER INSERT ON commands BEGIN
                    INSERT INTO commands_fts(rowid, command) VALUES (new.id, new.command);
                END
            """)
            self.conn.execute("""
                CREATE TRIGGER IF NOT EXISTS commands_ad AFTER DELETE ON commands BEGIN
                    INSERT INTO commands_fts(commands_fts, rowid, command) VALUES('delete', old.id, old.command);
                END
            """)
            self._fts_available = True
        except Exception:
            self._fts_available = False

        self.conn.commit()

    def add_command(
        self,
        command: str,
        cwd: Optional[str] = None,
        exit_code: Optional[int] = None,
        session_id: Optional[str] = None,
        shell: Optional[str] = None,
        hostname: Optional[str] = None
    ) -> int:
        """Add a command to history"""
        # Blacklist of commands to never track
        blacklist = [
            '',
            'ls',
            'clear',
            'exit',
            'npm install -g @anthropic-ai/claude-code',  # Cursor artifact
        ]

        # Skip empty commands and blacklisted ones
        if not command or command.strip() in blacklist:
            return -1

        stripped = command.strip()

        # Skip consecutive duplicates (same command, same directory, within 2 seconds)
        last = self.conn.execute("""
            SELECT command, cwd FROM commands
            ORDER BY id DESC LIMIT 1
        """).fetchone()
        if last and last['command'] == stripped and last['cwd'] == cwd:
            return -1

        cursor = self.conn.execute("""
            INSERT INTO commands (command, cwd, exit_code, session_id, shell, hostname)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (stripped, cwd, exit_code, session_id, shell, hostname))

        self.conn.commit()
        return cursor.lastrowid

    def get_recent_commands(self, limit: int = 100) -> List[dict]:
        """Get most recent commands"""
        cursor = self.conn.execute("""
            SELECT id, command, timestamp, cwd, exit_code, session_id
            FROM commands
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))

        return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def _filter_first_line(results: List[dict], query: str) -> List[dict]:
        """Filter out results where the query only matches in hidden lines of multiline commands."""
        query_lower = query.lower()
        filtered = []
        for row in results:
            first_line = row['command'].split('\n')[0]
            if query_lower in first_line.lower():
                filtered.append(row)
        return filtered

    def search_commands(
        self,
        query: str,
        limit: int = 100,
        cwd: Optional[str] = None
    ) -> List[dict]:
        """Search commands by pattern. Uses FTS5 when available, falls back to LIKE."""
        # Fetch more than needed so we still have enough after filtering multiline junk
        fetch_limit = limit * 3

        # Try FTS5 first for better performance
        if self._fts_available and not cwd:
            try:
                # Escape FTS special characters and build prefix query
                fts_query = '"' + query.replace('"', '""') + '"'
                cursor = self.conn.execute("""
                    SELECT c.id, c.command, c.timestamp, c.cwd, c.exit_code, c.session_id
                    FROM commands_fts f
                    JOIN commands c ON c.id = f.rowid
                    WHERE commands_fts MATCH ?
                    ORDER BY c.timestamp DESC
                    LIMIT ?
                """, (fts_query, fetch_limit))
                results = [dict(row) for row in cursor.fetchall()]
                if results:
                    return self._filter_first_line(results, query)[:limit]
            except Exception:
                pass  # Fall back to LIKE

        # Fallback: LIKE query
        query_pattern = f"%{query}%"

        if cwd:
            cursor = self.conn.execute("""
                SELECT id, command, timestamp, cwd, exit_code, session_id
                FROM commands
                WHERE command LIKE ? AND cwd = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (query_pattern, cwd, fetch_limit))
        else:
            cursor = self.conn.execute("""
                SELECT id, command, timestamp, cwd, exit_code, session_id
                FROM commands
                WHERE command LIKE ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (query_pattern, fetch_limit))

        results = [dict(row) for row in cursor.fetchall()]
        return self._filter_first_line(results, query)[:limit]

    def rebuild_fts_index(self):
        """Rebuild FTS index from existing data (run once after upgrade)"""
        if not self._fts_available:
            return
        self.conn.execute("INSERT INTO commands_fts(commands_fts) VALUES('rebuild')")
        self.conn.commit()

    def get_command_stats(self) -> dict:
        """Get statistics about command usage"""
        cursor = self.conn.execute("""
            SELECT
                COUNT(*) as total_commands,
                COUNT(DISTINCT command) as unique_commands,
                COUNT(DISTINCT DATE(timestamp)) as days_tracked,
                MIN(timestamp) as first_command,
                MAX(timestamp) as last_command
            FROM commands
        """)

        return dict(cursor.fetchone())

    def get_top_commands(self, limit: int = 10) -> List[Tuple[str, int]]:
        """Get most frequently used commands"""
        cursor = self.conn.execute("""
            SELECT command, COUNT(*) as count
            FROM commands
            GROUP BY command
            ORDER BY count DESC
            LIMIT ?
        """, (limit,))

        return [(row['command'], row['count']) for row in cursor.fetchall()]

    def delete_old_commands(self, days: int = 90):
        """Delete commands older than specified days"""
        self.conn.execute("""
            DELETE FROM commands
            WHERE timestamp < datetime('now', '-' || ? || ' days')
        """, (days,))
        self.conn.commit()

    def close(self):
        """Close database connection"""
        self.conn.close()


def record_command(command: str):
    """
    Convenience function to record a command
    This is called from shell hooks
    """
    import socket

    with CommandHistoryDB() as db:
        # Get current working directory
        cwd = os.getcwd()

        # Get shell type from environment
        shell = os.environ.get('SHELL', '').split('/')[-1]

        # Get hostname
        hostname = socket.gethostname()

        # Get session ID (try to use terminal session)
        session_id = os.environ.get('TERM_SESSION_ID', os.environ.get('WINDOWID', 'unknown'))

        # Get exit code from environment (set by shell hook)
        exit_code = int(os.environ.get('CMD_EXIT_CODE', '0'))

        db.add_command(
            command=command,
            cwd=cwd,
            exit_code=exit_code,
            session_id=session_id,
            shell=shell,
            hostname=hostname
        )


def record_command_cli():
    """CLI entry point for recording a command (called by shell integration)."""
    import sys
    if len(sys.argv) > 1:
        command = ' '.join(sys.argv[1:])
        record_command(command)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        # Record the command passed as argument
        command = ' '.join(sys.argv[1:])
        record_command(command)
    else:
        # Display help
        print("Usage: cmd_history.py 'command to record'")
        print("This script is typically called from shell hooks")
