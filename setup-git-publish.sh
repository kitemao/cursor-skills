#!/bin/bash
# Setup git publish command for easy GitHub publishing

set -e

echo "=========================================="
echo "Setup Git Publish Command"
echo "=========================================="

# Check if in correct directory
if [ ! -d "skills" ]; then
    echo "✗ Error: Please run from cursor-skills root directory"
    exit 1
fi

# Get GitHub username
echo ""
if [ -z "$GITHUB_USERNAME" ]; then
    read -p "Enter your GitHub username: " GITHUB_USERNAME
else
    echo "Using GITHUB_USERNAME: $GITHUB_USERNAME"
fi

# Configure git user if not set
if [ -z "$(git config user.name)" ]; then
    read -p "Enter your name for git config: " GIT_NAME
    git config user.name "$GIT_NAME"
fi

if [ -z "$(git config user.email)" ]; then
    read -p "Enter your email for git config: " GIT_EMAIL
    git config user.email "$GIT_EMAIL"
fi

# Create git alias for publish
echo ""
echo "Creating 'git publish' alias..."

# Method 1: Using gh CLI (if available)
if command -v gh &> /dev/null; then
    git config alias.publish '!gh repo create cursor-skills --public --description "A collection of useful Cursor/Claude skills" --source=. --remote=origin --push 2>/dev/null || git push -u origin main'
    echo "✓ Created alias using GitHub CLI"
else
    # Method 2: Using direct push with remote URL
    git config alias.publish '!git remote add origin "https://github.com/'$GITHUB_USERNAME'/cursor-skills.git" 2>/dev/null; git branch -M main; git push -u origin main'
    echo "✓ Created alias using HTTPS"
fi

# Also create some helpful aliases
git config alias.st status
git config alias.co checkout
git config alias.br branch
git config alias.ci commit
git config alias.lg "log --oneline --graph --all"

echo ""
echo "✓ Git aliases created:"
echo "  git publish  - Push to GitHub and create repo if needed"
echo "  git st       - Short for 'git status'"
echo "  git co       - Short for 'git checkout'"
echo "  git br       - Short for 'git branch'"
echo "  git ci       - Short for 'git commit'"
echo "  git lg       - Pretty log with graph"

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Now you can simply run:"
echo "  git publish"
echo ""
echo "This will:"
echo "1. Create GitHub repo (if using gh CLI)"
echo "2. Add remote origin"
echo "3. Push to main branch"
echo ""

# Check if gh CLI is installed
if ! command -v gh &> /dev/null; then
    echo "Note: GitHub CLI (gh) not found. For best experience, install it:"
    echo "  macOS: brew install gh"
    echo "  Linux: see https://github.com/cli/cli#installation"
    echo ""
    echo "With gh CLI, 'git publish' will auto-create the repo."
    echo "Without it, you need to manually create the repo first at:"
    echo "  https://github.com/new"
fi
