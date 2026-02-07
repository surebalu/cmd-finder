# Command Finder - Complete Usage Guide

## 📚 Table of Contents
1. [Quick Start](#quick-start)
2. [The Three Commands](#the-three-commands)
3. [How It Works](#how-it-works)
4. [Search Tips](#search-tips)
5. [Real Examples](#real-examples)

---

## 🚀 Quick Start

After installation, you have **3 commands** available:

| Command | Best For | Description |
|---------|----------|-------------|
| `cfi` | **Daily use** | Simple numbered list - always works |
| `cf` | Advanced users | Beautiful TUI interface (may hang in some terminals) |
| `cfs` | Quick lookups | Just shows results, doesn't insert |

**Recommendation**: Start with `cfi` - it's the most reliable!

---

## 🎯 The Three Commands

### 1. `cfi` - Simple Interactive Mode ⭐ RECOMMENDED

**What it does:**
- Shows a numbered list of commands
- You type a number
- That command appears in your terminal ready to run

**Usage:**
```bash
cfi                    # Show recent commands
cfi docker             # Search for "docker" commands
cfi "git commit"       # Search for exact phrase
```

**Example Flow:**
```bash
$ cfi docker

╔══════════════════════════════════════════════════════════════════╗
║                      COMMAND FINDER                              ║
╚══════════════════════════════════════════════════════════════════╝

🔍 Search: 'docker'
📊 Found 3 matching commands

  1. [01-27 00:55] docker ps -a
     .../cmd-finder
  2. [01-27 00:55] docker-compose up -d
     .../cmd-finder
  3. [01-27 00:55] docker system prune -a
     .../cmd-finder

──────────────────────────────────────────────────────────────────
💡 TIP: Type a number to insert that command into your terminal
──────────────────────────────────────────────────────────────────

Enter number (or press Enter to cancel): 2
```

Then `docker-compose up -d` appears in your terminal!

---

### 2. `cf` - Interactive TUI Mode

**What it does:**
- Opens a beautiful full-screen interface
- Real-time fuzzy search as you type
- Arrow keys to navigate
- Enter to select

**Usage:**
```bash
cf                     # Open browser
cf git                 # Pre-filtered for "git"
```

**Keyboard Shortcuts:**
- `Type` - Search/filter
- `↑/↓` - Navigate
- `Enter` - Copy command and exit
- `Esc` - Clear search
- `q` - Quit

**⚠️ Warning**: May hang in Cursor's integrated terminal. Use `cfi` if this happens.

---

### 3. `cfs` - CLI Search Mode

**What it does:**
- Displays matching commands in text format
- No interaction, just shows results
- Good for quick lookups

**Usage:**
```bash
cfs docker             # Show docker commands
cfs git                # Show git commands
```

**Output Example:**
```
Command Finder - CLI Mode
============================================================
Searching for: docker

  1. [01-27 00:55] docker ps -a
     /Users/you/project
  2. [01-27 00:55] docker-compose up -d
     /Users/you/project
```

---

## 🔍 How It Works

### Automatic Tracking

Every command you run is automatically saved:
```bash
$ docker ps
$ git status
$ npm install
# All three are now in the database!
```

### What Gets Saved

For each command:
- ✅ The command text
- ✅ When you ran it (timestamp)
- ✅ Which directory you were in
- ✅ Exit code (did it succeed?)
- ✅ Which terminal session

### What Doesn't Get Saved

- ❌ Commands starting with a space (privacy feature)
- ❌ Simple commands like `ls`, `clear`, `exit`
- ❌ Empty commands

**Privacy Example:**
```bash
$ echo "public"       # Saved
$  echo "secret"      # NOT saved (leading space)
```

---

## 🎯 Search Tips

### 1. Simple Search
```bash
cfi docker            # Finds: docker ps, docker-compose, etc.
cfi git               # Finds: git status, git push, etc.
cfi ssh               # Finds all SSH commands
```

### 2. Multi-Word Search
```bash
cfi "git commit"      # Finds commands with both words
cfi "npm run"         # Finds: npm run dev, npm run build, etc.
```

### 3. Partial Matching

The search finds commands containing your text ANYWHERE:

```bash
cfi compose
# Finds:
# - docker-compose up -d
# - docker-compose logs -f
# - docker-compose down
```

### 4. Case Insensitive

```bash
cfi GIT        # Same as: cfi git
cfi Docker     # Same as: cfi docker
```

### 5. Recent vs. Search

```bash
cfi            # Shows 100 most recent commands
cfi docker     # Shows 100 most recent "docker" commands
```

---

## 💡 Real Examples

### Example 1: Find That Long Docker Command

You ran a complex docker-compose command yesterday:

```bash
$ cfi compose

  1. [01-26 14:23] docker-compose up -d --build --force-recreate
  2. [01-26 10:15] docker-compose logs -f web
  3. [01-25 16:40] docker-compose down -v

Enter number: 1
```

Result: `docker-compose up -d --build --force-recreate` ready to run!

---

### Example 2: Find SSH Commands

You have multiple SSH commands but forget the exact syntax:

```bash
$ cfi ssh

  1. [01-27 09:15] ssh -i key.pem user@server.com
  2. [01-26 18:30] ssh -L 8080:localhost:8080 jumphost
  3. [01-25 14:22] ssh -N -f -L 3306:localhost:3306 dbserver

Enter number: 1
```

---

### Example 3: Find AWS Commands

Ran an AWS CLI command a week ago:

```bash
$ cfi "aws s3"

  1. [01-20 11:45] aws s3 sync ./local s3://my-bucket/
  2. [01-19 09:30] aws s3 ls s3://bucket-name/
  3. [01-18 16:15] aws s3 cp file.txt s3://bucket/path/

Enter number: 2
```

---

### Example 4: Find by Directory

You want commands you ran in a specific project:

```bash
$ cfi terraform

  1. [01-27 10:30] terraform plan
     .../my-infrastructure
  2. [01-27 10:35] terraform apply --auto-approve
     .../my-infrastructure
  3. [01-26 15:20] terraform state list
     .../my-infrastructure
```

---

## 🛠️ Advanced Usage

### Combine with Other Tools

```bash
# Use with xargs
cfi docker | xargs echo "Running:"

# Use in scripts
LAST_CMD=$(cfi docker)
```

### View Statistics

```bash
python3 cmd_stats.py --stats       # Overall stats
python3 cmd_stats.py --top 20      # Top 20 commands
python3 cmd_stats.py --all         # Full report
```

### Export History

```bash
python3 cmd_stats.py --export my-commands.txt
python3 cmd_stats.py --export commands.csv --format csv
```

---

## 🔧 Troubleshooting

### Search Returns Too Many Results

Make your search more specific:

```bash
# Too broad:
cfi git               # Returns 100 results

# More specific:
cfi "git commit"      # Returns only git commit commands
cfi "git push origin" # Even more specific
```

### Can't Find a Command

1. **Check if it was recorded:**
   ```bash
   cfi               # Look through recent commands
   ```

2. **Try partial search:**
   ```bash
   cfi docker        # Instead of full command
   ```

3. **Check database:**
   ```bash
   sqlite3 ~/.cmd-finder/history.db "SELECT COUNT(*) FROM commands;"
   ```

### Command Not Being Inserted

If the numbered selection doesn't insert the command:

1. The command IS on your clipboard (use Cmd+V to paste)
2. Try typing the number again
3. Use `cfs` to just view the command

---

## 📊 Comparison Guide

| Scenario | Use This Command | Why |
|----------|------------------|-----|
| Daily command lookup | `cfi` | Simple, reliable, always works |
| Need to browse many results | `cf` | Full TUI, better for navigation |
| Quick check what command was | `cfs` | Fast, no interaction needed |
| In SSH session | `cfi` | More compatible than `cf` |
| In Cursor terminal | `cfi` | TUI may hang |
| In iTerm2 / Terminal.app | `cf` | TUI works great |

---

## 🎓 Pro Tips

1. **Make it a habit**: Instead of pressing ↑ repeatedly, use `cfi`

2. **Search by tool**:
   ```bash
   cfi kubectl
   cfi terraform
   cfi aws
   ```

3. **Use quotes for phrases**:
   ```bash
   cfi "npm run"
   cfi "git commit -m"
   ```

4. **Review before running**: The command appears in your terminal but doesn't execute - you can edit it first!

5. **Privacy**: Prefix commands with space to not track them:
   ```bash
    aws configure set aws_secret_access_key SECRET
   ```

---

## 📝 Summary

**For 95% of use cases:**
```bash
cfi                   # Browse recent commands
cfi <search>          # Find specific commands
```

**That's it!** Simple, fast, effective.

The numbered selection system means:
1. You see a list
2. You type a number
3. That command appears in your terminal
4. You press Enter to run it (or edit it first)

**Happy commanding! 🚀**
