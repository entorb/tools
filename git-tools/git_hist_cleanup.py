#!/usr/bin/env python3
"""Using git-filter-repo (via uvx) to cleanup git history."""

# run from git repo root dir

import fnmatch
import os
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

MY_REPO = Path(Path.cwd().name)

GITHUB_USER = "entorb"
CLONE_DIR = Path("/tmp/git-filter-repo-clone")
BACKUP_DIR = Path("/tmp/git-filter-repo-backup")
REPOS_DIR = Path.home() / "GitHub"
BACKUP_DIR_ZIP = REPOS_DIR / "zzz_backup"
BACKUP_DIR_ZIP.mkdir(parents=True, exist_ok=True)

DO_DOC = False
DO_PACKAGES = True
DO_TOOLS = False

# Glob syntax:
# * matches any filename (no /)
# **/ at start matches any directory depth
# Examples:
#   */package.json - matches package.json one level deep (apps/package.json)
#   **/package.json - matches at any depth (apps/package.json, apps/1x1/package.json)

FILES_DOC = [
    ".agents/skills",  # dir
    "AGENTS.md",
    "**/AGENTS.md",
    "cspell-words.txt",
    "**/cspell-words.txt",
    "README.md",
    "**/README.md",
    "TODO.md",
    "**/TODO.md",
    "PLAN.md",
    "PROMPTS.md",
]

FILES_TOOLS = [
    # ".gitattributes",
    # ".github",  # dir
    ".github/dependabot.yml",
    # ".gitignore",
    # ".perltidyrc",
    ".rumdl.toml",
    "**/.rumdl.toml",
    "ruff.toml",
    "**/ruff.toml",
    ".sonarcloud.properties",
    "**/.sonarcloud.properties",
    "sonar-project.properties",
    "**/sonar-project.properties",
    # ".sonarlint",  # dir
    # ".vscode",  # dir
    # "**/.vscode",  # dir
    "biome.json",
    "**/biome.json",
    "cspell.config.yaml",
    "**/cspell.config.yaml",
    "eslint.config.ts",
    "**/eslint.config.ts",
    "knip.json",
    "**/knip.json",
    "prek.toml",
    "**/prek.toml",
    "renovate.json",
    "scripts",  # dir
    "**/__tests__",
]

FILES_PACKAGES = [
    ".pre-commit-config.yaml",
    "**/.pre-commit-config.yaml",
    "package.json",
    "**/package.json",
    "pnpm-workspace.yaml",
    "**/pnpm-workspace.yaml",
    "pyproject.toml",
    "**/pyproject.toml",
    "requirements-all.txt",
    "requirements-dev.txt",
    "requirements.txt",
    "**/requirements.txt",
    # lock files
    "package-lock.json",
    "**/package-lock.json",
    "pnpm-lock.yaml",
    "**/pnpm-lock.yaml",
    "uv.lock",
    "**/uv.lock",
    "Cargo.lock",
    "**/Cargo.lock",
]


def glob_to_regex(pattern: str) -> str:
    """
    Convert glob pattern to regex for git-filter-repo --path-regex.

    Glob syntax:
    * matches any filename (no /)
    ** matches any characters including /
    """
    result = ""
    i = 0
    while i < len(pattern):
        if pattern[i : i + 2] == "**":
            result += ".*"
            i += 2
        elif pattern[i] == "*":
            result += "[^/]*"
            i += 1
        elif pattern[i] in ".^$+?{}[]\\|()":
            result += "\\" + pattern[i]
            i += 1
        else:
            result += pattern[i]
            i += 1
    return result


def discover_files(patterns: list[str], base_path: Path) -> list[str]:
    """
    Discover actual files matching glob patterns in the repo.

    Returns list of relative paths (as strings) matching any pattern.
    Patterns without wildcards are returned as-is.
    """
    discovered = []
    for pattern in patterns:
        if "*" not in pattern:
            # No wildcard, return as-is
            discovered.append(pattern)
        else:
            # Glob pattern - find matches
            matches = list(base_path.glob(pattern))
            discovered.extend(
                str(match.relative_to(base_path))
                for match in matches
                if match.is_file() or match.is_dir()
            )
    return discovered


def restore_and_commit(
    file_list: list[str], backup_dir: Path, repo_dir: Path, commit_message: str
) -> None:
    """Restore files from backup and commit them."""
    restored_files = []
    for file in file_list:
        backup_path = backup_dir / file
        if backup_path.exists():
            dest = repo_dir / file
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(backup_path, dest)
            restored_files.append(file)

    # Git add and commit restored files
    if restored_files:
        subprocess.run(["git", "add", *restored_files], check=True)
        subprocess.run(["git", "commit", "-m", commit_message], check=True)


