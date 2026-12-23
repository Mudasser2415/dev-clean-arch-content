"""
VS Code "Dark+" style syntax highlighting for the e-books (and anything else that needs it).

Pygments gives tokens; this module decides colours the way VS Code does for C#:
keywords blue, control flow purple, types teal, methods yellow, locals light blue,
strings orange, numbers green-grey, comments green, brackets gold.
Other languages fall back to a token-type mapping with the same palette.
"""
import html

from pygments.lexers import get_lexer_by_name
from pygments.token import Comment, Keyword, Name, Number, Operator, Punctuation, String, Text, Whitespace

KW, CTRL, TYPE, FUNC = "#569CD6", "#C586C0", "#4EC9B0", "#DCDCAA"
VAR, MEMBER, PLAIN = "#9CDCFE", "#D4D4D4", "#D4D4D4"
STR, NUM, COMMENT, BRACKET = "#CE9178", "#B5CEA8", "#6A9955", "#FFD700"

CONTROL = {"if", "else", "for", "foreach", "while", "do", "switch", "case", "default", "break", "continue",
           "return", "throw", "try", "catch", "finally", "await", "yield", "goto", "when", "in", "lock"}
CONTEXTUAL = {"get", "set", "init", "required", "record", "var", "async", "await", "when", "and", "or", "not",
              "with", "nameof", "yield", "partial", "global", "file", "notnull", "unmanaged", "dynamic",
              "value", "where", "select", "from", "orderby", "group", "by", "into", "let", "join", "on",
              "equals", "ascending", "descending", "scoped", "field"}
TYPE_INTRODUCERS = {"class", "record", "struct", "interface", "enum", "new", "is", "as", "typeof"}
BRACKETS = set("{}[]()")


def _span(color: str, text: str) -> str:
    return f'<span style="color:{color}">{html.escape(text)}</span>'


def _significant(tokens):
    return [i for i, (t, v) in enumerate(tokens) if v.strip()]


def highlight_csharp(code: str) -> str:
    toks = list(get_lexer_by_name("csharp").get_tokens(code))
    sig = _significant(toks)
    pos = {idx: n for n, idx in enumerate(sig)}

    def val(n):
        return toks[sig[n]][1] if 0 <= n < len(sig) else ""

    def typ(n):
        return toks[sig[n]][0] if 0 <= n < len(sig) else None

    # which "<" ... ">" pairs are generic brackets (they follow a name)
    generic_open, depth_stack, angle_depth_at = set(), [], {}
    depth = 0
    for n in range(len(sig)):
        t, v = typ(n), val(n)
        if v == "<" and n > 0 and typ(n - 1) in Name and val(n - 1)[:1].isupper():
            generic_open.add(n)
            depth_stack.append(n)
            depth += 1
        elif v == ">" and depth_stack:
            depth_stack.pop()
            depth -= 1
        angle_depth_at[n] = depth

    def closing_angle_then(n):
        """Index after the generic '>' that matches the '<' at n."""
        d = 0
        for m in range(n, len(sig)):
            if val(m) == "<":
                d += 1
            elif val(m) == ">":
                d -= 1
                if d == 0:
                    return m + 1
        return None

    out = []
    for i, (t, v) in enumerate(toks):
        if not v.strip():
            out.append(html.escape(v))
            continue
        n = pos[i]
        prev, nxt = val(n - 1), val(n + 1)
        if t in Comment:
            color = COMMENT
        elif t in String:
            color = STR
        elif t in Number:
            color = NUM
        elif t in Keyword:
            color = CTRL if v in CONTROL else KW
        elif t in Name:
            if v in CONTEXTUAL and nxt not in ("(", ".", "=", ")") and not (prev == "." ):
                color = CTRL if v in CONTROL else KW
            elif prev in TYPE_INTRODUCERS or t is Name.Class:
                color = TYPE
            elif nxt == "<" and (n + 1) in generic_open:
                after = closing_angle_then(n + 1)
                color = FUNC if after is not None and val(after) == "(" else TYPE
            elif nxt == "(" or t is Name.Function:
                color = FUNC
            elif angle_depth_at.get(n - 1, 0) > 0 and prev in ("<", ",") and v[:1].isupper():
                color = TYPE
            elif v[:1].isupper() and (typ(n + 1) in Name or nxt == "?" and typ(n + 2) in Name
                                      or nxt == "[" and val(n + 2) == "]"):
                color = TYPE          # declaration: Type name
            elif v[:1].isupper() and nxt == "." and prev != ".":
                color = TYPE          # static access: Task.WhenAll, Console.WriteLine
            elif v[:1].isupper() and prev == ":" and val(n - 2) not in ("?",):
                color = TYPE          # base type / interface list
            elif v[:1].islower() or v.startswith("_"):
                color = VAR
            else:
                color = MEMBER
        elif t in Punctuation and v in BRACKETS:
            color = BRACKET
        else:
            color = PLAIN
        out.append(_span(color, v))
    return "".join(out)


def highlight_generic(code: str, lang: str) -> str:
    out = []
    for t, v in get_lexer_by_name(lang).get_tokens(code):
        if not v.strip():
            out.append(html.escape(v))
            continue
        if t in Comment:
            c = COMMENT
        elif t in String:
            c = STR
        elif t in Number:
            c = NUM
        elif t in Keyword:
            c = CTRL if v in CONTROL else KW
        elif t in Name.Class or t in Name.Builtin:
            c = TYPE
        elif t in Name.Function:
            c = FUNC
        elif t in Name:
            c = VAR
        elif t in Punctuation and v in BRACKETS:
            c = BRACKET
        else:
            c = PLAIN
        out.append(_span(c, v))
    return "".join(out)


def highlight(code: str, lang: str) -> str:
    html_code = highlight_csharp(code) if lang == "csharp" else highlight_generic(code, lang)
    return html_code.rstrip("\n")
