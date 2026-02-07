# Command Finder 🔍

A powerful, modern command-line history tracker and search tool for macOS and Linux. Never lose a command again!

## Why Command Finder?

As terminal power users, we've all been there:
- Pressing ↑ dozens of times trying to find that one command
- Searching through `.bash_history` with grep
- Trying to remember which directory you ran that command from
- Losing command history when terminal crashes

**Command Finder solves this** by:
- 📝 Tracking every command you run with metadata (timestamp, directory, exit code)
- 🔍 Providing lightning-fast fuzzy search
- 🎨 Offering a beautiful interactive TUI (Terminal User Interface)
- 💾 Persisting history in SQLite (never lose commands again)
- 🎯 Working across all terminal sessions simultaneously
- 📊 Showing usage statistics

## Features

### Core Features
- **Automatic Tracking**: Every command is automatically saved with:
  - Command text
  - Timestamp
  - Working directory
  - Exit code
  - Session ID
  - Shell type
  - Hostname

- **Interactive Browser**: Beautiful TUI with:
  - Real-time fuzzy search
  - Keyboard navigation
  - One-key copy to clipboard
  - Command statistics
  - Zebra striping for readability

- **Smart Search**:
  - FTS5 full-text search for instant results on large histories
  - Multi-word queries (e.g. "git push" finds `git push origin main`)
  - Fuzzy matching (typo-tolerant)
  - Word boundary and prefix matching with ranked scoring
  - Falls back to LIKE queries when FTS is unavailable

- **CLI Mode**: Fallback mode that works without dependencies

### Advanced Features
- Cross-session history (all terminals share the same database)
- Search by directory (find commands you ran in specific folders)
- Consecutive duplicate suppression (running the same command repeatedly stores it once)
- Command frequency statistics
- Configurable history retention
- Privacy mode (commands starting with space are ignored)
- Exit code tracking (find failed commands)
- SQLite WAL mode for safe concurrent writes from multiple terminals
- Cross-platform clipboard support (macOS `pbcopy`, Linux `xclip`/`xsel`)

## Installation

### Homebrew (macOS - Recommended)

```bash
brew tap surebalu/cmd-finder
brew install cmd-finder
```

After installation, add the shell integration to your config:

```bash
# For zsh (~/.zshrc)
echo 'source $(brew --prefix)/share/cmd-finder/shell_integration.sh' >> ~/.zshrc

# For bash (~/.bashrc or ~/.bash_profile)
echo 'source $(brew --prefix)/share/cmd-finder/shell_integration.sh' >> ~/.bashrc
```

Then restart your terminal.

### Quick Install (from source)

```bash
git clone https://github.com/surebalu/cmd-finder.git
cd cmd-finder
./install.sh
```

The installer will:
1. Install cmd-finder as a Python package
2. Add shell integration to your `.bashrc` or `.zshrc`
3. Create database directory

### Manual Installation

1. **Install as a Python package**:
```bash
pip3 install -e .
```

2. **Add to your shell config** (`~/.bashrc` or `~/.zshrc`):
```bash
source /path/to/cmd-finder/share/cmd-finder/shell_integration.sh
```

3. **Reload your shell**:
```bash
source ~/.bashrc  # or ~/.zshrc
```

## Usage

### Basic Usage

**Open interactive browser**:
```bash
cf
```

**Search for commands**:
```bash
cf docker          # Open browser showing only docker commands
cfs git            # CLI search for git commands
```

### Interactive Browser Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `Type` | Search/filter commands |
| `↑/↓` | Navigate results |
| `Enter` | Copy command and exit |
| `Esc` | Clear search |
| `Ctrl+R` | Refresh list |
| `q` or `Ctrl+C` | Quit |

### Command Examples

```bash
# Open browser for recent commands
cf

# Search for all git commands
cf git

# Search for commands with "docker compose"
cf "docker compose"

# CLI search (no TUI)
cfs kubernetes

# Search within current directory only (programmatic)
python3 cmd_finder.py
```

## Architecture

### Components

1. **cmd_history.py**: Core database layer
   - SQLite-based storage
   - CRUD operations for commands
   - Statistics and analytics

2. **cmd_finder.py**: Interactive TUI application
   - Built with Textual framework
   - Real-time search and filtering
   - Clipboard integration

3. **shell_integration.sh**: Shell hooks
   - Bash `PROMPT_COMMAND` integration
   - Zsh `precmd` hook integration
   - Command recording automation

### Data Storage

Commands are stored in `~/.cmd-finder/history.db` with this schema:

```sql
CREATE TABLE commands (
    id INTEGER PRIMARY KEY,
    command TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    cwd TEXT,
    exit_code INTEGER,
    session_id TEXT,
    shell TEXT,
    hostname TEXT
)
```

### Database Location
- Default: `~/.cmd-finder/history.db`
- Automatically created on first run
- Uses WAL journal mode for concurrent access
- FTS5 index auto-maintained via triggers
- Portable (can be backed up/synced)

### Upgrading from an Older Version

If you already have a database with commands, rebuild the FTS index to enable fast search on existing data:

```bash
python3 -c "from cmd_history import CommandHistoryDB; db = CommandHistoryDB(); db.rebuild_fts_index(); db.close()"
```

This only needs to be run once. New commands are automatically indexed.

## Configuration

### Customizing Behavior

Edit `cmd_history.py` to customize:

**Change tracked commands**:
```python
# In add_command(), modify this line to skip different commands:
if not command or command.strip() in ['', 'ls', 'clear', 'exit']:
    return -1
```

**Change history retention**:
```python
# Add to your shell config to clean old entries
python3 -c "from cmd_history import CommandHistoryDB; CommandHistoryDB().delete_old_commands(days=30)"
```

### Advanced Shell Integration

**Replace Ctrl+R** with Command Finder (optional):

For **Bash**, add to `~/.bashrc`:
```bash
bind -x '"\C-r": cf'
```

For **Zsh**, add to `~/.zshrc`:
```bash
bindkey -s '^R' 'cf\n'
```

## Troubleshooting

### TUI not working?
The tool falls back to CLI mode if Textual is not available:
```bash
pip3 install textual rich
```

### Commands not being tracked?
1. Check shell integration is loaded:
   ```bash
   type cf  # Should show "cf is a function"
   ```

2. Reload shell config:
   ```bash
   source ~/.bashrc  # or ~/.zshrc
   ```

3. Check permissions:
   ```bash
   ls -la ~/.cmd-finder/
   ```

### Database issues?
Reset the database:
```bash
rm ~/.cmd-finder/history.db
# Will be recreated on next command
```

## Privacy & Security

- Commands starting with a **space** are NOT tracked (standard shell privacy)
- All data is stored locally (no cloud/network access)
- Database is only readable by your user
- No sensitive data is collected beyond command text

To avoid tracking sensitive commands:
```bash
 my-secret-command    # Leading space prevents tracking
```

## Performance

- FTS5 full-text search index for sub-millisecond queries
- SQLite WAL mode eliminates write contention across terminals
- Database uses B-tree indexes for fast queries
- Supports 100k+ commands without slowdown
- Async recording (doesn't block your shell)
- Minimal memory footprint (< 50MB)

## Comparison with Alternatives

| Feature | Command Finder | `history` | `fzf + history` |
|---------|----------------|-----------|-----------------|
| Persistent across sessions | ✅ | ❌ | ❌ |
| Fuzzy search | ✅ | ❌ | ✅ |
| Directory tracking | ✅ | ❌ | ❌ |
| Exit code tracking | ✅ | ❌ | ❌ |
| Statistics | ✅ | ❌ | ❌ |
| Cross-shell | ✅ | ❌ | Partial |
| Modern TUI | ✅ | ❌ | Partial |

## Examples

### Finding Complex Commands

You remember running a Docker command but can't recall the exact syntax:

```bash
cf docker
# Type "compose up"
# Navigate to: docker-compose up -d --build
# Press Enter to copy
```

### Debugging Failed Commands

Find commands that failed:
```python
from cmd_history import CommandHistoryDB
db = CommandHistoryDB()
failed = db.conn.execute(
    "SELECT command, exit_code FROM commands WHERE exit_code != 0 ORDER BY timestamp DESC LIMIT 10"
).fetchall()
```

### Analytics

Use the built-in stats tool:
```bash
python3 cmd_stats.py --stats           # Overall statistics
python3 cmd_stats.py --top 20          # Top 20 most used commands
python3 cmd_stats.py --failures        # Recent failed commands
python3 cmd_stats.py --dirs 10         # Top 10 most active directories
python3 cmd_stats.py --time            # Command distribution by hour
python3 cmd_stats.py --all             # All reports combined
python3 cmd_stats.py --export out.csv --format csv  # Export to CSV
python3 cmd_stats.py --clean 90        # Delete commands older than 90 days
```

## Development

### Project Structure
```
cmd-finder/
├── src/cmd_finder/            # Python package
│   ├── __init__.py            # Package version
│   ├── cmd_history.py         # Database layer (SQLite + FTS5)
│   ├── tui.py                 # TUI application
│   ├── simple.py              # Lightweight paginated browser
│   ├── stats.py               # Analytics and management CLI
│   └── import_history.py      # Import existing shell history
├── share/cmd-finder/
│   └── shell_integration.sh   # Shell hooks (Bash/Zsh)
├── Formula/
│   └── cmd-finder.rb          # Homebrew formula
├── pyproject.toml             # Package metadata & entry points
├── install.sh                 # Manual installation script
├── requirements.txt           # Python dependencies
└── README.md                  # Documentation
```

### Running Tests

```bash
# Test database operations
python3 cmd_history.py "test command"

# Test TUI
python3 cmd_finder.py

# Test CLI mode
python3 cmd_finder.py git
```

### Contributing

This is a personal utility, but feel free to fork and customize!

## Roadmap

Future enhancements:
- [ ] Cloud sync support (optional)
- [ ] Command categorization/tagging
- [x] Export to various formats (CSV, JSON) - via `cmd_stats.py --export`
- [ ] Command aliases and snippets
- [ ] Team sharing (optional)
- [ ] Machine learning for command suggestions
- [ ] Integration with oh-my-zsh / oh-my-bash

## License

This is free and unencumbered software released into the public domain.

## Credits

Built with:
- [Textual](https://textual.textualize.io/) - Modern TUI framework
- [Rich](https://rich.readthedocs.io/) - Beautiful terminal formatting
- SQLite - Embedded database

---

**Author**: Built by a 20-year veteran software developer who was tired of pressing ↑ too many times.

**Version**: 1.1.0

**Last Updated**: February 2026
