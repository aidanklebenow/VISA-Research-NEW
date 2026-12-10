"""Freeze submission links and checksums against the current committed snapshot."""
import hashlib
import re
import subprocess
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

CAPSTONE = Path(__file__).resolve().parents[1]
ROOT = CAPSTONE.parent
REPO_URL = "https://github.com/aidanklebenow/VISA-Research-NEW"
DOCUMENTS = ("manifest.md", "requirements-map.md")
HEADING = "## Frozen-file checklist"
RUNTIME_LOG = b" M Capstone/evidence/agent-guard-log.jsonl"
LINK = re.compile(r"(\]\()([^\s)]+)(\))")


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def permalink(sha, path, *, is_tree=False):
    mode = "tree" if is_tree else "blob"
    return f"{REPO_URL}/{mode}/{sha}/{quote(path)}"


def rewrite(document, text, sha, files):
    def replace(match):
        start, url, end = match.groups()
        bare, anchor, fragment = url.partition("#")
        if bare.rstrip("/") == REPO_URL:
            return start + permalink(sha, "Capstone", is_tree=True) + anchor + fragment + end
        if bare.startswith(REPO_URL + "/"):
            parts = urlsplit(bare).path.split("/", 5)
            if len(parts) == 6 and parts[3] in ("blob", "tree"):
                path = unquote(parts[5]).rstrip("/")
            else:
                return match.group()
        elif bare and not urlsplit(bare).scheme and not bare.startswith("/"):
            path = (document.parent / unquote(bare)).resolve().relative_to(ROOT).as_posix()
        else:
            return match.group()
        is_tree = path not in files and any(name.startswith(path + "/") for name in files)
        if path not in files and not is_tree:
            raise ValueError(f"{document.name}: commit the linked file first ({path})")
        return start + permalink(sha, path, is_tree=is_tree) + anchor + fragment + end

    return LINK.sub(replace, text)


def main():
    sha = git("rev-parse", "HEAD").decode().strip()
    changes = git("status", "--porcelain=v1", "-z", "--untracked-files=normal").split(b"\0")
    # The app appends local diagnostics. The checklist always hashes the committed copy.
    if any(change and change != RUNTIME_LOG for change in changes):
        raise SystemExit("Commit the submission files before freezing.")
    files = {
        name for name in git("ls-tree", "-r", "--name-only", "-z", sha, "--", "Capstone", "AGENTS.md")
        .decode().split("\0") if name
    }
    if any(Path(name).name == ".env" for name in files):
        raise SystemExit("The committed snapshot contains a credential file path.")
    rewritten = {}
    for name in DOCUMENTS:
        document = CAPSTONE / "docs" / name
        text = document.read_text(encoding="utf-8").split(f"\n{HEADING}\n", 1)[0]
        rewritten[document] = rewrite(document, text, sha, files).rstrip() + "\n"

    rows = [
        HEADING, "",
        "Hashes describe the committed snapshot before this generated checklist and link update.", "",
        "| Submitted file | Path | Commit SHA | SHA-256 | Link |",
        "| --- | --- | --- | --- | --- |",
    ]
    for path in sorted(files):
        digest = hashlib.sha256(git("show", f"{sha}:{path}")).hexdigest()
        rows.append(f"| {Path(path).name} | `{path}` | `{sha}` | `{digest}` | [Open]({permalink(sha, path)}) |")
    manifest = CAPSTONE / "docs" / "manifest.md"
    rewritten[manifest] += "\n" + "\n".join(rows) + "\n"
    for path, text in rewritten.items():
        path.write_text(text, encoding="utf-8")
    print(f"Froze {len(files)} files at {sha}.")


if __name__ == "__main__":
    main()
