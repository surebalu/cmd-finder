# Testing Guide

Quick guide to test Command Finder before full installation.

## Pre-Installation Testing

### 1. Test Database Layer

```bash
# Test command recording
python3 cmd_history.py "echo 'Hello World'"
python3 cmd_history.py "ls -la /tmp"
python3 cmd_history.py "git status"

# Verify database was created
ls -la ~/.cmd-finder/
# Should show: history.db

# Query database directly
sqlite3 ~/.cmd-finder/history.db "SELECT command, timestamp FROM commands ORDER BY timestamp DESC LIMIT 5;"
```

### 2. Test CLI Mode (No Dependencies)

```bash
# Should work even without textual/rich installed
python3 cmd_finder.py

# Test search
python3 cmd_finder.py git
```

### 3. Test TUI Mode (Requires textual)

```bash
# Install dependencies first
pip3 install textual rich

# Launch interactive browser
python3 cmd_finder.py

# Test keyboard shortcuts:
# - Type to search
# - Arrow keys to navigate
# - ESC to clear
# - q to quit
```

### 4. Test Statistics Tool

```bash
# Overall stats
python3 cmd_stats.py --stats

# Top commands
python3 cmd_stats.py --top 10

# All reports
python3 cmd_stats.py --all
```

## Post-Installation Testing

### 1. Test Shell Integration

```bash
# After running install.sh and restarting terminal

# Check functions are loaded
type cf
type cfs
type _cmd_finder_record

# Should all show "is a function"
```

### 2. Test Automatic Tracking

```bash
# Run some test commands
echo "test 1"
date
whoami

# Check they were recorded
cf
# Should show these commands in the browser
```

### 3. Test Interactive Browser

```bash
# Open browser
cf

# Test search
# Type: echo
# Should filter to show only echo commands

# Test navigation
# Use arrow keys to move
# Press Enter on a command
# Should copy and exit
```

### 4. Test CLI Search

```bash
# Search from command line
cfs date

# Should list all commands containing "date"
```

## Demo Mode Testing

### Run Demo Script

```bash
# Add sample commands
./demo.sh

# This adds ~40 sample commands to test with
# Now try:
cf git
cf docker
cf npm
python3 cmd_stats.py --all
```

## Integration Testing

### Test Bash Integration

```bash
# In a bash shell:
bash

# Run a command
echo "testing bash"

# Check it was tracked
cf echo
# Should show "testing bash"
```

### Test Zsh Integration

```bash
# In a zsh shell:
zsh

# Run a command
echo "testing zsh"

# Check it was tracked
cf echo
# Should show "testing zsh"
```

## Stress Testing

### Test with Large History

```bash
# Add 1000 commands
for i in {1..1000}; do
    python3 cmd_history.py "test command $i"
done

# Test search performance
time python3 cmd_finder.py test
# Should complete in < 1 second

# Test statistics
time python3 cmd_stats.py --stats
# Should complete in < 1 second
```

### Test Database Performance

```bash
# Check database size
du -h ~/.cmd-finder/history.db

# Test query speed
time sqlite3 ~/.cmd-finder/history.db "SELECT COUNT(*) FROM commands;"

# Test indexed search
time sqlite3 ~/.cmd-finder/history.db "SELECT * FROM commands WHERE command LIKE '%git%' LIMIT 100;"
```

## Error Testing

### Test Error Handling

```bash
# Test with non-existent database
mv ~/.cmd-finder/history.db ~/.cmd-finder/history.db.backup
python3 cmd_finder.py
# Should create new database automatically

mv ~/.cmd-finder/history.db.backup ~/.cmd-finder/history.db

# Test with corrupted database
echo "garbage" > ~/.cmd-finder/test.db
python3 -c "from cmd_history import CommandHistoryDB; CommandHistoryDB('~/.cmd-finder/test.db')"
# Should handle error gracefully

# Test with empty command
python3 cmd_history.py ""
# Should skip (no error)

# Test with special characters
python3 cmd_history.py "echo 'test \"quotes\" and $vars'"
# Should handle correctly
```

## Cleanup Testing

### Test Database Cleanup

```bash
# Add old commands (manually set timestamps)
sqlite3 ~/.cmd-finder/history.db "INSERT INTO commands (command, timestamp) VALUES ('old command 1', datetime('now', '-100 days'));"
sqlite3 ~/.cmd-finder/history.db "INSERT INTO commands (command, timestamp) VALUES ('old command 2', datetime('now', '-200 days'));"

# Test cleanup
python3 cmd_stats.py --clean 90

# Verify old commands are gone
sqlite3 ~/.cmd-finder/history.db "SELECT COUNT(*) FROM commands WHERE timestamp < datetime('now', '-90 days');"
# Should return 0
```

