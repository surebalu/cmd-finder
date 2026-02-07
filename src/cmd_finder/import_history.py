#!/usr/bin/env python3
"""
Import existing shell history into Command Finder
Shows commands in batches of 50 for user review
"""

import sys
import os
from pathlib import Path
from .cmd_history import CommandHistoryDB
from datetime import datetime, timedelta


def parse_zsh_history(history_file):
    """Parse zsh history file and extract commands"""
    commands = []

    try:
        with open(history_file, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                line = line.strip()

                # Skip empty lines
                if not line:
                    continue

                # Zsh extended history format: `: timestamp:duration;command`
                if line.startswith(':'):
                    # Parse extended format
                    try:
                        parts = line.split(';', 1)
                        if len(parts) == 2:
                            command = parts[1].strip()
                            # Extract timestamp
                            time_part = parts[0].split(':')
                            if len(time_part) >= 2:
                                timestamp = int(time_part[1])
                            else:
                                timestamp = None
                        else:
                            continue
                    except (ValueError, IndexError):
                        continue
                else:
                    # Simple format: just the command
                    command = line
                    timestamp = None

                if command:
                    commands.append({
                        'command': command,
                        'timestamp': timestamp
                    })

    except FileNotFoundError:
        print(f"Error: History file not found: {history_file}")
        sys.exit(1)

    return commands


def display_batch(commands, start_idx, batch_size=50):
    """Display a batch of commands"""
    end_idx = min(start_idx + batch_size, len(commands))

    print("\n" + "=" * 80)
    print(f"Commands {start_idx + 1} to {end_idx} of {len(commands)}")
    print("=" * 80 + "\n")

    for i in range(start_idx, end_idx):
        cmd = commands[i]
        timestamp_str = ""
        if cmd['timestamp']:
            dt = datetime.fromtimestamp(cmd['timestamp'])
            timestamp_str = f" [{dt.strftime('%Y-%m-%d %H:%M')}]"

        print(f"{i + 1:4d}.{timestamp_str} {cmd['command'][:90]}")

    print("\n" + "=" * 80)
    print(f"Showing {end_idx - start_idx} commands")
    print("=" * 80)


def main():
    # Get history file path
    history_file = Path.home() / ".zsh_history"

    if not history_file.exists():
        print(f"Error: History file not found: {history_file}")
        sys.exit(1)

    print("Command Finder - History Import Tool")
    print("=" * 80)
    print(f"Reading from: {history_file}")

    # Parse history
    print("\nParsing history file...")
    commands = parse_zsh_history(history_file)

    if not commands:
        print("No commands found in history file.")
        sys.exit(0)

    print(f"Found {len(commands)} commands in history.")
    print("\nInstructions:")
    print("  - Review commands in batches of 50")
    print("  - Press SPACE or ENTER to see next batch")
    print("  - Type 'import' to import all displayed commands so far")
    print("  - Type 'skip' to skip current batch and move to next")
    print("  - Type 'quit' or 'q' to exit without importing")
    print("=" * 80)

    # Blacklist (same as in cmd_history.py)
    blacklist = {
        '',
        'ls',
        'clear',
        'exit',
        'npm install -g @anthropic-ai/claude-code',
    }

    # Filter commands
    filtered_commands = []
    for cmd in commands:
        if cmd['command'].strip() not in blacklist:
            filtered_commands.append(cmd)

    print(f"\nAfter filtering: {len(filtered_commands)} commands (removed {len(commands) - len(filtered_commands)} blacklisted)")

    input("\nPress ENTER to start reviewing...")

    # Batch display
    batch_size = 50
    current_idx = 0
    commands_to_import = []

    while current_idx < len(filtered_commands):
        display_batch(filtered_commands, current_idx, batch_size)

        # Mark this batch for potential import
        batch_end = min(current_idx + batch_size, len(filtered_commands))
        current_batch = filtered_commands[current_idx:batch_end]

        # Get user input
        remaining = len(filtered_commands) - batch_end
        if remaining > 0:
            prompt = f"\n[SPACE/ENTER=Next batch ({remaining} remaining) | import=Import all | skip=Skip batch | q=Quit]: "
        else:
            prompt = f"\n[This is the last batch! Type 'import' to import all, or 'q' to quit]: "

        user_input = input(prompt).strip().lower()

        if user_input in ['q', 'quit']:
            print("\nExiting without importing.")
            sys.exit(0)
        elif user_input == 'import':
            # Add current batch and all previous batches
            commands_to_import.extend(filtered_commands[:batch_end])
            break
        elif user_input == 'skip':
            # Skip this batch, don't add to import list
            current_idx = batch_end
        else:
            # Space/Enter or anything else - add batch to import list and continue
            commands_to_import.extend(current_batch)
            current_idx = batch_end

    # Import commands
    if not commands_to_import:
        print("\nNo commands selected for import.")
        sys.exit(0)

    print(f"\n\nImporting {len(commands_to_import)} commands into Command Finder...")

    db = CommandHistoryDB()

    imported_count = 0
    skipped_count = 0

    # Import in reverse chronological order so oldest come first
    for cmd in commands_to_import:
        result = db.add_command(
            command=cmd['command'],
            cwd=None,  # We don't have directory info from history file
            exit_code=None,
            session_id=None,
            shell='zsh',
            hostname=None
        )

        if result != -1:
            imported_count += 1
        else:
            skipped_count += 1

    db.close()

    print(f"\n✅ Import complete!")
    print(f"   Imported: {imported_count} commands")
    print(f"   Skipped:  {skipped_count} commands (duplicates or blacklisted)")
    print(f"\nYou can now use 'cfi' to search your imported history!")


if __name__ == "__main__":
    main()
