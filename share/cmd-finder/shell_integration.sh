#!/bin/bash
# Command Finder Shell Integration
# Source this file in your ~/.bashrc or ~/.zshrc
#
# Works in two modes:
#   1. Homebrew install: uses entry-point commands on PATH (cmd-finder, cmd-finder-record, etc.)
#   2. Manual install: uses python3 with script paths (auto-detected from this file's location)

# Detect mode: if cmd-finder-record is on PATH, use Homebrew-style commands
if command -v cmd-finder-record &>/dev/null; then
    _CMD_FINDER_MODE="brew"
else
    # Manual install: determine the directory where this script lives
    if [[ -n "$BASH_VERSION" ]]; then
        CMD_FINDER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    elif [[ -n "$ZSH_VERSION" ]]; then
        CMD_FINDER_DIR="$(cd "$(dirname "${(%):-%x}")" && pwd)"
    else
        CMD_FINDER_DIR="$(cd "$(dirname "$0")" 2>/dev/null && pwd)"
    fi

    # For share/cmd-finder/ layout, the Python scripts are two levels up in src/
    # But for flat layout (legacy), they're in the same directory
    if [[ -f "$CMD_FINDER_DIR/../../src/cmd_finder/cmd_history.py" ]]; then
        _CMD_FINDER_PYTHON_DIR="$CMD_FINDER_DIR/../../src/cmd_finder"
    elif [[ -f "$CMD_FINDER_DIR/cmd_history.py" ]]; then
        _CMD_FINDER_PYTHON_DIR="$CMD_FINDER_DIR"
    else
        echo "Warning: Could not detect cmd-finder Python scripts. Set CMD_FINDER_DIR manually." >&2
        return 1 2>/dev/null || exit 1
    fi

    _CMD_FINDER_MODE="manual"

    # Make sure Python scripts are executable
    chmod +x "${_CMD_FINDER_PYTHON_DIR}/cmd_history.py" 2>/dev/null
fi

# Function to record command to history
_cmd_finder_record() {
    local exit_code=$?
    local last_cmd=$(history 1 | sed 's/^[ ]*[0-9]*[ ]*//' | head -1)

    # Skip if command is empty or starts with space (private)
    if [[ -n "$last_cmd" ]] && [[ ! "$last_cmd" =~ ^[[:space:]] ]]; then
        export CMD_EXIT_CODE=$exit_code
        if [[ "$_CMD_FINDER_MODE" == "brew" ]]; then
            (cmd-finder-record "$last_cmd" 2>/dev/null &)
        else
            (python3 "${_CMD_FINDER_PYTHON_DIR}/cmd_history.py" "$last_cmd" 2>/dev/null &)
        fi
    fi

    return $exit_code
}

# Helper: run a finder command, read selected command from temp file
_cmd_finder_run() {
    local tmpfile="${TMPDIR:-/tmp}/.cmd-finder-selection.$$"
    rm -f "$tmpfile"

    # Tell the Python script to write its result to this file
    CMD_FINDER_OUTPUT="$tmpfile" "$@"

    local selected_cmd=""
    if [[ -s "$tmpfile" ]]; then
        selected_cmd=$(<"$tmpfile")
    fi
    rm -f "$tmpfile"

    # If a command was selected, insert it into the command line
    if [[ -n "$selected_cmd" ]]; then
        if [[ -n "$BASH_VERSION" ]]; then
            READLINE_LINE="$selected_cmd"
            READLINE_POINT=${#READLINE_LINE}
        elif [[ -n "$ZSH_VERSION" ]]; then
            BUFFER="$selected_cmd"
            CURSOR=${#BUFFER}
        else
            echo "$selected_cmd"
        fi
    fi
}

# Function to launch the interactive TUI finder
cf() {
    if [[ "$_CMD_FINDER_MODE" == "brew" ]]; then
        _cmd_finder_run cmd-finder "$@"
    else
        _cmd_finder_run python3 "${_CMD_FINDER_PYTHON_DIR}/tui.py" "$@"
    fi
}

# Function to search command history from CLI (direct output, no capture)
cfs() {
    if [[ "$_CMD_FINDER_MODE" == "brew" ]]; then
        cmd-finder "$@"
    else
        python3 "${_CMD_FINDER_PYTHON_DIR}/tui.py" "$@"
    fi
}

# Simple reliable command finder (no TUI)
cfi() {
    if [[ "$_CMD_FINDER_MODE" == "brew" ]]; then
        _cmd_finder_run cmd-finder-simple "$@"
    else
        _cmd_finder_run python3 "${_CMD_FINDER_PYTHON_DIR}/simple.py" "$@"
    fi
}

# Setup shell-specific hooks
if [[ -n "$BASH_VERSION" ]]; then
    # Bash integration
    if [[ -z "$PROMPT_COMMAND" ]]; then
        PROMPT_COMMAND="_cmd_finder_record"
    elif [[ "$PROMPT_COMMAND" != *"_cmd_finder_record"* ]]; then
        PROMPT_COMMAND="${PROMPT_COMMAND:+$PROMPT_COMMAND; }_cmd_finder_record"
    fi

elif [[ -n "$ZSH_VERSION" ]]; then
    # Zsh integration
    precmd() {
        _CMD_FINDER_INTERACTIVE=1
    }

    zshaddhistory() {
        local cmd="${1%%$'\n'}"

        if [[ "$_CMD_FINDER_INTERACTIVE" == "1" ]] && [[ -n "$cmd" ]] && [[ ! "$cmd" =~ ^[[:space:]] ]]; then
            if [[ "$_CMD_FINDER_MODE" == "brew" ]]; then
                (cmd-finder-record "$cmd" 2>/dev/null &)
            else
                (python3 "${_CMD_FINDER_PYTHON_DIR}/cmd_history.py" "$cmd" 2>/dev/null &)
            fi
        fi

        _CMD_FINDER_INTERACTIVE=0
        return 0
    }
fi

# Export functions for use in subshells (bash only)
if [[ -n "$BASH_VERSION" ]]; then
    export -f cf 2>/dev/null
    export -f cfs 2>/dev/null
    export -f cfi 2>/dev/null
fi

echo "Command Finder loaded!"
echo "  cf   - Interactive TUI browser (press 'q' to quit)"
echo "  cfi  - Simple numbered list (recommended if cf hangs)"
echo "  cfs  - CLI search mode"
