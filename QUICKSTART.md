# Quick Start Guide

Get up and running with Command Finder in 2 minutes!

## Step 1: Install (30 seconds)

```bash
cd /Users/sbalu/Documents/Surendra-Personal/codebase/cmd-finder
./install.sh
```

## Step 2: Restart Terminal (10 seconds)

Close and reopen your terminal, or run:
```bash
source ~/.bashrc  # or ~/.zshrc for zsh users
```

## Step 3: Start Using (Immediately!)

You're done! Commands are now being tracked automatically.

### Try it out:

1. **Run some commands**:
```bash
ls -la
git status
docker ps
npm install
```

2. **Open the finder**:
```bash
cf
```

3. **Search in the interactive browser**:
- Type `git` to filter
- Use arrow keys to navigate
- Press Enter to copy a command
- Press `q` to quit

## Daily Usage

### Most Common Workflows

**Workflow 1: Find that command you ran yesterday**
```bash
cf                    # Opens browser with recent commands
# Type to search
# Press Enter to copy
```

**Workflow 2: Search for specific tool commands**
```bash
cf docker            # Show only docker commands
cf git               # Show only git commands
cf "npm install"     # Search for exact phrase
```

**Workflow 3: Quick CLI search**
```bash
cfs kubectl          # Lists matching commands without TUI
```

## Keyboard Shortcuts in TUI

| What you want to do | Press |
|---------------------|-------|
| Search | Just start typing |
| Clear search | `Esc` |
| Navigate | `↑` `↓` arrows |
| Copy & exit | `Enter` |
| Refresh | `Ctrl+R` |
| Quit | `q` or `Ctrl+C` |

## Tips & Tricks

### 1. Muscle Memory: Replace Ctrl+R
If you're used to Ctrl+R for reverse search, make Command Finder respond to it:

**Bash** - Add to `~/.bashrc`:
```bash
bind -x '"\C-r": cf'
```

**Zsh** - Add to `~/.zshrc`:
```bash
bindkey -s '^R' 'cf\n'
```

### 2. Private Commands
Start a command with a space to prevent tracking:
```bash
 aws configure --profile secret    # Not tracked!
```

### 3. Quick Stats
See your most-used commands:
```bash
python3 cmd_history.py
```

### 4. Search by Context
The browser shows the directory where each command was run, helping you remember context.

## What Gets Tracked?

✅ **Tracked:**
- All commands you type
- Working directory
- Timestamp
- Exit code (success/failure)
- Shell session

❌ **NOT Tracked:**
- Commands starting with space
- Empty commands
- Common clutter: `ls`, `clear`, `exit`

## Where is Data Stored?

```
~/.cmd-finder/history.db
```

This is a SQLite database that you can:
- Backup
- Sync across machines (Dropbox, etc.)
- Query with SQL tools
- Delete to start fresh

## Troubleshooting

**Problem: `cf` command not found**
```bash
# Reload shell config
source ~/.bashrc  # or ~/.zshrc
```

**Problem: TUI looks broken**
```bash
# Install dependencies
pip3 install textual rich
```

**Problem: Commands not being saved**
```bash
# Check if function is loaded
type cf

# Check database
ls -la ~/.cmd-finder/
```

## Next Steps

- Read the full [README.md](README.md) for advanced features
- Customize tracking behavior in `cmd_history.py`
- Set up Ctrl+R replacement for seamless workflow

## Need Help?

1. Check the [README.md](README.md)
2. Run `cf` and try the interactive help
3. Inspect the scripts - they're well-commented!

---

**That's it! You're now a Command Finder power user. Happy commanding! 🚀**