def main() -> None:
    """Main entry point."""
    # Save the absolute starting directory
    starting_dir = Path.cwd()

    # Validate early: check for uncommitted changes and branch name
    # in the source repo before cloning (saves time/resources if validation fails)
    result = subprocess.run(
        ["git", "status", "--porcelain"], capture_output=True, text=True, check=True
    )
    if result.stdout.strip():
        print(
            "Error: Uncommitted changes detected in the source directory. "
            "Please commit or stash them before running this script."
        )
        sys.exit(1)

    # Validate we are on main branch in the source repo
    current_branch = subprocess.run(
        ["git", "branch", "--show-current"], capture_output=True, text=True
    ).strip()
    if current_branch != "main":
        print(
            f"Error: Must be on 'main' branch to run this script. "
            f"Current branch: {current_branch}"
        )
        sys.exit(1)

    # Clean up and create directories (moved from module level to avoid
    # destructive operations during import/test collection)
    for dir_path in [CLONE_DIR, BACKUP_DIR]:
        if dir_path.exists():
            shutil.rmtree(dir_path)
        dir_path.mkdir(parents=True)

    print(f"\n{DO_DOC=}\n{DO_PACKAGES=}\n{DO_TOOLS=}\n")
    repo_name = MY_REPO

    # Clone the repo
    clone_url = f"git@github.com:{GITHUB_USER}/{repo_name}.git"
    clone_path = CLONE_DIR / repo_name

    print(f"Cloning {clone_url}...")
    subprocess.run(["git", "clone", clone_url, str(clone_path)], check=True)

    # Change to cloned repo directory
    os.chdir(clone_path)

    # Discover actual files matching patterns

    timestamp = datetime.now().strftime("%y%m%d_%H%M%S")
    backup_zip_file = BACKUP_DIR_ZIP / f"{repo_name}-{timestamp}.zip"

    print(f"Creating backup: {backup_zip_file}")
    shutil.make_archive(
        str(backup_zip_file.with_suffix("")),  # Remove .zip as make_archive adds it
        "zip",
        clone_path,
    )

    # Backup .git/config
    backup_repo_dir = BACKUP_DIR / repo_name
    backup_repo_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(".git/config", backup_repo_dir / ".git-config")

    files_patterns: list[str] = []
    if DO_DOC:
        files_patterns.extend(FILES_DOC)
    if DO_PACKAGES:
        files_patterns.extend(FILES_PACKAGES)
    if DO_TOOLS:
        files_patterns.extend(FILES_TOOLS)

    # Discover actual files matching patterns
    files = discover_files(files_patterns, clone_path)

    # Deduplicate paths (e.g. package.json and **/package.json both match)
    files = list(dict.fromkeys(files))

    # Copy all files to backup (use absolute paths)
    for file in files:
        src_path = clone_path / file
        if src_path.exists():
            dest = backup_repo_dir / file
            if src_path.is_dir():
                shutil.copytree(src_path, dest, dirs_exist_ok=True)
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_path, dest)

    # Build command with regex patterns
    cmd = ["uvx", "git-filter-repo", "--prune-empty", "always", "--invert-paths"]

    for pattern in files_patterns:
        regex = glob_to_regex(pattern)
        path = Path(pattern)
        if "*" not in pattern and path.is_dir():
            # For non-glob directories, match the dir and everything under it
            # Use --path-regex without $ anchor to match dir + children in history
            cmd.extend(["--path-regex", f"^{regex}/"])
        else:
            # For files and glob patterns
            # Use ^...$ anchor for exact matching
            cmd.extend(["--path-regex", f"^{regex}$"])

    # Run the command if we have files to filter
    subprocess.run(cmd, check=True)

    # Restore .git/config
    shutil.move(backup_repo_dir / ".git-config", ".git/config")

    # Restore and commit files (use discovered file list, not patterns)
    if DO_PACKAGES:
        restore_and_commit(
            [f for f in files if any(fnmatch.fnmatch(f, p) for p in FILES_PACKAGES)],
            backup_repo_dir,
            clone_path,
            "chore: Packages",
        )
    if DO_TOOLS:
        restore_and_commit(
            [f for f in files if any(fnmatch.fnmatch(f, p) for p in FILES_TOOLS)],
            backup_repo_dir,
            clone_path,
            "chore: Tools",
        )
    if DO_DOC:
        restore_and_commit(
            [f for f in files if any(fnmatch.fnmatch(f, p) for p in FILES_DOC)],
            backup_repo_dir,
            clone_path,
            "Docs",
        )

    # Explicit cleanup (git-filter-repo usually does this already)
    subprocess.run(["git", "reflog", "expire", "--expire=now", "--all"], check=True)
    subprocess.run(["git", "gc", "--prune=now", "--aggressive"], check=True)

    # input(f"press Enter force push to {repo_name}")

    # Force push to remote
    subprocess.run(["git", "push", "--force", "origin", "--all"], check=True)
    subprocess.run(
        ["git", "push", "--force", "origin", "--tags"],
        check=True,
    )

    # Reset local repo to remote main
    # Change to starting directory first so reset affects source checkout, not clone
    os.chdir(starting_dir)
    subprocess.run(["git", "fetch", "origin"], check=True)
    subprocess.run(["git", "reset", "--hard", "origin/main"], check=True)
    print(f"Local repo {repo_name} reset to remote")

    shutil.rmtree(backup_repo_dir)

    # Cleanup
    for dir_path in [CLONE_DIR, BACKUP_DIR]:
        if dir_path.exists():
            shutil.rmtree(dir_path)


if __name__ == "__main__":
    main()

# cspell:words knip perltidyrc prek reflog rumdl sonarcloud sonarlint
