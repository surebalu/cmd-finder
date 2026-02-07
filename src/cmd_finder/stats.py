#!/usr/bin/env python3
"""
Command Statistics and Management Utility
Analyze your command usage patterns and manage the database
"""

import sys
import argparse
from datetime import datetime, timedelta
from collections import Counter
from .cmd_history import CommandHistoryDB


def show_stats(db: CommandHistoryDB):
    """Display overall statistics"""
    stats = db.get_command_stats()

    print("=" * 60)
    print("COMMAND FINDER STATISTICS")
    print("=" * 60)
    print()
    print(f"Total commands tracked:    {stats['total_commands']:,}")
    print(f"Unique commands:           {stats['unique_commands']:,}")
    print(f"Days of tracking:          {stats['days_tracked']}")

    if stats['first_command']:
        print(f"First command:             {stats['first_command']}")
    if stats['last_command']:
        print(f"Last command:              {stats['last_command']}")

    # Calculate average commands per day
    if stats['days_tracked'] > 0:
        avg_per_day = stats['total_commands'] / stats['days_tracked']
        print(f"Average commands per day:  {avg_per_day:.1f}")

    print()


def show_top_commands(db: CommandHistoryDB, limit: int = 20):
    """Display most frequently used commands"""
    print("=" * 60)
    print(f"TOP {limit} MOST USED COMMANDS")
    print("=" * 60)
    print()

    top_commands = db.get_top_commands(limit)

    if not top_commands:
        print("No commands found.")
        return

    # Find max count for scaling the bar chart
    max_count = top_commands[0][1] if top_commands else 0

    for i, (cmd, count) in enumerate(top_commands, 1):
        # Create a simple text bar chart
        bar_width = 30
        bar_length = int((count / max_count) * bar_width) if max_count > 0 else 0
        bar = '█' * bar_length

        # Truncate command if too long
        display_cmd = cmd if len(cmd) <= 40 else cmd[:37] + "..."

        print(f"{i:2d}. {count:5d} {bar:30s} {display_cmd}")

    print()


def show_recent_failures(db: CommandHistoryDB, limit: int = 10):
    """Display recent failed commands"""
    print("=" * 60)
    print(f"RECENT {limit} FAILED COMMANDS")
    print("=" * 60)
    print()

    cursor = db.conn.execute("""
        SELECT command, timestamp, exit_code, cwd
        FROM commands
        WHERE exit_code != 0 AND exit_code IS NOT NULL
        ORDER BY timestamp DESC
        LIMIT ?
    """, (limit,))

    failures = cursor.fetchall()

    if not failures:
        print("No failed commands found. Great job!")
        return

    for row in failures:
        timestamp = row['timestamp']
        if isinstance(timestamp, str):
            dt = datetime.fromisoformat(timestamp)
        else:
            dt = timestamp

        time_str = dt.strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{time_str}] Exit code: {row['exit_code']}")
        print(f"  Command: {row['command']}")
        if row['cwd']:
            print(f"  Dir:     {row['cwd']}")
        print()


def show_directory_usage(db: CommandHistoryDB, limit: int = 10):
    """Display most active directories"""
    print("=" * 60)
    print(f"TOP {limit} MOST ACTIVE DIRECTORIES")
    print("=" * 60)
    print()

    cursor = db.conn.execute("""
        SELECT cwd, COUNT(*) as count
        FROM commands
        WHERE cwd IS NOT NULL
        GROUP BY cwd
        ORDER BY count DESC
        LIMIT ?
    """, (limit,))

    dirs = cursor.fetchall()

    if not dirs:
        print("No directory information available.")
        return

    max_count = dirs[0]['count'] if dirs else 0

    for i, row in enumerate(dirs, 1):
        count = row['count']
        cwd = row['cwd']

        # Create bar chart
        bar_width = 20
        bar_length = int((count / max_count) * bar_width) if max_count > 0 else 0
        bar = '█' * bar_length

        # Shorten directory path if needed
        if len(cwd) > 50:
            cwd = '...' + cwd[-47:]

        print(f"{i:2d}. {count:5d} {bar:20s} {cwd}")

    print()


