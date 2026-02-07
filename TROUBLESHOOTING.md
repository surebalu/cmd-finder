# Troubleshooting Guide

## Problem: `cf` command makes terminal unresponsive

### Quick Fix - Use the Simple Version

Instead of `cf`, use **`cfi`** (Command Finder Interactive - simple mode):

```bash
cfi              # Simple numbered list
cfi git          # Search for git commands
```

The `cfi` command:
- Works in any terminal
- No complex TUI
- Simple numbered selection
- 100% reliable

### How to use `cfi`:

1. Type `cfi` (or `cfi search-term`)
2. You'll see a numbered list of commands
3. Type the number of the command you want
4. Press Enter
5. The command appears in your terminal

Example:
```bash
$ cfi docker

=== Command Finder ===
Search: docker
Found 3 commands

  1. [01-27 00:55] docker ps -a
     .../cmd-finder
  2. [01-27 00:55] docker-compose up -d
     .../cmd-finder
  3. [01-27 00:55] docker-compose logs -f
     .../cmd-finder

Enter number (or press Enter to cancel): 2
```

Then `docker-compose up -d` appears in your command line!

## Problem: TUI (`cf`) hangs or freezes

### Root Causes:

1. **Terminal compatibility** - Some terminals don't work well with Textual
2. **tmux/screen issues** - TUI apps can have issues in terminal multiplexers
3. **SSH sessions** - Remote sessions may not support full TUI features
4. **Cursor integration** - The Cursor editor's terminal integration might conflict

### Solutions:

#### Solution 1: Use `cfi` instead (Recommended)

```bash
cfi              # Always works, no TUI
```

#### Solution 2: Use CLI search mode

```bash
cfs docker       # Shows results in simple text format
```

#### Solution 3: Fix the TUI

If you really want the TUI to work:

1. **Check your terminal**:
   ```bash
   echo $TERM
   # Should be: xterm-256color or similar
   ```

2. **Try in a basic terminal**:
   - Open Terminal.app (not Cursor's integrated terminal)
   - Try `cf` there

3. **Check Textual version**:
   ```bash
   pip show textual
   # Update if needed: pip install --upgrade textual
   ```

4. **Kill stuck processes**:
   ```bash
   ps aux | grep cmd_finder
   kill <PID>
   ```

#### Solution 4: Disable TUI completely

Edit `shell_integration.sh` and change the `cf` function to use the simple version:

```bash
# Replace the cf function with:
cf() {
    cfi "$@"
}
```

Then reload:
```bash
source ~/.zshrc
```

## Problem: Commands not being tracked

### Check if shell integration is loaded:

```bash
type cf
# Should show: "cf is a function"
```

If not:
```bash
source ~/.zshrc  # or ~/.bashrc
```

### Check database:

```bash
ls -la ~/.cmd-finder/
sqlite3 ~/.cmd-finder/history.db "SELECT COUNT(*) FROM commands;"
```

### Manually test recording:

```bash
python3 cmd_history.py "test command"
cfi  # Should show "test command"
```

## Problem: `timeout` command not found

If you get "timeout: command not found", install it:

```bash
brew install coreutils
```

Or edit `shell_integration.sh` and remove the `timeout 60` part:

```bash
selected_cmd=$(python3 "${CMD_FINDER_PY}" "$@" 2>/dev/null)
```

## Problem: Permission denied

Make scripts executable:

```bash
chmod +x cmd_history.py cmd_finder.py cf_simple.py cmd_stats.py
```

## Problem: Database locked

If you get "database is locked" errors:

```bash
# Close all terminals using cmd-finder
# Then:
rm ~/.cmd-finder/history.db-journal

# Or restart from scratch:
rm -rf ~/.cmd-finder/
# Database will be recreated on next command
```

## Recommended Setup for Maximum Reliability

Add this to your `~/.zshrc`:

```bash
# Load Command Finder
source /path/to/cmd-finder/shell_integration.sh

# Use simple mode by default (more reliable)
alias cf='cfi'
```

This way:
- `cf` uses the simple, reliable mode
- `cfs` for quick CLI searches
- Original TUI still available if you source the function directly

## Still Having Issues?

1. **Check Python version**:
   ```bash
   python3 --version
   # Should be 3.7 or higher
   ```

2. **Check dependencies**:
   ```bash
   pip3 list | grep -E "(textual|rich)"
   ```

3. **Try the demo**:
   ```bash
   ./demo.sh
   cfi  # Should show demo commands
   ```

4. **Check logs**:
   ```bash
   python3 cmd_finder.py 2>&1 | head -20
   ```

## Emergency: Reset Everything

```bash
# Remove database
rm -rf ~/.cmd-finder/

# Remove shell integration
vi ~/.zshrc  # Remove the "source cmd-finder..." line
source ~/.zshrc

# Reinstall
cd /path/to/cmd-finder
./install.sh
```

## Best Practices

### For maximum reliability:
- Use `cfi` for interactive selection
- Use `cfs <search>` for quick searches
- Use `python3 cmd_stats.py --all` for analytics

### For the best experience:
- Use `cf` in Terminal.app (native macOS terminal)
- Avoid using `cf` in tmux/screen
- Avoid using `cf` in Cursor's integrated terminal
- Use `cf` in iTerm2 (works well)

---

**Bottom line**: If `cf` doesn't work, just use `cfi` - it's simpler, faster, and 100% reliable!
