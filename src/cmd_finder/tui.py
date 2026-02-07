#!/usr/bin/env python3
"""
Command Finder - Interactive TUI
Browse and search command history with an intuitive interface
"""

import sys
import os
from typing import List, Optional
from datetime import datetime
import difflib
import re

try:
    from textual.app import App, ComposeResult
    from textual.widgets import Header, Footer, Input, DataTable, Static
    from textual.containers import Container, Vertical, Horizontal
    from textual.binding import Binding
    from textual import events
    from textual.message import Message
    TEXTUAL_AVAILABLE = True
except ImportError:
    TEXTUAL_AVAILABLE = False

from .cmd_history import CommandHistoryDB


class CommandFinder(App):
    """Interactive command history browser with search"""

    CSS = """
    Screen {
        background: $surface;
    }

    #search-container {
        height: auto;
        padding: 1;
        background: $boost;
    }

    #search-input {
        width: 100%;
        border: tall $primary;
    }

    #stats {
        height: auto;
        padding: 1;
        background: $panel;
        color: $text-muted;
    }

    #commands-table {
        height: 1fr;
    }

    .header-text {
        color: $accent;
        text-style: bold;
    }
    """

    BINDINGS = [
        Binding("ctrl+c", "quit", "Quit", show=False),
        Binding("escape", "clear_search", "Clear", show=True),
        Binding("ctrl+r", "refresh", "Refresh", show=True),
    ]

    def __init__(self, initial_query: Optional[str] = None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.db = CommandHistoryDB()
        self.all_commands = []
        self.filtered_commands = []
        self.initial_query = initial_query

    def compose(self) -> ComposeResult:
        """Create child widgets"""
        yield Header()

        with Vertical():
            with Container(id="search-container"):
                yield Input(
                    placeholder="Type to search commands... (ESC to clear)",
                    id="search-input"
                )

            yield Static("", id="stats")

            yield DataTable(id="commands-table", cursor_type="row")

        yield Footer()

    def on_mount(self) -> None:
        """Initialize the app"""
        self.title = "Command Finder"
        self.sub_title = "Search and browse your command history"

        # Setup table
        table = self.query_one("#commands-table", DataTable)
        table.cursor_type = "row"
        table.zebra_stripes = True

        # Add columns
        table.add_column("Time", width=20)
        table.add_column("Command", width=None)
        table.add_column("Directory", width=30)

        # Load initial data, pre-fill search if query was passed
        if self.initial_query:
            search_input = self.query_one("#search-input", Input)
            search_input.value = self.initial_query
            self.load_commands(self.initial_query)
        else:
            self.load_commands()
        self.update_stats()

    def load_commands(self, query: Optional[str] = None):
        """Load commands from database"""
        if query and query.strip():
            self.all_commands = self.db.search_commands(query, limit=500)
        else:
            self.all_commands = self.db.get_recent_commands(limit=500)

        self.filtered_commands = self.all_commands
        self.refresh_table()

    def refresh_table(self):
        """Refresh the table with current filtered commands"""
        table = self.query_one("#commands-table", DataTable)
        table.clear()

        for cmd in self.filtered_commands:
            # Format timestamp
            timestamp = cmd['timestamp']
            if isinstance(timestamp, str):
                dt = datetime.fromisoformat(timestamp)
            else:
                dt = timestamp

            time_str = dt.strftime("%Y-%m-%d %H:%M:%S")

            # Format directory path (shorten if too long)
            cwd = cmd['cwd'] or ''
            if len(cwd) > 28:
                cwd = '...' + cwd[-25:]

            # Show first line only for multiline commands
            display_cmd = cmd['command'].split('\n')[0]
            if '\n' in cmd['command']:
                display_cmd += ' ...'

            # Add row (store full command data in row_key for later retrieval)
            table.add_row(
                time_str,
                display_cmd,
                cwd,
                key=str(cmd['id'])
            )

    def update_stats(self):
        """Update statistics display"""
        stats = self.db.get_command_stats()
        stats_widget = self.query_one("#stats", Static)

        stats_text = (
            f"Total: {stats['total_commands']} | "
            f"Unique: {stats['unique_commands']} | "
            f"Showing: {len(self.filtered_commands)}"
        )
        stats_widget.update(stats_text)

    def on_key(self, event: events.Key) -> None:
        """Handle key events for navigation between widgets"""
        search_input = self.query_one("#search-input", Input)
        table = self.query_one("#commands-table", DataTable)

        focused = self.focused

        if focused == search_input:
            if event.key == "down" or event.key == "enter":
                # Move focus from search to table
                table.focus()
                event.prevent_default()
                event.stop()
            elif event.key == "escape":
                # Clear search
                search_input.value = ""
                self.load_commands()
                event.prevent_default()
                event.stop()
        elif focused == table:
            if event.key == "enter":
                # Select the current row
                self.action_copy_command()
                event.prevent_default()
                event.stop()
            elif event.key == "q" or event.key == "escape":
                self.exit()
                event.prevent_default()
                event.stop()
            elif event.key == "slash" or event.key == "up":
                # If pressing up on first row or slash, go back to search
                if event.key == "slash" or (table.cursor_row is not None and table.cursor_row == 0):
                    search_input.focus()
                    event.prevent_default()
                    event.stop()

    def on_input_changed(self, event: Input.Changed) -> None:
        """Handle search input changes"""
        if event.input.id == "search-input":
            query = event.value

            if query.strip():
                # Fuzzy search
                self.filtered_commands = self.fuzzy_search(query, self.all_commands)
            else:
                self.filtered_commands = self.all_commands

            self.refresh_table()
            self.update_stats()

    def fuzzy_search(self, query: str, commands: List[dict]) -> List[dict]:
        """
        Perform fuzzy search on commands.
        Supports multi-word queries where all tokens must match.
        Scoring: exact substring > prefix > word-boundary > token match > fuzzy.
        """
        query_lower = query.lower()
        tokens = query_lower.split()
        results = []

        for cmd in commands:
            command_text = cmd['command'].split('\n')[0].lower()
            score = 0

            # Exact substring match (highest priority)
            if query_lower in command_text:
                # Bonus if it matches at the start
                score = 110 if command_text.startswith(query_lower) else 100

            # All tokens present (multi-word search like "git push")
            elif tokens and all(t in command_text for t in tokens):
                score = 90

            # Word boundary match on full query
            elif re.search(r'\b' + re.escape(query_lower), command_text):
                score = 80

            # Partial token match (most tokens present)
            elif tokens and len(tokens) > 1:
                matched = sum(1 for t in tokens if t in command_text)
                if matched >= len(tokens) * 0.6:
                    score = 50 + int((matched / len(tokens)) * 30)

            # Fuzzy match using difflib (only for short queries to avoid perf hit)
            elif len(query_lower) < 20:
                ratio = difflib.SequenceMatcher(None, query_lower, command_text).ratio()
                if ratio > 0.4:
                    score = int(ratio * 50)

            if score > 0:
                results.append((score, cmd))

        # Sort by score (descending) and timestamp (descending)
        results.sort(key=lambda x: (x[0], x[1]['timestamp']), reverse=True)

        return [cmd for score, cmd in results]

    def action_copy_command(self) -> None:
        """Copy selected command to clipboard and exit"""
        import subprocess
        import shutil

        table = self.query_one("#commands-table", DataTable)

        if table.cursor_row is not None and table.cursor_row < len(self.filtered_commands):
            cmd = self.filtered_commands[table.cursor_row]
            # Use first line only for multiline commands
            command_text = cmd['command'].split('\n')[0]

            try:
                # Safely copy to clipboard without shell injection
                if shutil.which("pbcopy"):
                    subprocess.run(["pbcopy"], input=command_text.encode(), check=True)
                elif shutil.which("xclip"):
                    subprocess.run(["xclip", "-selection", "clipboard"], input=command_text.encode(), check=True)
                elif shutil.which("xsel"):
                    subprocess.run(["xsel", "--clipboard", "--input"], input=command_text.encode(), check=True)
            except Exception:
                pass
            self.exit(result=command_text)

    def action_clear_search(self) -> None:
        """Clear search input"""
        search_input = self.query_one("#search-input", Input)
        search_input.value = ""
        self.load_commands()

    def action_refresh(self) -> None:
        """Refresh command list"""
        search_input = self.query_one("#search-input", Input)
        self.load_commands(search_input.value if search_input.value else None)
        self.update_stats()
        self.notify("Refreshed!", severity="information")

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        """Handle double-click row selection"""
        self.action_copy_command()


def simple_cli_mode():
    """Fallback CLI mode when Textual is not available"""
    print("Command Finder - CLI Mode")
    print("=" * 60)

    db = CommandHistoryDB()

    if len(sys.argv) > 1:
        # Search mode
        query = ' '.join(sys.argv[1:])
        print(f"Searching for: {query}\n")
        commands = db.search_commands(query, limit=50)
    else:
        # Recent commands mode
        print("Recent commands:\n")
        commands = db.get_recent_commands(limit=50)

    if not commands:
        print("No commands found.")
        return

    for i, cmd in enumerate(commands, 1):
        timestamp = cmd['timestamp']
        if isinstance(timestamp, str):
            dt = datetime.fromisoformat(timestamp)
        else:
            dt = timestamp

        time_str = dt.strftime("%Y-%m-%d %H:%M")
        cwd = cmd['cwd'] or ''

        print(f"{i:3d}. [{time_str}] {cmd['command']}")
        if cwd:
            print(f"     └─ {cwd}")

    print("\n" + "=" * 60)
    stats = db.get_command_stats()
    print(f"Total commands: {stats['total_commands']} | Unique: {stats['unique_commands']}")

    db.close()


def _output_result(result):
    """Write selected command to output file (if set) or stdout."""
    if not result:
        return
    output_file = os.environ.get('CMD_FINDER_OUTPUT')
    if output_file:
        with open(output_file, 'w') as f:
            f.write(result)
    else:
        print(result)


def main():
    """Main entry point"""
    # Check if running in a proper TTY
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        print("Error: Must be run in an interactive terminal", file=sys.stderr)
        sys.exit(1)

    if TEXTUAL_AVAILABLE:
        try:
            initial_query = ' '.join(sys.argv[1:]) if len(sys.argv) > 1 else None
            app = CommandFinder(initial_query=initial_query)
            result = app.run()

            # If a command was selected, output it
            if result:
                _output_result(result)
        except KeyboardInterrupt:
            # User pressed Ctrl+C, exit cleanly
            sys.exit(0)
        except Exception as e:
            print(f"Error running TUI: {e}", file=sys.stderr)
            print("Falling back to CLI mode...", file=sys.stderr)
            print()
            simple_cli_mode()
    else:
        print("Textual library not installed. Using simple CLI mode.", file=sys.stderr)
        print("Install with: pip install textual rich", file=sys.stderr)
        print()
        simple_cli_mode()


if __name__ == "__main__":
    main()
