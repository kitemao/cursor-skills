#!/usr/bin/env python3
"""
Install a skill from the cursor-skills repository to local Cursor
"""

import sys
import shutil
from pathlib import Path


def get_skills_dir():
    """Get the skills repository directory"""
    # This script is in scripts/, so skills are in ../skills/
    return Path(__file__).parent.parent / "skills"


def get_cursor_skills_dir():
    """Get Cursor's skills directory"""
    # Default location for Cursor skills
    home = Path.home()
    cursor_skills = home / ".cursor" / "skills"
    return cursor_skills


def list_available_skills():
    """List all available skills"""
    skills_dir = get_skills_dir()

    if not skills_dir.exists():
        print(f"Skills directory not found: {skills_dir}")
        return []

    skills = []
    for item in skills_dir.iterdir():
        if item.is_dir() and (item / "SKILL.md").exists():
            skills.append(item.name)

    return sorted(skills)


def install_skill(skill_name: str, force: bool = False):
    """Install a skill to Cursor"""
    # Source
    skills_dir = get_skills_dir()
    source = skills_dir / skill_name

    if not source.exists():
        print(f"✗ Skill not found: {skill_name}")
        print(f"  Available skills: {', '.join(list_available_skills())}")
        return False

    if not (source / "SKILL.md").exists():
        print(f"✗ Invalid skill: {skill_name} (no SKILL.md)")
        return False

    # Destination
    cursor_skills = get_cursor_skills_dir()
    cursor_skills.mkdir(parents=True, exist_ok=True)

    dest = cursor_skills / skill_name

    if dest.exists() and not force:
        print(f"⊘ Skill already installed: {skill_name}")
        print(f"  Use --force to overwrite")
        return False

    # Copy skill
    if dest.exists():
        shutil.rmtree(dest)

    shutil.copytree(source, dest)
    print(f"✓ Installed: {skill_name}")
    print(f"  Location: {dest}")

    return True


def uninstall_skill(skill_name: str):
    """Uninstall a skill from Cursor"""
    cursor_skills = get_cursor_skills_dir()
    dest = cursor_skills / skill_name

    if not dest.exists():
        print(f"⊘ Skill not installed: {skill_name}")
        return False

    shutil.rmtree(dest)
    print(f"✓ Uninstalled: {skill_name}")
    return True


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Install skills from cursor-skills repository"
    )
    parser.add_argument(
        "command",
        choices=["list", "install", "uninstall"],
        help="Command to execute"
    )
    parser.add_argument(
        "skill",
        nargs="?",
        help="Skill name (for install/uninstall)"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing skill"
    )

    args = parser.parse_args()

    if args.command == "list":
        skills = list_available_skills()
        print("Available skills:")
        for skill in skills:
            print(f"  - {skill}")

    elif args.command == "install":
        if not args.skill:
            print("✗ Please specify a skill name")
            print(f"  Available: {', '.join(list_available_skills())}")
            sys.exit(1)

        success = install_skill(args.skill, args.force)
        sys.exit(0 if success else 1)

    elif args.command == "uninstall":
        if not args.skill:
            print("✗ Please specify a skill name")
            sys.exit(1)

        success = uninstall_skill(args.skill)
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
