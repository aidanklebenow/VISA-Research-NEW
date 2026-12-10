"""Report credential-shaped matches by location, excluding private env files."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOKEN = re.compile(rb"(?<![\w-])(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,})")
ASSIGNMENT = re.compile(
    rb"""(?i)(?<![\w-])(?:[a-z0-9_]+_)?api[_-]?key["']?\s*[:=]\s*"""
    rb"""(?P<quote>["']?)(?P<value>[a-z0-9_-]{16,})(?P=quote)(?![a-z0-9_(.-])"""
)
EXAMPLES = {b"your_purdue_key_here", b"your_studio_key_here", b"your_api_key_here",
            b"replace_with_your_key", b"paste_your_key_here"}


def candidates(data):
    yield from TOKEN.finditer(data)
    for match in ASSIGNMENT.finditer(data):
        value = match["value"].lower()
        if value not in EXAMPLES and not value.startswith((b"your-", b"your_", b"replace_", b"paste_")):
            yield match


def env_path(name):
    name = Path(name).name
    return name == ".env" or (name.startswith(".env.") and name != ".env.example")


def inspect(*, include_untracked=False):
    args = ["git", "-C", str(ROOT), "ls-files", "-z", "--cached"]
    if include_untracked:
        args += ["--others", "--exclude-standard"]
    names = set(subprocess.check_output(args).split(b"\0"))
    for raw_name in sorted(names - {b""}):
        name = raw_name.decode("utf-8", errors="surrogateescape")
        if env_path(name):
            yield f"{name}:1"
            continue
        matches = list(candidates(raw_name))
        if matches:
            safe = raw_name
            for match in sorted(matches, key=lambda item: item.start(), reverse=True):
                safe = safe[:match.start()] + b"[REDACTED]" + safe[match.end():]
            yield f"{safe.decode('utf-8', errors='replace')}:1"
            continue
        path = ROOT / name
        if path.is_symlink() or not path.is_file():
            continue
        with path.open("rb") as source:
            for line, content in enumerate(source, 1):
                if next(candidates(content), None) is not None:
                    yield f"{name}:{line}"


if __name__ == "__main__":
    locations = list(inspect(include_untracked=True))
    for location in locations:
        print(location)
    raise SystemExit(bool(locations))
