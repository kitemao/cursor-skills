#!/bin/bash
# One-time configuration for easy GitHub publishing

set -e

echo "=========================================="
echo "Configure Git Publish"
echo "=========================================="

# Check directory
if [ ! -f "SKILL.md" ] && [ ! -d "skills" ]; then
    echo "✗ Error: Please run from cursor-skills root"
    exit 1
fi

# Check Git
if ! command -v git &> /dev/null; then
    echo "✗ Git not found. Please install Git first."
    exit 1
fi

# Configure git user if needed
if [ -z "$(git config user.name)" ] || [ -z "$(git config user.email)" ]; then
    echo ""
    echo "Configuring Git user..."

    if [ -z "$(git config user.name)" ]; then
        read -p "Your name: " name
        git config user.name "$name"
    fi

    if [ -z "$(git config user.email)" ]; then
        read -p "Your email: " email
        git config user.email "$email"
    fi
fi

# Check GitHub CLI
if command -v gh &> /dev/null; then
    echo ""
    echo "✓ GitHub CLI found"

    # Check login
    if gh auth status &> /dev/null; then
        echo "✓ Already logged in to GitHub"

        # Get username
        USERNAME=$(gh api user -q .login 2>/dev/null || echo "")

        if [ -n "$USERNAME" ]; then
            echo ""
            echo "Configuring git publish for user: $USERNAME"

            # Create the publish alias
            git config alias.publish "!gh repo create cursor-skills --public --description \"A collection of useful Cursor/Claude skills\" --source=. --remote=origin --push 2>/dev/null || git push -u origin main"

            echo ""
            echo "✓ Configuration complete!"
            echo ""
            echo "You can now run:"
            echo "  git publish"
            echo ""
            echo "This will automatically:"
            echo "1. Create GitHub repo (if not exists)"
            echo "2. Push current code"
            echo ""

            # Offer to run now
            read -p "Run git publish now? (y/n) " answer
            if [ "$answer" = "y" ] || [ "$answer" = "Y" ]; then
                echo ""
                git publish
            fi
        fi
    else
        echo ""
        echo "⊘ Not logged in to GitHub"
        echo "Please run: gh auth login"
        echo ""
        read -p "Run 'gh auth login' now? (y/n) " answer
        if [ "$answer" = "y" ] || [ "$answer" = "Y" ]; then
            gh auth login
            # Re-run this script
            exec "$0"
        fi
    fi
else
    echo ""
    echo "⊘ GitHub CLI not found"
    echo ""
    echo "To enable 'git publish', install GitHub CLI:"
    echo ""
    echo "  macOS:  brew install gh"
    echo "  Linux:  See https://github.com/cli/cli#installation"
    echo ""
    echo "Or use manual method:"
    echo "1. Create repo at https://github.com/new"
    echo "2. Run: git remote add origin https://github.com/YOUR_USERNAME/cursor-skills.git"
    echo "3. Run: git push -u origin main"
fi
