
#!/usr/bin/env python3

import argparse
from collections import defaultdict
from pathlib import Path

EXTENSIONS = {
    ".py": "Python",
    ".c": "C",
    ".h": "C Header",
    ".cpp": "C++",
    ".hpp": "C++ Header",
    ".rs": "Rust",
    ".go": "Go",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".java": "Java",
    ".sh": "Shell",
    ".bash": "Shell",
    ".sql": "SQL",
}

EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    "build",
    "dist",
    "wavewright.egg-info",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "audio_dataset",
    "dataset_report",
}

EXCLUDED_FILES = {
    ".DS_Store",
}

def count_lines(path):
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (UnicodeDecodeError, OSError):
        return None

    total = len(lines)
    blank = sum(not line.strip() for line in lines)

    # Basic comment detection for common source formats.
    comment_prefixes = ("#", "//", "/*", "*", "--")

    comments = sum(
        1 for line in lines
        if line.strip().startswith(comment_prefixes)
    )

    code = total - blank - comments

    return {
        "total": total,
        "blank": blank,
        "comments": comments,
        "code": code,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Directory-wise source code line counter"
    )

    parser.add_argument(
        "root",
        nargs="?",
        default=".",
        help="Project root directory (default: current directory)",
    )

    parser.add_argument(
        "--all",
        action="store_true",
        help="Include normally excluded directories",
    )

    args = parser.parse_args()

    root = Path(args.root).resolve()

    if not root.is_dir():
        parser.error(f"Not a directory: {root}")

    directory_stats = defaultdict(
        lambda: {"files": 0, "total": 0, "blank": 0,
                 "comments": 0, "code": 0}
    )

    language_stats = defaultdict(
        lambda: {"files": 0, "total": 0, "code": 0}
    )

    file_stats = []

    for path in root.rglob("*"):
        if not path.is_file():
            continue

        if not args.all:
            relative_parts = path.relative_to(root).parts

            if any(part in EXCLUDED_DIRS for part in relative_parts[:-1]):
                continue

        if path.name in EXCLUDED_FILES:
            continue

        if path.suffix not in EXTENSIONS:
            continue

        result = count_lines(path)

        if result is None:
            continue

        directory = str(path.parent.relative_to(root))
        if directory == ".":
            directory = "(root)"

        language = EXTENSIONS[path.suffix]

        directory_stats[directory]["files"] += 1
        language_stats[language]["files"] += 1

        for key in ("total", "blank", "comments", "code"):
            directory_stats[directory][key] += result[key]

        language_stats[language]["total"] += result["total"]
        language_stats[language]["code"] += result["code"]

        file_stats.append((path.relative_to(root), result))

    print(f"\nProject: {root.name}")
    print("=" * 75)

    print("\nDIRECTORY-WISE LOC")
    print("-" * 75)
    print(f"{'Directory':35} {'Files':>7} {'Code':>10} {'Total':>10}")
    print("-" * 75)

    for directory, stats in sorted(directory_stats.items()):
        print(
            f"{directory:35} "
            f"{stats['files']:7} "
            f"{stats['code']:10} "
            f"{stats['total']:10}"
        )

    totals = {
        key: sum(stats[key] for stats in directory_stats.values())
        for key in ("files", "total", "blank", "comments", "code")
    }

    print("-" * 75)
    print(
        f"{'TOTAL':35} "
        f"{totals['files']:7} "
        f"{totals['code']:10} "
        f"{totals['total']:10}"
    )

    print("\nLANGUAGE-WISE LOC")
    print("-" * 55)
    print(f"{'Language':25} {'Files':>8} {'Code':>10} {'Total':>10}")
    print("-" * 55)

    for language, stats in sorted(language_stats.items()):
        print(
            f"{language:25} "
            f"{stats['files']:8} "
            f"{stats['code']:10} "
            f"{stats['total']:10}"
        )

    print("\nFILE-WISE LOC")
    print("-" * 75)

    for path, stats in sorted(
        file_stats, key=lambda item: item[1]["code"], reverse=True
    ):
        print(
            f"{str(path):45} "
            f"Code: {stats['code']:6} "
            f"Total: {stats['total']:6}"
        )

    print("\nLINE BREAKDOWN")
    print("-" * 40)
    print(f"Code lines:     {totals['code']}")
    print(f"Comment lines:  {totals['comments']}")
    print(f"Blank lines:    {totals['blank']}")
    print(f"Total lines:    {totals['total']}")
    print()


if __name__ == "__main__":
    main()