def show_time_distribution(db: CommandHistoryDB):
    """Show command distribution by hour of day"""
    print("=" * 60)
    print("COMMANDS BY HOUR OF DAY")
    print("=" * 60)
    print()

    cursor = db.conn.execute("""
        SELECT strftime('%H', timestamp) as hour, COUNT(*) as count
        FROM commands
        GROUP BY hour
        ORDER BY hour
    """)

    hours = {str(i).zfill(2): 0 for i in range(24)}
    for row in cursor.fetchall():
        hours[row['hour']] = row['count']

    max_count = max(hours.values()) if hours else 0

    for hour, count in hours.items():
        if max_count > 0:
            bar_width = 40
            bar_length = int((count / max_count) * bar_width)
            bar = '█' * bar_length
        else:
            bar = ''

        print(f"{hour}:00  {count:5d}  {bar}")

    print()


def clean_database(db: CommandHistoryDB, days: int):
    """Clean old entries from database"""
    print(f"Deleting commands older than {days} days...")

    before_count = db.get_command_stats()['total_commands']
    db.delete_old_commands(days)
    after_count = db.get_command_stats()['total_commands']

    deleted = before_count - after_count
    print(f"Deleted {deleted:,} commands.")
    print(f"Remaining: {after_count:,} commands.")


def export_commands(db: CommandHistoryDB, output_file: str, format: str = 'txt'):
    """Export commands to file"""
    print(f"Exporting commands to {output_file}...")

    total = db.get_command_stats()['total_commands']
    commands = db.get_recent_commands(limit=total)

    if format == 'txt':
        with open(output_file, 'w') as f:
            for cmd in commands:
                f.write(f"{cmd['command']}\n")
    elif format == 'csv':
        import csv
        with open(output_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['timestamp', 'command', 'cwd', 'exit_code'])
            writer.writeheader()
            writer.writerows(commands)
    elif format == 'json':
        import json
        with open(output_file, 'w') as f:
            json.dump(commands, f, indent=2, default=str)

    print(f"Exported {len(commands)} commands.")


def main():
    parser = argparse.ArgumentParser(
        description='Command Finder Statistics and Management',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --stats              Show overall statistics
  %(prog)s --top 30             Show top 30 commands
  %(prog)s --failures           Show recent failed commands
  %(prog)s --dirs               Show most active directories
  %(prog)s --time               Show usage by time of day
  %(prog)s --all                Show all reports
  %(prog)s --clean 90           Delete commands older than 90 days
  %(prog)s --export out.txt     Export commands to file
        """
    )

    parser.add_argument('--stats', action='store_true',
                        help='Show overall statistics')
    parser.add_argument('--top', type=int, metavar='N',
                        help='Show top N most used commands')
    parser.add_argument('--failures', action='store_true',
                        help='Show recent failed commands')
    parser.add_argument('--dirs', type=int, metavar='N',
                        help='Show top N most active directories')
    parser.add_argument('--time', action='store_true',
                        help='Show command distribution by hour')
    parser.add_argument('--all', action='store_true',
                        help='Show all reports')
    parser.add_argument('--clean', type=int, metavar='DAYS',
                        help='Delete commands older than DAYS')
    parser.add_argument('--export', metavar='FILE',
                        help='Export commands to file')
    parser.add_argument('--format', choices=['txt', 'csv', 'json'], default='txt',
                        help='Export format (default: txt)')

    args = parser.parse_args()

    # If no arguments, show help
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)

    db = CommandHistoryDB()

    try:
        if args.all:
            show_stats(db)
            show_top_commands(db, 20)
            show_recent_failures(db, 10)
            show_directory_usage(db, 10)
            show_time_distribution(db)
        else:
            if args.stats:
                show_stats(db)

            if args.top:
                show_top_commands(db, args.top)

            if args.failures:
                show_recent_failures(db)

            if args.dirs:
                show_directory_usage(db, args.dirs)

            if args.time:
                show_time_distribution(db)

            if args.clean:
                clean_database(db, args.clean)

            if args.export:
                export_commands(db, args.export, args.format)

    finally:
        db.close()


if __name__ == '__main__':
    main()
