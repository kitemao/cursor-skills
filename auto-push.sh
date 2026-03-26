#!/bin/bash
# Auto-push to GitHub
# Requires: GITHUB_USERNAME and GITHUB_TOKEN environment variables

set -e

REPO_NAME="cursor-skills"
REPO_DESC="A collection of useful Cursor/Claude skills"

echo "=========================================="
echo "Auto-push to GitHub"
echo "=========================================="

# Check if credentials are provided
if [ -z "$GITHUB_USERNAME" ]; then
    echo ""
    echo "Please set your GitHub username:"
    echo "  export GITHUB_USERNAME=your_username"
    echo ""
    read -p "Enter your GitHub username: " GITHUB_USERNAME
    export GITHUB_USERNAME
fi

if [ -z "$GITHUB_TOKEN" ]; then
    echo ""
    echo "Please set your GitHub Personal Access Token:"
    echo "  export GITHUB_TOKEN=your_token"
    echo ""
    echo "To create a token:"
    echo "1. Go to https://github.com/settings/tokens"
    echo "2. Click 'Generate new token (classic)'"
    echo "3. Select 'repo' scope"
    echo "4. Generate and copy the token"
    echo ""
    read -s -p "Enter your GitHub token: " GITHUB_TOKEN
    echo ""
    export GITHUB_TOKEN
fi

# Check directory
if [ ! -d "skills" ]; then
    echo "✗ Error: Please run from cursor-skills root directory"
    exit 1
fi

echo ""
echo "Creating GitHub repository..."

# Create repo via API
RESPONSE=$(curl -s -X POST \
    -H "Authorization: token $GITHUB_TOKEN" \
    -H "Accept: application/vnd.github.v3+json" \
    https://api.github.com/user/repos \
    -d "{\"name\":\"$REPO_NAME\",\"description\":\"$REPO_DESC\",\"private\":false}" 2>&1)

if echo "$RESPONSE" | grep -q '"id":'; then
    echo "✓ Repository created: https://github.com/$GITHUB_USERNAME/$REPO_NAME"
elif echo "$RESPONSE" | grep -q '"message":"Repository already exists"'; then
    echo "⊘ Repository already exists"
else
    echo "✗ Failed to create repository"
    echo "Response: $RESPONSE"
    exit 1
fi

# Add remote and push
echo ""
echo "Configuring git remote..."
git remote remove origin 2>/dev/null || true
git remote add origin "https://$GITHUB_USERNAME:$GITHUB_TOKEN@github.com/$GITHUB_USERNAME/$REPO_NAME.git"

echo ""
echo "Pushing to GitHub..."
git branch -M main
git push -u origin main

echo ""
echo "=========================================="
echo "✓ Successfully pushed!"
echo "=========================================="
echo ""
echo "Repository: https://github.com/$GITHUB_USERNAME/$REPO_NAME"
echo ""
echo "Install skill with:"
echo "  Install skill from https://github.com/$GITHUB_USERNAME/$REPO_NAME/tree/main/skills/tomato-novel-downloader"

# Clean up credentials from remote URL
git remote set-url origin "https://github.com/$GITHUB_USERNAME/$REPO_NAME.git"
