#!/bin/bash
# Push cursor-skills repository to GitHub

set -e

REPO_NAME="cursor-skills"
REPO_DESC="A collection of useful Cursor/Claude skills"

echo "=========================================="
echo "Push Cursor Skills Collection to GitHub"
echo "=========================================="

# Check directory
if [ ! -d "skills" ]; then
    echo "Error: Please run from cursor-skills root directory"
    exit 1
fi

# Git setup
if ! git rev-parse --git-dir > /dev/null 2>&1; then
    echo "Initializing Git..."
    git init
    git branch -m main
fi

# GitHub CLI method
if command -v gh &> /dev/null; then
    echo ""
    echo "✓ GitHub CLI found"

    if ! gh auth status &> /dev/null; then
        echo "Please login first: gh auth login"
        exit 1
    fi

    echo ""
    echo "Creating repository..."
    gh repo create "$REPO_NAME" \
        --public \
        --description "$REPO_DESC" \
        --source=. \
        --remote=origin \
        --push

    USERNAME=$(gh api user -q .login)
    echo ""
    echo "✓ Success!"
    echo ""
    echo "Repository: https://github.com/$USERNAME/$REPO_NAME"
    echo ""
    echo "Install skill with:"
    echo "  Install skill from https://github.com/$USERNAME/$REPO_NAME/tree/main/skills/tomato-novel-downloader"

else
    # Manual method
    echo ""
    echo "GitHub CLI not found. Manual steps:"
    echo ""
    echo "1. Go to https://github.com/new"
    echo "2. Enter:"
    echo "   - Repository name: $REPO_NAME"
    echo "   - Description: $REPO_DESC"
    echo "   - Visibility: Public"
    echo "3. Click 'Create repository'"
    echo ""
    echo "4. Run these commands:"
    echo "   git remote add origin https://github.com/YOUR_USERNAME/$REPO_NAME.git"
    echo "   git branch -M main"
    echo "   git push -u origin main"
    echo ""
fi
