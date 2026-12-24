"""Unit tests for git-hist-cleanup.py."""

import re

# Import functions from the script
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from git_hist_cleanup import discover_files, glob_to_regex


class TestGlobToRegex:
    """Tests for glob_to_regex function."""

    def test_literal_file(self) -> None:
        """Exact filename matches only that file."""
        regex = glob_to_regex("package.json")
        assert re.match(f"^{regex}$", "package.json")
        assert not re.match(f"^{regex}$", "apps/package.json")
        assert not re.match(f"^{regex}$", "package-lock.json")

    def test_literal_with_dot(self) -> None:
        """Dots in filenames are escaped."""
        regex = glob_to_regex("uv.lock")
        assert re.match(f"^{regex}$", "uv.lock")
        assert not re.match(f"^{regex}$", "uvXlock")

    def test_star_single_segment(self) -> None:
        """* matches single path segment (no /)."""
        regex = glob_to_regex("*/package.json")
        assert re.match(f"^{regex}$", "apps/package.json")
        assert not re.match(f"^{regex}$", "package.json")
        assert not re.match(f"^{regex}$", "apps/1x1/package.json")

    def test_double_star_any_depth(self) -> None:
        """** matches any characters including /."""
        regex = glob_to_regex("**/package.json")
        assert re.match(f"^{regex}$", "apps/package.json")
        assert re.match(f"^{regex}$", "apps/1x1/package.json")
        assert re.match(f"^{regex}$", "apps/deeply/nested/package.json")
        # Root level not matched (expected behavior)
        assert not re.match(f"^{regex}$", "package.json")

    def test_double_star_mid_pattern(self) -> None:
        """** in middle of pattern."""
        regex = glob_to_regex("apps/**/test.py")
        # ** becomes .* which requires at least one char between
        assert re.match(f"^{regex}$", "apps/foo/test.py")
        assert re.match(f"^{regex}$", "apps/foo/bar/test.py")
        assert not re.match(f"^{regex}$", "apps/test.py")  # needs intermediate dir
        assert not re.match(f"^{regex}$", "other/apps/test.py")

    def test_literal_dir(self) -> None:
        """Directory path without wildcards."""
        regex = glob_to_regex(".agents/skills")
        assert re.match(f"^{regex}$", ".agents/skills")
        assert not re.match(f"^{regex}$", ".agents/other")

    def test_special_chars_escaped(self) -> None:
        """Regex special chars are properly escaped."""
        regex = glob_to_regex("file[test].txt")
        # The [ and ] should be escaped
        assert "\\" in regex


class TestDiscoverFiles:
    """Tests for discover_files function."""

    def test_no_wildcard_returns_as_is(self) -> None:
        """Patterns without wildcards returned unchanged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            (base / "package.json").write_text("{}")

            result = discover_files(["package.json"], base)
            assert "package.json" in result

    def test_star_matches_one_level(self) -> None:
        """* pattern matches files one directory deep."""
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            (base / "package.json").write_text("{}")
            (base / "apps").mkdir()
            (base / "apps" / "package.json").write_text("{}")
            (base / "apps" / "other.txt").write_text("")

            result = discover_files(["*/package.json"], base)
            assert "apps/package.json" in result
            assert "package.json" not in result
            assert "apps/other.txt" not in result

    def test_double_star_matches_deep(self) -> None:
        """** pattern matches at any depth."""
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            (base / "package.json").write_text("{}")
            (base / "apps").mkdir()
            (base / "apps" / "package.json").write_text("{}")
            (base / "apps" / "nested").mkdir()
            (base / "apps" / "nested" / "package.json").write_text("{}")

            result = discover_files(["**/package.json"], base)
            # Python's **/ glob also matches root level
            assert "package.json" in result
            assert "apps/package.json" in result
            assert "apps/nested/package.json" in result

    def test_mixed_patterns(self) -> None:
        """Mix of literal and glob patterns."""
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            (base / "README.md").write_text("# README")
            (base / "apps").mkdir()
            (base / "apps" / "AGENTS.md").write_text("# AGENTS")

            result = discover_files(["README.md", "**/AGENTS.md"], base)
            assert "README.md" in result
            assert "apps/AGENTS.md" in result

    def test_nonexistent_literal(self) -> None:
        """Nonexistent literal patterns still returned (for git history cleanup)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)

            result = discover_files(["nonexistent.txt"], base)
            assert "nonexistent.txt" in result

    def test_directory_matches(self) -> None:
        """Directories are matched and returned."""
        with tempfile.TemporaryDirectory() as tmpdir:
            base = Path(tmpdir)
            (base / ".agents").mkdir()
            (base / ".agents" / "skills").mkdir()
            (base / ".agents" / "skills" / "test.md").write_text("# test")

            result = discover_files([".agents/skills"], base)
            assert ".agents/skills" in result
