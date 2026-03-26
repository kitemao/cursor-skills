# Git Publish 配置指南

配置完成后，只需运行 `git publish` 即可一键推送到 GitHub。

## 快速配置（推荐）

### 1. 安装 GitHub CLI

**macOS:**
```bash
brew install gh
```

**Linux:**
```bash
curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo dd of=/usr/share/keyrings/githubcli-archive-keyring.gpg
sudo chmod go+r /usr/share/keyrings/githubcli-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null
sudo apt update
sudo apt install gh
```

### 2. 登录 GitHub

```bash
gh auth login
```

按提示选择：
- **What account do you want to log into?** → GitHub.com
- **What is your preferred protocol for Git operations on this host?** → HTTPS
- **Authenticate Git with your GitHub credentials?** → Yes
- **How would you like to authenticate?** → Login with a web browser

### 3. 配置 Git Publish

运行仓库中的配置脚本：
```bash
./setup-git-publish.sh
```

或手动配置：
```bash
# 创建 git publish 别名
gh alias set publish 'repo create cursor-skills --public --description "Cursor skills collection" --source=. --remote=origin --push'

# 或更简单的 git 别名
git config alias.publish '!gh repo create cursor-skills --public --source=. --remote=origin --push 2>/dev/null || git push -u origin main'
```

### 4. 一键推送

```bash
git publish
```

这就完成了！会自动：
1. 在 GitHub 创建仓库（如果不存在）
2. 添加 remote origin
3. 推送到 main 分支

## 备选方案（无 GitHub CLI）

如果不安装 gh CLI，可以手动创建仓库后推送：

```bash
# 1. 在 GitHub 创建仓库
# 访问: https://github.com/new
# 填写: cursor-skills
# 点击: Create repository

# 2. 配置 remote
git remote add origin https://github.com/YOUR_USERNAME/cursor-skills.git

# 3. 推送
git branch -M main
git push -u origin main
```

## 验证配置

```bash
# 检查 gh CLI
git --version
gh --version

# 检查登录状态
gh auth status

# 检查别名
git config --get alias.publish

# 测试推送
git publish
```

## 后续更新

配置完成后，以后更新只需：
```bash
git add .
git commit -m "Your changes"
git push
```

或继续使用：
```bash
git publish
```

## 常见问题

### Q: 提示 "command not found: gh"
A: 需要先安装 GitHub CLI，见上面的安装步骤。

### Q: 提示 "Could not resolve to a Repository"
A: 运行 `gh auth login` 重新登录。

### Q: 想推送到已有仓库？
A: 直接运行 `git push -u origin main`
