# Quick Start Guide

## 推送到 GitHub（3 种方式）

### 方式 1：一键配置（推荐）

```bash
cd /Users/miaojian/program/repo/cursor-skills
./configure.sh
```

按提示完成配置，然后：
```bash
git publish
```

### 方式 2：GitHub CLI

```bash
# 1. 安装 GitHub CLI
brew install gh  # macOS

# 2. 登录
gh auth login

# 3. 一键推送
gh repo create cursor-skills --public --source=. --remote=origin --push
```

### 方式 3：手动推送

```bash
# 1. 创建仓库（浏览器）
# 访问 https://github.com/new
# 填写 Repository name: cursor-skills

# 2. 推送代码
git remote add origin https://github.com/YOUR_USERNAME/cursor-skills.git
git branch -M main
git push -u origin main
```

## 仓库结构

```
cursor-skills/
├── skills/                          # ← 所有 Skills
│   └── tomato-novel-downloader/      # Skill 1
│       ├── SKILL.md
│       └── tomato_novel_downloader.py
├── templates/                       # 创建新 Skill 的模板
│   └── basic-skill/
├── scripts/                         # 工具脚本
│   └── install-skill.py
├── README.md                        # 项目说明
├── GIT_SETUP.md                     # Git 配置详情
└── QUICKSTART.md                    # 本文档
```

## 添加新 Skill

```bash
# 1. 复制模板
cp -r templates/basic-skill skills/my-new-skill

# 2. 修改 SKILL.md 和代码

# 3. 提交
git add .
git commit -m "Add my-new-skill"
git push
```

## 别人如何使用

推送后，用户可以说：
```
从 https://github.com/YOUR_USERNAME/cursor-skills/tree/main/skills/tomato-novel-downloader 安装 skill
```

或简写（如果在技能市场）：
```
安装 skills/tomato-novel-downloader
```

## 当前包含

| Skill | 描述 |
|-------|------|
| **tomato-novel-downloader** | 自动下载番茄小说 |

## 需要准备

推送到 GitHub 需要：
- GitHub 账号
- GitHub Personal Access Token（如果用脚本）
- 或 GitHub CLI（推荐）

详见 [GIT_SETUP.md](GIT_SETUP.md)
