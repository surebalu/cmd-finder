#!/usr/bin/env python3
"""
Simple Command Finder - Lightweight CLI version with pagination
Works without Textual for maximum compatibility
"""

import sys
import os
from .cmd_history import CommandHistoryDB
from datetime import datetime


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


def display_page(commands, page_num, page_size=50):
    """Display a page of commands"""
    total_pages = (len(commands) + page_size - 1) // page_size
    start_idx = page_num * page_size
    end_idx = min(start_idx + page_size, len(commands))

    # Clear screen for better viewing
    # os.system('clear')

    print("\n╔══════════════════════════════════════════════════════════════════╗", file=sys.stderr)
    print("║                      COMMAND FINDER                              ║", file=sys.stderr)
    print("╚══════════════════════════════════════════════════════════════════╝", file=sys.stderr)
    print(f"📊 Total: {len(commands)} commands | Page {page_num + 1}/{total_pages}\n", file=sys.stderr)

    # Display commands on this page
    for i in range(start_idx, end_idx):
        cmd = commands[i]
        timestamp = cmd['timestamp']
        if isinstance(timestamp, str):
            dt = datetime.fromisoformat(timestamp)
        else:
            dt = timestamp

        time_str = dt.strftime("%m-%d %H:%M")

        # Global index for selection
        global_idx = i + 1
        # Show first line only for multiline commands
        display_cmd = cmd['command'].split('\n')[0]
        if '\n' in cmd['command']:
            display_cmd += ' ...'
        print(f"{global_idx:3d}. [{time_str}] {display_cmd}", file=sys.stderr)

    return total_pages, start_idx, end_idx


def main():
    """Simple interactive command browser with pagination"""
    db = CommandHistoryDB()

    # Get search query from arguments
    query = ' '.join(sys.argv[1:]) if len(sys.argv) > 1 else ''

    # Get ALL commands (we'll paginate them)
    if query:
        print(f"🔍 Searching for: '{query}'...", file=sys.stderr)
        commands = db.search_commands(query, limit=10000)  # Get up to 10k results
    else:
        commands = db.get_recent_commands(limit=10000)  # Get up to 10k recent

    if not commands:
        print("No commands found.", file=sys.stderr)
        sys.exit(1)

    # Commands are already in DESC order (newest first) from the DB
    # They're numbered 1, 2, 3... where 1 is the NEWEST
    # This is correct!

    # Pagination
    page_size = 50
    current_page = 0

    while True:
        total_pages, start_idx, end_idx = display_page(commands, current_page, page_size)

        # Show navigation options
        print("\n" + "─" * 70, file=sys.stderr)
        nav_options = []

        if current_page < total_pages - 1:
            nav_options.append("ENTER=Next (older)")
        if current_page > 0:
            nav_options.append("b=Back (newer)")

        nav_options.append("#=Select")
        nav_options.append("q=Quit")

        print("💡 " + " | ".join(nav_options), file=sys.stderr)
        print("─" * 70, file=sys.stderr)
        print("\nYour choice (just press ENTER for next page): ", file=sys.stderr, end='')
        sys.stderr.flush()

        try:
            # Read input line
            choice = input().strip().lower()

            if not choice:
                # Empty/Enter - next page (going to older commands)
                if current_page < total_pages - 1:
                    current_page += 1
                else:
                    print("Already on last page.", file=sys.stderr)
                    input("Press ENTER to continue...")
            elif choice == 'b':
                # Back - previous page
                if current_page > 0:
                    current_page -= 1
                else:
                    print("Already on first page.", file=sys.stderr)
            elif choice in ['q', 'quit', 'exit']:
                # Quit
                print("\nExiting.", file=sys.stderr)
                sys.exit(1)
            elif choice.isdigit():
                # Number - select command
                idx = int(choice) - 1
                if 0 <= idx < len(commands):
                    # Output selected command
                    _output_result(commands[idx]['command'])
                    sys.exit(0)
                else:
                    print(f"Invalid number. Must be between 1 and {len(commands)}.", file=sys.stderr)
                    input("Press ENTER to continue...", )
            else:
                print("Invalid input. Use SPACE, b, a number, or q.", file=sys.stderr)
                input("Press ENTER to continue...")

        except (ValueError, KeyboardInterrupt):
            print("\nCancelled.", file=sys.stderr)
            sys.exit(1)
        except EOFError:
            print("\nExiting.", file=sys.stderr)
            sys.exit(1)

    db.close()


if __name__ == "__main__":
    main()
