"""
Join code lines that were wrapped only for width, when the joined line fits.

Rules (whitespace-only changes, so the code means exactly the same):
- A line ending in "(" whose parenthesis closes within the next few lines: join the whole group
  if it fits, e.g. a parameter list split over several lines.
- A line ending in "=", "=>" or ",": join with the next line if it fits.
- A next line starting with "=", "=>" or ":" (expression body, initializer, base list): join if it fits.
- A single ".Method(...)" continuation (not a multi-step chain): join if it fits.
Lines containing a "//" comment are never joined onto (only a trailing comment on the last line is kept).
"""
import re

LIMIT = 74


def _code_part(line: str) -> str:
    """The line without strings and char literals, so brackets inside text are ignored."""
    out, i, quote = [], 0, None
    while i < len(line):
        ch = line[i]
        if quote:
            if ch == "\\":
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in "\"'":
            quote = ch
        elif line.startswith("//", i):
            break
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def _comment_index(line: str) -> int:
    """Index where a // comment starts outside string/char literals, or -1."""
    i, quote = 0, None
    while i < len(line):
        ch = line[i]
        if quote:
            if ch == "\\":
                i += 2
                continue
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif line.startswith("//", i):
            return i
        i += 1
    return -1


def _has_comment(line: str) -> bool:
    return len(_code_part(line)) < len(line.split('"')[0]) or "//" in _code_part(line + " ") or \
        ("//" in line and "//" not in "".join(re.findall(r'"[^"]*"', line)))


def _paren_delta(line: str) -> int:
    c = _code_part(line)
    return c.count("(") - c.count(")") + c.count("[") - c.count("]")


def _join(a: str, b: str, space: bool) -> str:
    b = b.strip()
    if a.endswith(("(", "[")) or b.startswith((")", "]")):
        return a + b
    return a + (" " if space else "") + b


def _split_comment(line: str):
    """Return (code, comment) when the line ends with a // comment outside strings."""
    idx = _comment_index(line)
    if idx >= 0 and line[:idx].strip():
        return line[:idx].rstrip(), line[idx:].strip()
    return line, None


def _comment_hoist(lines, limit):
    """If a wrapped statement only fails to fit because of its trailing comment,
    move the comment to its own line above the statement and join the code."""
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        if i + 1 < len(lines):
            nxt = lines[i + 1]
            body, comment = _split_comment(nxt)
            indent = len(line) - len(line.lstrip())
            more = len(nxt) - len(nxt.lstrip()) > indent
            first_has_comment = _split_comment(line)[1] is not None
            single_chain = body.strip().startswith(".") and not (
                i + 2 < len(lines) and lines[i + 2].strip().startswith("."))
            cont = line.rstrip().endswith(("(", "=", "=>", ",")) or body.strip().startswith(("=>", "= ")) or single_chain
            if comment and more and cont and not first_has_comment and not line.strip().startswith("//"):
                joined = _join(line.rstrip(), body, space=not single_chain and not line.rstrip().endswith("("))
                if len(joined) <= limit and _paren_delta(joined) == 0:
                    out.append(" " * indent + comment)
                    out.append(joined)
                    i += 2
                    continue
        out.append(line)
        i += 1
    return out


def reflow(code: str, limit: int = LIMIT) -> str:
    lines = _comment_hoist(code.split("\n"), limit)
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        stripped = line.rstrip()
        commented = _comment_index(line) >= 0

        # 1) parameter / argument group: "Foo(" ... ")"
        if stripped.endswith("(") and not commented:
            depth, j, joined = _paren_delta(stripped), i, stripped
            ok = True
            while depth > 0 and j + 1 < len(lines) and j - i < 6:
                j += 1
                nxt = lines[j]
                if _comment_index(nxt) >= 0 and depth + _paren_delta(nxt) > 0:
                    ok = False
                    break
                joined = _join(joined, nxt, space=not joined.endswith("("))
                depth += _paren_delta(nxt)
            if ok and depth <= 0 and len(joined) <= limit:
                out.append(joined)
                i = j + 1
                continue

        # 2) simple continuations
        if i + 1 < len(lines) and not commented:
            nxt = lines[i + 1]
            ns = nxt.strip()
            more_indented = len(nxt) - len(nxt.lstrip()) > len(line) - len(line.lstrip())
            ends_cont = stripped.endswith(("=", "=>", ",")) and not stripped.endswith(("==", "!=", "<=", ">="))
            starts_cont = (ns.startswith(("=>", ": ")) or (ns.startswith("= ") and not ns.startswith("=="))) \
                and more_indented
            single_chain = ns.startswith(".") and more_indented and not (
                i + 2 < len(lines) and lines[i + 2].strip().startswith(".")) and not stripped.lstrip().startswith(".")
            inside_braces_list = stripped.endswith(",") and ns.startswith(("{", "}"))
            if (ends_cont and more_indented and not inside_braces_list) or starts_cont or single_chain:
                joined = _join(stripped, nxt, space=not single_chain)
                if len(joined) <= limit:
                    lines[i + 1] = joined      # allow further joins with the following line
                    i += 1
                    continue
        out.append(line)
        i += 1
    return "\n".join(out)