## Export Testing

### Test Export Formats

```bash
# Test text export
python3 cmd_stats.py --export test.txt
cat test.txt
# Should show commands

# Test CSV export
python3 cmd_stats.py --export test.csv --format csv
cat test.csv
# Should show CSV format

# Test JSON export
python3 cmd_stats.py --export test.json --format json
cat test.json
# Should show JSON format

# Cleanup
rm -f test.txt test.csv test.json
```

## Privacy Testing

### Test Space Prefix

```bash
# Command with leading space (should NOT be tracked)
 echo "secret command"

# Command without space (should be tracked)
echo "public command"

# Check database
cf echo
# Should show "public command" but NOT "secret command"
```

## Uninstallation Testing

### Test Clean Uninstall

```bash
# Backup first
cp ~/.bashrc ~/.bashrc.backup  # or ~/.zshrc

# Remove integration line from shell config
sed -i.bak '/cmd-finder/d' ~/.bashrc  # or ~/.zshrc

# Remove database
rm -rf ~/.cmd-finder/

# Restart terminal
# cf command should not exist

# Restore if needed
mv ~/.bashrc.backup ~/.bashrc  # or ~/.zshrc
```

## Expected Results

### All Tests Pass If:

1. ✅ Database is created at `~/.cmd-finder/history.db`
2. ✅ Commands are recorded with metadata
3. ✅ TUI launches without errors
4. ✅ Search returns correct results
5. ✅ Statistics are calculated correctly
6. ✅ Export creates valid files
7. ✅ Shell integration works in bash and zsh
8. ✅ Privacy features work (space prefix)
9. ✅ Performance is acceptable (< 1s for searches)
10. ✅ Error handling is graceful

## Automated Test Script

```bash
#!/bin/bash
# Run all tests automatically

echo "Running Command Finder Tests..."
echo "================================"

PASS=0
FAIL=0

# Test 1: Database creation
python3 cmd_history.py "test command" 2>/dev/null
if [ -f ~/.cmd-finder/history.db ]; then
    echo "✓ Database creation"
    ((PASS++))
else
    echo "✗ Database creation"
    ((FAIL++))
fi

# Test 2: CLI mode
OUTPUT=$(python3 cmd_finder.py test 2>/dev/null)
if [ $? -eq 0 ]; then
    echo "✓ CLI mode"
    ((PASS++))
else
    echo "✗ CLI mode"
    ((FAIL++))
fi

# Test 3: Statistics
OUTPUT=$(python3 cmd_stats.py --stats 2>/dev/null)
if [ $? -eq 0 ]; then
    echo "✓ Statistics"
    ((PASS++))
else
    echo "✗ Statistics"
    ((FAIL++))
fi

# Add more tests...

echo ""
echo "Results: $PASS passed, $FAIL failed"

if [ $FAIL -eq 0 ]; then
    echo "All tests passed! ✓"
    exit 0
else
    echo "Some tests failed. ✗"
    exit 1
fi
```

## Continuous Testing

### Regular Checks

```bash
# Weekly: Check database size
du -h ~/.cmd-finder/history.db

# Monthly: Check performance
time cf test

# Quarterly: Clean old data
python3 cmd_stats.py --clean 90

# Yearly: Export backup
python3 cmd_stats.py --export ~/backups/commands-$(date +%Y).txt
```

## Troubleshooting Failed Tests

### If database tests fail:
- Check permissions: `ls -la ~/.cmd-finder/`
- Check SQLite: `sqlite3 --version`
- Check Python: `python3 --version`

### If TUI tests fail:
- Check dependencies: `pip3 list | grep textual`
- Check terminal: `echo $TERM`
- Try CLI mode instead

### If integration tests fail:
- Check shell config: `cat ~/.bashrc | grep cmd-finder`
- Check functions: `type cf`
- Re-source config: `source ~/.bashrc`

### If performance tests fail:
- Check database size: `du -h ~/.cmd-finder/history.db`
- Rebuild indexes: `sqlite3 ~/.cmd-finder/history.db "REINDEX;"`
- Clean old data: `python3 cmd_stats.py --clean 30`

---

**Testing Complete!** If all tests pass, you're ready to use Command Finder in production.
