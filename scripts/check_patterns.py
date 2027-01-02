"""Review suspicious payloads in simple AnTT 'Some ... ↦' patterns.

A deliberately narrow source check. It never executes Rattle or expands macros.
See guide/review.md for the supported shapes and important false negatives.
"""
import argparse
from pathlib import Path
import re
import sys


# Only an AnTT arm followed by ↦. Rust-dialect match arms use a different arrow.
PATTERN = re.compile(
    r"(?<![\w.])Some\s+(?P<payload>"
    r"[A-Z][A-Z0-9_]*|-[0-9][0-9_]*|[0-9][0-9_]*(?:[ui](?:8|16|32|64|128|size))"
    r")\s*↦"
)
# Recognize strings before looking for comments inside them. Unterminated block
# comments and raw strings mask the rest. The compiler handles invalid syntax.
START = re.compile(r"""//|/\*|(?<!\w)br(?P<br>#+)?"|(?<!\w)r(?P<r>#+)?"|'\\?"'|"|(?<!\S)--""")
BLOCK = re.compile(r"/\*|\*/")
STRING = re.compile(r'\\[\s\S]|"')


def masked(source):
    """Preserve code-point offsets and line breaks while hiding comments and strings."""
    clean = list(source)
    pos = 0
    while hit := START.search(source, pos):
        start, pos = hit.span()
        token = hit.group()
        if token.startswith("'"):
            continue
        if token in ("//", "--"):
            end = source.find("\n", pos)
            pos = len(source) if end == -1 else end
        elif token == "/*":
            depth = 1
            while depth:
                part = BLOCK.search(source, pos)
                if not part:
                    pos = len(source)
                    break
                pos = part.end()
                depth += 1 if part.group() == "/*" else -1
        elif token == '"':
            for part in STRING.finditer(source, pos):
                if part.group() == '"':
                    pos = part.end()
                    break
            else:
                pos = len(source)
        else:
            marker = '"' + (hit.group("br") or hit.group("r") or "")
            end = source.find(marker, pos)
            pos = len(source) if end == -1 else end + len(marker)
        for i in range(start, pos):
            if clean[i] != "\n":
                clean[i] = " "
    return "".join(clean)


def findings(source):
    for match in PATTERN.finditer(masked(source)):
        pos = match.start("payload")
        line = source.count("\n", 0, pos) + 1
        column = pos - source.rfind("\n", 0, pos)
        yield line, column, match.group("payload")


def main(paths):
    files = set()
    for path in paths:
        if not path.exists() or path.is_symlink():
            raise ValueError(f"Provide an existing file or directory without a symlink: {path}")
        candidates = path.rglob("*") if path.is_dir() else [path]
        selected = [p for p in candidates if not p.is_symlink() and p.is_file()
                    and p.suffix in {".rt", ".antt"}]
        if not selected:
            raise ValueError(f"No .rt or .antt source under {path}")
        files.update(selected)
    count = 0
    for path in sorted(files):
        for line, col, token in findings(path.read_text(encoding="utf-8")):
            count += 1
            print(f"{path}:{line}:{col}: review 'Some {token}'. This pattern may bind a value. "
                  "Use explicit equality to test a constant, or name a deliberate binder clearly.")
    print(f"Reviewed {len(files)} files for simple Some patterns. Findings: {count}.")
    return int(count > 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    try:
        sys.exit(main(parser.parse_args().paths))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
