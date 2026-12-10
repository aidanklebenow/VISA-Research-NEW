"""Report timestamp, disclosure and terminology issues without editing transcripts."""
import re
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
TIMESTAMP = re.compile(r"^\[(\d{2,}):([0-5]\d)\]")
TERMS = (
    "SGOV", "IEF", "LQD", "VTI", "VXUS", "V", "Visa", "WACC", "DCF", "FCFF",
    "NOPAT", "ETF", "60/40", "gpt-oss:120b", "Purdue GenAI Studio", "Codex",
    "Claude", "EBIT", "ROIC", "basis points", "look-through", "drawdown",
)
MISHEARD = {
    "SGOV": r"s[ .-]+gov",
    "IEF": r"i[ .-]+e[ .-]+f|eye[ -]eff",
    "LQD": r"lq|l[ .-]+q[ .-]+d",
    "VTI": r"v[ -]+tie|v[ .-]+t[ .-]+i",
    "VXUS": r"v[ -]+x[ -]+us",
    "Visa": r"veeza",
    "WACC": r"whack|wack",
    "DCF": r"d[ .-]+c[ .-]+f",
    "FCFF": r"f[ .-]+c[ .-]+f[ .-]+f",
    "NOPAT": r"no[ -]+pat",
    "ETF": r"e[ .-]+t[ .-]+f",
    "60/40": r"60[ -]+40|sixty[ -]+forty",
    "gpt-oss:120b": r"gpt[ -]+oss[ -]+120[ -]*b",
    "Purdue GenAI Studio": r"purdue gen ai studio",
    "Codex": r"code[ -]+x",
    "Claude": r"clawed",
}
DISCLOSURE = ("analysis and the decisions are mine", "education not investment advice")


def check(path):
    if not path.is_file():
        print(f"{path.name}: missing transcript")
        return False
    text = path.read_text(encoding="utf-8-sig")
    opening = []
    previous = None
    issues = []
    for line, raw in enumerate(text.splitlines(), 1):
        raw = raw.strip()
        if not raw:
            continue
        timestamp = TIMESTAMP.match(raw)
        if timestamp:
            second = int(timestamp[1]) * 60 + int(timestamp[2])
            if previous is not None and second < previous:
                issues.append(f"{line}: timestamp is out of order")
            previous = second
            raw = raw[timestamp.end():]
        else:
            issues.append(f"{line}: missing [mm:ss] timestamp")
        if previous is not None and previous < 30:
            opening.append(raw)
        for correct, pattern in MISHEARD.items():
            if re.search(rf"(?<!\w)(?:{pattern})(?!\w)", raw, re.I):
                issues.append(f"{line}: likely transcription error; check {correct}")
    if previous is None:
        issues.append("no valid timestamps")
    normalized = re.sub(r"[^\w]+", " ", " ".join(opening).casefold())
    for phrase in DISCLOSURE:
        if phrase not in normalized:
            issues.append(f"opening 30 seconds missing disclosure phrase: {phrase}")
    missing = [term for term in TERMS if not re.search(
        rf"(?<!\w){re.escape(term)}(?!\w)", text
    )]
    print(f"{path.name}: {len(issues)} issue(s)")
    for issue in issues:
        print(f"  {issue}")
    if missing:
        print("  Glossary terms absent (confirm against the audio): " + ", ".join(missing))
    return not issues


if __name__ == "__main__":
    results = [check(DOCS / f"transcript-video-{number}.txt") for number in range(1, 4)]
    raise SystemExit(0 if all(results) else 1)
