#!/bin/bash
# Command Finder Installation Script (Manual Install)
# For Homebrew install, use: brew tap surebalu/cmd-finder && brew install cmd-finder

set -e

echo "========================================="
echo "Command Finder Installation"
echo "========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Detect the current directory
INSTALL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Installation directory: ${INSTALL_DIR}"
echo ""

# Check Python version
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed${NC}"
    echo "Please install Python 3.9 or higher"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo -e "${GREEN}✓ Python ${PYTHON_VERSION} found${NC}"
echo ""

# Check pip
if ! command -v pip3 &> /dev/null; then
    echo -e "${YELLOW}Warning: pip3 not found, attempting to use python3 -m pip${NC}"
    PIP_CMD="python3 -m pip"
else
    PIP_CMD="pip3"
fi

# Install as a Python package
echo "Installing cmd-finder package..."
if ${PIP_CMD} install -e "${INSTALL_DIR}" --user; then
    echo -e "${GREEN}✓ Package installed${NC}"
else
    echo -e "${YELLOW}Warning: Could not install package, falling back to dependencies only${NC}"
    ${PIP_CMD} install -r "${INSTALL_DIR}/requirements.txt" --user
fi
echo ""

# Detect shell
SHELL_NAME=$(basename "$SHELL")
echo "Detected shell: ${SHELL_NAME}"
echo ""

# Determine shell config file
if [[ "$SHELL_NAME" == "bash" ]]; then
    SHELL_RC="$HOME/.bashrc"
    # On macOS, also check .bash_profile
    if [[ "$OSTYPE" == "darwin"* ]] && [[ -f "$HOME/.bash_profile" ]]; then
        SHELL_RC="$HOME/.bash_profile"
    fi
elif [[ "$SHELL_NAME" == "zsh" ]]; then
    SHELL_RC="$HOME/.zshrc"
else
    echo -e "${YELLOW}Warning: Unsupported shell (${SHELL_NAME})${NC}"
    echo "Please manually source share/cmd-finder/shell_integration.sh in your shell config"
    exit 0
fi

echo "Shell config file: ${SHELL_RC}"
echo ""

# Add integration to shell config
INTEGRATION_LINE="source \"${INSTALL_DIR}/share/cmd-finder/shell_integration.sh\""

if grep -Fq "cmd-finder/shell_integration.sh" "$SHELL_RC" 2>/dev/null; then
    echo -e "${YELLOW}Integration already present in ${SHELL_RC}${NC}"
else
    echo "Adding integration to ${SHELL_RC}..."

    # Create backup
    cp "$SHELL_RC" "${SHELL_RC}.backup.$(date +%Y%m%d_%H%M%S)"

    # Add integration
    echo "" >> "$SHELL_RC"
    echo "# Command Finder - Added by install.sh on $(date)" >> "$SHELL_RC"
    echo "$INTEGRATION_LINE" >> "$SHELL_RC"

    echo -e "${GREEN}✓ Integration added to ${SHELL_RC}${NC}"
    echo -e "${GREEN}✓ Backup created${NC}"
fi
echo ""

# Create database directory
mkdir -p "$HOME/.cmd-finder"
echo -e "${GREEN}✓ Database directory created${NC}"
echo ""

echo "========================================="
echo -e "${GREEN}Installation Complete!${NC}"
echo "========================================="
echo ""
echo "To start using Command Finder:"
echo "  1. Restart your terminal or run: source ${SHELL_RC}"
echo "  2. Use 'cf' to open the interactive command finder"
echo "  3. Use 'cfs <query>' to search from command line"
echo ""
echo "Commands will be automatically tracked from now on."
echo ""
echo "Examples:"
echo "  cf                    # Open interactive browser"
echo "  cf git                # Open browser filtered by 'git'"
echo "  cfs docker            # Search for 'docker' commands (CLI mode)"
echo ""
echo "In the interactive browser:"
echo "  - Type to search"
echo "  - Use arrow keys to navigate"
echo "  - Press Enter to copy command"
echo "  - Press ESC to clear search"
echo "  - Press q to quit"
echo ""
echo "Database location: ~/.cmd-finder/history.db"
echo ""
