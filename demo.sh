#!/bin/bash
# Demo script to test Command Finder functionality
# This adds some sample commands to your history for testing

echo "Command Finder Demo"
echo "==================="
echo ""
echo "This script will add some sample commands to your history"
echo "so you can immediately test the command finder."
echo ""
read -p "Press Enter to continue or Ctrl+C to cancel..."

# Get the directory where this script lives
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CMD_HISTORY_PY="${SCRIPT_DIR}/cmd_history.py"

# Sample commands to add
SAMPLE_COMMANDS=(
    "git clone https://github.com/user/repo.git"
    "git status"
    "git add ."
    "git commit -m 'Initial commit'"
    "git push origin main"
    "docker ps -a"
    "docker-compose up -d"
    "docker-compose logs -f"
    "docker system prune -a"
    "npm install"
    "npm run dev"
    "npm run build"
    "npm test"
    "python -m venv venv"
    "source venv/bin/activate"
    "pip install -r requirements.txt"
    "pytest tests/"
    "kubectl get pods"
    "kubectl logs -f pod-name"
    "kubectl describe service my-service"
    "curl -X GET https://api.example.com/endpoint"
    "ssh user@hostname"
    "rsync -avz source/ destination/"
    "find . -name '*.py' -type f"
    "grep -r 'TODO' ."
    "sed 's/old/new/g' file.txt"
    "awk '{print \$1}' data.txt"
    "tar -czf archive.tar.gz directory/"
    "tar -xzf archive.tar.gz"
    "mysql -u root -p database_name"
    "pg_dump database_name > backup.sql"
    "redis-cli keys '*'"
    "aws s3 ls s3://bucket-name/"
    "terraform init"
    "terraform plan"
    "terraform apply"
    "ansible-playbook playbook.yml"
    "make clean && make build"
    "go test ./..."
    "cargo build --release"
    "mvn clean install"
    "gradle build"
)

echo ""
echo "Adding sample commands to database..."
echo ""

# Add commands with varying timestamps
for cmd in "${SAMPLE_COMMANDS[@]}"; do
    python3 "$CMD_HISTORY_PY" "$cmd" 2>/dev/null
    echo "  ✓ $cmd"
done

echo ""
echo "Done! Added ${#SAMPLE_COMMANDS[@]} sample commands."
echo ""
echo "Now try these commands:"
echo ""
echo "  cf              - Open interactive browser"
echo "  cf git          - Search for git commands"
echo "  cf docker       - Search for docker commands"
echo "  cfs npm         - CLI search for npm commands"
echo ""
echo "  python3 cmd_stats.py --all    - View detailed statistics"
echo ""
