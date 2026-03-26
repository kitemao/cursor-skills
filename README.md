# Cursor Skills Collection

A collection of useful Cursor/Claude skills for various tasks.

## Available Skills

### 1. Tomato Novel Downloader

Automatically download novels from Fanqie (番茄小说) with zero configuration.

**Features:**
- Auto-detect and start download server
- Smart task reuse (avoid re-downloading)
- EPUB to TXT auto-conversion
- Support both URL and book_id

**Usage:**
```
下载这本小说：https://fanqienovel.com/page/7585469751904717848
```

**Path:** `skills/tomato-novel-downloader/`

---

## How to Use

### Install a Specific Skill

Tell your Cursor agent:
```
Install skill from skills/tomato-novel-downloader
```

Or with full GitHub URL:
```
Install skill from https://github.com/YOUR_USERNAME/cursor-skills/tree/main/skills/tomato-novel-downloader
```

### Use Installed Skill

Once installed, simply describe what you want:
```
下载这本小说：https://fanqienovel.com/page/7585469751904717848
```

## Repository Structure

```
cursor-skills/
├── README.md                          # This file
├── skills/                            # All skills
│   └── tomato-novel-downloader/      # Skill 1
│       ├── SKILL.md                   # Skill documentation
│       └── tomato_novel_downloader.py # Implementation
├── templates/                         # Skill templates (for creating new skills)
│   └── basic-skill/
│       ├── SKILL.md
│       └── template.py
└── scripts/                           # Utility scripts
    └── install-skill.py              # Skill installer
```

## Adding New Skills

See [templates/basic-skill/](templates/basic-skill/) for a skill template.

### Quick Guide

1. Create a new directory under `skills/`
2. Add `SKILL.md` with skill documentation
3. Add your implementation files
4. Update this README to list your skill

## Contributing

Feel free to add new skills via Pull Requests!

## License

MIT License - see [LICENSE](LICENSE) file.
