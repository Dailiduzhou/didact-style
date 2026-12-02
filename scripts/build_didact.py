#!/usr/bin/env python3
"""
build_didact.py — Compile a .didact.md or .json tutorial into a standalone
pomb.us/build-your-own-react ("Didact") scrollycoding HTML page.

Zero external dependencies (Python 3 standard library only).

Usage:
    python3 build_didact.py tutorial.didact.md -o index.html
    python3 build_didact.py tutorial.json -o index.html --theme amber --code-width 460
"""

from __future__ import annotations

import argparse
import difflib
import html
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Themes & Typography Presets
# ---------------------------------------------------------------------------

THEMES: Dict[str, Dict[str, str]] = {
    "classic": {
        "code_accent": "#aaf6d9",
        "inline_code": "rgb(60, 120, 120)",
        "light_code_accent": "#0f8f5e",
    },
    "amber": {
        "code_accent": "#f6d59a",
        "inline_code": "rgb(138, 92, 34)",
        "light_code_accent": "#a86416",
    },
    "sky": {
        "code_accent": "#9fd8ff",
        "inline_code": "rgb(45, 102, 140)",
        "light_code_accent": "#1668a8",
    },
}


def get_typography_config(lang: str) -> Dict[str, str]:
    is_cjk = lang.lower().startswith(("zh", "ja", "ko"))
    if is_cjk:
        return {
            "google_fonts_url": (
                "https://fonts.googleapis.com/css2?"
                "family=Merriweather:ital,wght@0,400;0,700;1,400"
                "&family=Montserrat:wght@700;900"
                "&family=Noto+Sans+SC:wght@700;900"
                "&family=Noto+Serif+SC:wght@400;700"
                "&display=swap"
            ),
            "font_heading": "'Montserrat', 'Noto Sans SC', 'PingFang SC', 'Hiragino Sans GB', sans-serif",
            "font_body": "'Merriweather', 'Noto Serif SC', 'Songti SC', 'Source Han Serif SC', Georgia, serif",
            "body_line_height": "1.85",
        }
    return {
        "google_fonts_url": (
            "https://fonts.googleapis.com/css2?"
            "family=Merriweather:ital,wght@0,400;0,700;1,400"
            "&family=Montserrat:wght@700;900"
            "&display=swap"
        ),
        "font_heading": "'Montserrat', -apple-system, BlinkMacSystemFont, sans-serif",
        "font_body": "'Merriweather', Georgia, Cambria, 'Times New Roman', serif",
        "body_line_height": "1.75",
    }


# ---------------------------------------------------------------------------
# Duotone Syntax Highlighter (Authentic Didact Palette)
# ---------------------------------------------------------------------------

LANG_KEYWORDS: Dict[str, set] = {
    "js": {
        "async", "await", "break", "case", "catch", "class", "const", "continue",
        "debugger", "default", "delete", "do", "else", "export", "extends", "false",
        "finally", "for", "from", "function", "if", "import", "in", "instanceof",
        "let", "new", "null", "of", "return", "static", "super", "switch", "this",
        "throw", "true", "try", "typeof", "undefined", "var", "void", "while", "with",
        "yield", "as", "interface", "type", "enum", "implements", "private", "public",
        "protected", "readonly",
    },
    "py": {
        "False", "None", "True", "and", "as", "assert", "async", "await", "break",
        "class", "continue", "def", "del", "elif", "else", "except", "finally",
        "for", "from", "global", "if", "import", "in", "is", "lambda", "match",
        "case", "nonlocal", "not", "or", "pass", "raise", "return", "try", "while",
        "with", "yield", "self",
    },
    "rust": {
        "as", "async", "await", "break", "const", "continue", "crate", "dyn", "else",
        "enum", "extern", "false", "fn", "for", "if", "impl", "in", "let", "loop",
        "match", "mod", "move", "mut", "pub", "ref", "return", "self", "Self",
        "static", "struct", "super", "trait", "true", "type", "unsafe", "use",
        "where", "while", "Some", "None", "Ok", "Err",
    },
    "go": {
        "break", "case", "chan", "const", "continue", "default", "defer", "else",
        "fallthrough", "for", "func", "go", "goto", "if", "import", "interface",
        "map", "package", "range", "return", "select", "struct", "switch", "type",
        "var", "true", "false", "nil", "iota",
    },
    "c": {
        "auto", "break", "case", "char", "const", "continue", "default", "do",
        "double", "else", "enum", "extern", "float", "for", "goto", "if", "inline",
        "int", "long", "register", "return", "short", "signed", "sizeof", "static",
        "struct", "switch", "typedef", "union", "unsigned", "void", "volatile",
        "while", "class", "namespace", "template", "typename", "public", "private",
        "protected", "virtual", "override", "new", "delete", "nullptr", "true",
        "false", "bool", "this", "try", "catch", "throw", "using", "final",
        "package", "import", "extends", "implements", "interface", "boolean", "null",
    },
    "sql": {
        "SELECT", "FROM", "WHERE", "JOIN", "LEFT", "RIGHT", "INNER", "OUTER", "ON",
        "GROUP", "BY", "ORDER", "ASC", "DESC", "LIMIT", "OFFSET", "INSERT", "INTO",
        "VALUES", "UPDATE", "SET", "DELETE", "CREATE", "TABLE", "INDEX", "VIEW",
        "DROP", "ALTER", "ADD", "AS", "AND", "OR", "NOT", "IN", "IS", "NULL",
        "TRUE", "FALSE", "DISTINCT", "HAVING", "UNION", "ALL", "CASE", "WHEN",
        "THEN", "ELSE", "END", "WITH", "PRIMARY", "KEY", "FOREIGN", "REFERENCES",
    },
    "sh": {
        "if", "then", "else", "elif", "fi", "for", "while", "do", "done", "case",
        "esac", "in", "function", "return", "local", "export", "readonly", "exit",
        "echo", "cd", "set", "unset", "true", "false",
    },
    "css": {
        "important", "from", "to", "media", "supports", "keyframes", "import",
        "auto", "none", "inherit", "initial", "unset", "flex", "grid", "block",
        "inline", "sticky", "relative", "absolute", "fixed", "static", "solid",
    },
}

LANG_ALIAS: Dict[str, str] = {
    "javascript": "js", "jsx": "js", "ts": "js", "typescript": "js", "tsx": "js", "js": "js",
    "python": "py", "py": "py",
    "rust": "rust", "rs": "rust",
    "go": "go", "golang": "go",
    "c": "c", "cpp": "c", "c++": "c", "cc": "c", "h": "c", "hpp": "c", "java": "c", "cs": "c", "swift": "c", "kotlin": "c",
    "sql": "sql",
    "bash": "sh", "sh": "sh", "zsh": "sh", "shell": "sh",
    "css": "css", "scss": "css",
    "html": "html", "xml": "html", "svg": "html",
    "json": "json",
}

TOKEN_REGEX_CACHE: Dict[str, re.Pattern] = {}


def _get_tokenizer(canonical_lang: str) -> re.Pattern:
    if canonical_lang in TOKEN_REGEX_CACHE:
        return TOKEN_REGEX_CACHE[canonical_lang]

    comment_pat = r"//[^\n]*|/\*[\s\S]*?\*/"
    if canonical_lang in ("py", "sh"):
        comment_pat = r"#[^\n]*"
    elif canonical_lang == "sql":
        comment_pat = r"--[^\n]*|/\*[\s\S]*?\*/"
    elif canonical_lang == "html":
        comment_pat = r"<!--[\s\S]*?-->"
    elif canonical_lang == "css":
        comment_pat = r"/\*[\s\S]*?\*/"

    pat = re.compile(
        rf"(?P<comment>{comment_pat})"
        r"|(?P<string>\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`)"
        r"|(?P<number>\b0x[0-9a-fA-F]+\b|\b\d+(?:\.\d+)?\b)"
        r"|(?P<word>\b[A-Za-z_@][A-Za-z0-9_-]*\b)"
        r"|(?P<punct>[{}\[\]().,;:+\-*/%=!<>&|^~?@#]+)"
        r"|(?P<other>[^A-Za-z0-9_{}\[\]().,;:+\-*/%=!<>&|^~?@#\"'`]+)",
    )
    TOKEN_REGEX_CACHE[canonical_lang] = pat
    return pat


def tokenize_line(line: str, lang: str) -> List[Tuple[str, str]]:
    """Return list of (kind, text) where kind in {'plain', 'accent', 'comment'}."""
    canonical = LANG_ALIAS.get(lang.lower().strip(), "")
    if not canonical or not line:
        return [("plain", line)]

    if canonical == "html":
        # Highlight tags, attributes, strings, and comments
        out: List[Tuple[str, str]] = []
        pos = 0
        tag_re = re.compile(r"(<!--.*?-->)|(<\/?[A-Za-z0-9:_-]+)|(\/?>)|(\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*')|(=)")
        for m in tag_re.finditer(line):
            if m.start() > pos:
                out.append(("plain", line[pos:m.start()]))
            if m.group(1):
                out.append(("comment", m.group(1)))
            else:
                out.append(("accent", m.group(0)))
            pos = m.end()
        if pos < len(line):
            out.append(("plain", line[pos:]))
        return out

    if canonical == "json":
        out = []
        pos = 0
        json_re = re.compile(r"(\"(?:\\.|[^\"\\])*\")|(\b(?:true|false|null)\b)|(-?\b\d+(?:\.\d+)?\b)|([{}[\]:,])")
        for m in json_re.finditer(line):
            if m.start() > pos:
                out.append(("plain", line[pos:m.start()]))
            out.append(("accent", m.group(0)))
            pos = m.end()
        if pos < len(line):
            out.append(("plain", line[pos:]))
        return out

    pat = _get_tokenizer(canonical)
    keywords = LANG_KEYWORDS.get(canonical, set())
    tokens: List[Tuple[str, str]] = []
    pos = 0

    for m in pat.finditer(line):
        if m.start() > pos:
            tokens.append(("plain", line[pos:m.start()]))
        kind = m.lastgroup
        text = m.group(0)
        if kind == "comment":
            tokens.append(("comment", text))
        elif kind in ("string", "number", "punct"):
            tokens.append(("accent", text))
        elif kind == "word":
            word_check = text.upper() if canonical == "sql" else text
            if word_check in keywords:
                tokens.append(("accent", text))
            elif canonical == "js" and text in ("true", "false", "null", "undefined"):
                tokens.append(("accent", text))
            else:
                tokens.append(("plain", text))
        else:
            tokens.append(("plain", text))
        pos = m.end()

    if pos < len(line):
        tokens.append(("plain", line[pos:]))
    return tokens


def render_highlighted_line(
    line: str,
    lang: str,
    col_ranges: Optional[List[Tuple[int, int]]] = None,
) -> str:
    """Render a single code line to HTML spans, optionally dimming outside col_ranges (1-indexed inclusive)."""
    if line == "":
        return " "

    tokens = tokenize_line(line, lang)

    def wrap_span(kind: str, text: str, dimmed: bool) -> str:
        esc = html.escape(text)
        classes = []
        if kind == "accent":
            classes.append("tok-accent")
        elif kind == "comment":
            classes.append("tok-comment")
        if dimmed:
            classes.append("tok-dim")
        if not classes:
            return esc
        return f'<span class="{" ".join(classes)}">{esc}</span>'

    if not col_ranges:
        return "".join(wrap_span(k, t, False) for k, t in tokens)

    # Split tokens across 1-indexed character column focus intervals
    def is_col_lit(col_1: int) -> bool:
        for lo, hi in col_ranges:
            if lo <= col_1 <= hi:
                return True
        return False

    parts: List[str] = []
    col = 1
    for kind, text in tokens:
        if not text:
            continue
        seg_start = 0
        cur_lit = is_col_lit(col)
        for idx, _ch in enumerate(text):
            lit = is_col_lit(col + idx)
            if lit != cur_lit:
                parts.append(wrap_span(kind, text[seg_start:idx], not cur_lit))
                seg_start = idx
                cur_lit = lit
        parts.append(wrap_span(kind, text[seg_start:], not cur_lit))
        col += len(text)
    return "".join(parts)


# ---------------------------------------------------------------------------
# Focus Specification Parser
# ---------------------------------------------------------------------------

def parse_focus_spec(
    focus_str: str,
    num_lines: int,
    prev_lines: Optional[List[str]] = None,
    cur_lines: Optional[List[str]] = None,
    warnings: Optional[List[str]] = None,
    step_label: str = "",
) -> Tuple[List[bool], Dict[int, List[Tuple[int, int]]]]:
    """
    Parse focus spec such as:
      - '' or 'all' -> all lines focused
      - 'diff' -> auto-focus lines added/changed compared to prev_lines
      - '1,3:5,8' -> 1-indexed lines 1, 3..5, 8 focused
      - '2[7:18],4' -> line 2 columns 7..18 + full line 4 focused
    Returns:
      focused: List[bool] of length num_lines
      col_map: Dict[0-indexed line -> List[(start_col_1, end_col_1)]]
    """
    if num_lines == 0:
        return [], {}

    spec = (focus_str or "").strip()
    if not spec or spec.lower() == "all":
        return [True] * num_lines, {}

    if spec.lower() == "diff":
        if not prev_lines or cur_lines is None:
            return [True] * num_lines, {}
        matcher = difflib.SequenceMatcher(None, prev_lines, cur_lines, autojunk=False)
        focused = [False] * num_lines
        for tag, _i1, _i2, j1, j2 in matcher.get_opcodes():
            if tag in ("insert", "replace"):
                for j in range(j1, j2):
                    if 0 <= j < num_lines:
                        focused[j] = True
        if not any(focused):
            return [True] * num_lines, {}
        return focused, {}

    focused = [False] * num_lines
    col_map: Dict[int, List[Tuple[int, int]]] = {}

    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue

        # Match line[colA:colB] or line[col]
        m_col = re.match(r"^(\d+)\[([\d:,]+)\]$", part)
        if m_col:
            line_num = int(m_col.group(1))
            if 1 <= line_num <= num_lines:
                focused[line_num - 1] = True
                ranges: List[Tuple[int, int]] = []
                for cr in m_col.group(2).split(","):
                    cr = cr.strip()
                    if ":" in cr:
                        a, b = cr.split(":", 1)
                        ranges.append((int(a), int(b)))
                    elif cr.isdigit():
                        v = int(cr)
                        ranges.append((v, v))
                col_map.setdefault(line_num - 1, []).extend(ranges)
            elif warnings is not None:
                warnings.append(f"{step_label}: focus line {line_num} out of range (1..{num_lines})")
            continue

        # Match start:end or single line
        if ":" in part:
            a_s, b_s = part.split(":", 1)
            if a_s.strip().isdigit() and b_s.strip().isdigit():
                a, b = int(a_s.strip()), int(b_s.strip())
                if a > b:
                    a, b = b, a
                if b > num_lines and warnings is not None:
                    warnings.append(f"{step_label}: focus range {a}:{b} exceeds {num_lines} lines")
                for ln in range(max(1, a), min(num_lines, b) + 1):
                    focused[ln - 1] = True
                continue

        if part.isdigit():
            ln = int(part)
            if 1 <= ln <= num_lines:
                focused[ln - 1] = True
            elif warnings is not None:
                warnings.append(f"{step_label}: focus line {ln} out of range (1..{num_lines})")
            continue

        if warnings is not None:
            warnings.append(f"{step_label}: unrecognized focus token '{part}'")

    if not any(focused):
        return [True] * num_lines, {}
    return focused, col_map


# ---------------------------------------------------------------------------
# Lightweight Markdown -> HTML Renderer (Stdlib Only)
# ---------------------------------------------------------------------------

def slugify(text: str) -> str:
    plain = re.sub(r"<[^>]+>", "", text)
    plain = re.sub(r"[^\w\s\u4e00-\u9fff-]", "", plain).strip().lower()
    return re.sub(r"[\s]+", "-", plain) or "section"


def render_inline_md(text: str) -> str:
    # Protect inline code spans first
    code_placeholders: List[str] = []

    def replace_code(m: re.Match) -> str:
        idx = len(code_placeholders)
        code_placeholders.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{idx}\x00"

    text = re.sub(r"`([^`]+)`", replace_code, text)

    # Escape raw angle brackets except intentional inline HTML spans/em/strong/br/a
    # Protect links [label](href)
    link_placeholders: List[str] = []

    def replace_link(m: re.Match) -> str:
        idx = len(link_placeholders)
        label = render_inline_formatting(html.escape(m.group(1)))
        href = html.escape(m.group(2).strip(), quote=True)
        extra = ' target="_blank" rel="noopener noreferrer"' if href.startswith(("http://", "https://")) else ""
        link_placeholders.append(f'<a href="{href}"{extra}>{label}</a>')
        return f"\x00LINK{idx}\x00"

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", replace_link, text)
    text = html.escape(text)
    text = render_inline_formatting(text)

    for idx, val in enumerate(link_placeholders):
        text = text.replace(f"\x00LINK{idx}\x00", val)
    for idx, val in enumerate(code_placeholders):
        text = text.replace(f"\x00CODE{idx}\x00", val)
    return text


def render_inline_formatting(escaped_text: str) -> str:
    # Bold **text** or __text__
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped_text)
    # Italic *text*
    t = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)
    # Strikethrough ~~text~~
    t = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", t)
    return t


def render_markdown(md: str) -> str:
    lines = md.replace("\r\n", "\n").split("\n")
    out: List[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Standalone fenced code block (light-paper style)
        m_fence = re.match(r"^(`{3,}|~{3,})(.*)$", stripped)
        if m_fence:
            fence_char = m_fence.group(1)[0]
            fence_len = len(m_fence.group(1))
            lang = m_fence.group(2).strip().split()[0] if m_fence.group(2).strip() else ""
            i += 1
            code_lines: List[str] = []
            while i < n:
                if re.match(rf"^{re.escape(fence_char)}{{{fence_len},}}\s*$", lines[i].strip()):
                    i += 1
                    break
                code_lines.append(lines[i])
                i += 1
            highlighted = "\n".join(render_highlighted_line(cl, lang) for cl in code_lines)
            out.append(f'<pre class="didact-light-pre"><code>{highlighted}</code></pre>')
            continue

        # Headings
        m_head = re.match(r"^(#{2,4})\s+(.+)$", stripped)
        if m_head:
            lvl = len(m_head.group(1))
            inner = render_inline_md(m_head.group(2).strip())
            sid = slugify(m_head.group(2))
            out.append(f'<h{lvl} id="{sid}">{inner}</h{lvl}>')
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^(?:---|\*\*\*|___)\s*$", stripped):
            out.append("<hr />")
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq_lines: List[str] = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            out.append(f"<blockquote>{render_markdown('\n'.join(bq_lines))}</blockquote>")
            continue

        # Unordered list
        if re.match(r"^[-*+]\s+", stripped):
            items: List[str] = []
            while i < n and re.match(r"^[-*+]\s+", lines[i].strip()):
                item_text = re.sub(r"^[-*+]\s+", "", lines[i].strip())
                i += 1
                while i < n and lines[i].startswith(("  ", "\t")) and not re.match(r"^[-*+]\s+", lines[i].strip()):
                    item_text += " " + lines[i].strip()
                    i += 1
                items.append(f"<li>{render_inline_md(item_text)}</li>")
            out.append("<ul>" + "".join(items) + "</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                item_text = re.sub(r"^\d+\.\s+", "", lines[i].strip())
                i += 1
                while i < n and lines[i].startswith(("  ", "\t")) and not re.match(r"^\d+\.\s+", lines[i].strip()):
                    item_text += " " + lines[i].strip()
                    i += 1
                items.append(f"<li>{render_inline_md(item_text)}</li>")
            out.append("<ol>" + "".join(items) + "</ol>")
            continue

        # Paragraph
        para_lines: List[str] = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or re.match(r"^(#{2,4}\s+|[-*+]\s+|\d+\.\s+|>|```|~~~|(?:---|\*\*\*|___)\s*$)", nxt)
            ):
                break
            para_lines.append(nxt)
            i += 1
        out.append(f"<p>{render_inline_md(' '.join(para_lines))}</p>")

    return "\n".join(out)


# ---------------------------------------------------------------------------
# .didact.md Document Parser
# ---------------------------------------------------------------------------

def parse_fence_meta(info_str: str) -> Tuple[str, str, str]:
    """Parse fence info string like `js focus=1,3:5 title="App.js"` -> (lang, focus, title)."""
    s = info_str.strip()
    if not s:
        return "", "", ""

    title = ""
    m_title = re.search(r'title=(?:"([^"]*)"|\'([^\']*)\'|(\S+))', s)
    if m_title:
        title = m_title.group(1) if m_title.group(1) is not None else (
            m_title.group(2) if m_title.group(2) is not None else m_title.group(3)
        )
        s = (s[:m_title.start()] + " " + s[m_title.end():]).strip()

    focus = ""
    m_focus = re.search(r'focus=(?:"([^"]*)"|\'([^\']*)\'|(\S+))', s)
    if m_focus:
        focus = m_focus.group(1) if m_focus.group(1) is not None else (
            m_focus.group(2) if m_focus.group(2) is not None else m_focus.group(3)
        )
        s = (s[:m_focus.start()] + " " + s[m_focus.end():]).strip()

    parts = s.split()
    lang = parts[0] if parts else ""
    if not focus and len(parts) > 1:
        # Also allow bare Code-Surfer style range after lang: ```js 1,3:5
        candidate = parts[1]
        if re.match(r"^[\d,:[\]]+$", candidate) or candidate.lower() in ("diff", "all"):
            focus = candidate

    return lang, focus, title


def parse_didact_markdown(text: str, warnings: List[str]) -> Dict[str, Any]:
    lines = text.replace("\r\n", "\n").split("\n")
    meta: Dict[str, Any] = {
        "title": "Untitled Didact Tutorial",
        "author": "",
        "author_url": "",
        "date": "",
        "description": "",
        "lang": "en",
        "theme": "classic",
        "footer": "",
    }

    i = 0
    n = len(lines)

    # Frontmatter
    if n > 0 and lines[0].strip() == "---":
        i = 1
        while i < n and lines[i].strip() != "---":
            m_kv = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", lines[i])
            if m_kv:
                k = m_kv.group(1).strip().lower()
                v = m_kv.group(2).strip()
                if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
                    v = v[1:-1]
                meta[k] = v
            i += 1
        if i < n and lines[i].strip() == "---":
            i += 1

    blocks: List[Dict[str, Any]] = []
    prose_buf: List[str] = []

    def flush_prose() -> None:
        nonlocal prose_buf
        joined = "\n".join(prose_buf).strip()
        if joined:
            blocks.append({"type": "prose", "markdown": joined})
        prose_buf = []

    while i < n:
        stripped = lines[i].strip()

        if stripped == ":::code-wave":
            flush_prose()
            i += 1
            wave_steps: List[Dict[str, Any]] = []
            cur_step: Optional[Dict[str, Any]] = None
            step_prose_buf: List[str] = []
            closed = False

            while i < n:
                s = lines[i].strip()
                if s == ":::":
                    closed = True
                    i += 1
                    break

                m_fence = re.match(r"^(`{3,}|~{3,})(.*)$", s)
                if m_fence:
                    if cur_step is not None:
                        cur_step["prose"] = "\n".join(step_prose_buf).strip()
                        wave_steps.append(cur_step)
                        step_prose_buf = []

                    fence_char = m_fence.group(1)[0]
                    fence_len = len(m_fence.group(1))
                    lang, focus, title = parse_fence_meta(m_fence.group(2))
                    i += 1
                    code_lines: List[str] = []
                    while i < n:
                        if re.match(rf"^{re.escape(fence_char)}{{{fence_len},}}\s*$", lines[i].strip()):
                            i += 1
                            break
                        code_lines.append(lines[i])
                        i += 1

                    cur_step = {
                        "lang": lang,
                        "focus": focus,
                        "title": title,
                        "code": "\n".join(code_lines),
                        "prose": "",
                    }
                    continue

                if cur_step is not None:
                    step_prose_buf.append(lines[i])
                elif s:
                    warnings.append(f"Line {i + 1}: prose inside :::code-wave before first code fence was ignored")
                i += 1

            if cur_step is not None:
                cur_step["prose"] = "\n".join(step_prose_buf).strip()
                wave_steps.append(cur_step)

            if not closed:
                warnings.append("Unclosed :::code-wave directive (missing closing :::)")
            if not wave_steps:
                warnings.append("Empty :::code-wave block (no code steps found)")
            else:
                blocks.append({"type": "code-wave", "steps": wave_steps})
            continue

        if stripped == ":::diagram-wave":
            flush_prose()
            i += 1
            diag_steps: List[Dict[str, Any]] = []
            cur_diag: Optional[Dict[str, Any]] = None
            diag_prose_buf: List[str] = []
            closed = False

            while i < n:
                s = lines[i].strip()
                if s == ":::":
                    closed = True
                    i += 1
                    break

                if s == ":::frame":
                    if cur_diag is not None:
                        cur_diag["prose"] = "\n".join(diag_prose_buf).strip()
                        diag_steps.append(cur_diag)
                        diag_prose_buf = []
                    i += 1
                    frame_lines: List[str] = []
                    while i < n and lines[i].strip() != ":::":
                        frame_lines.append(lines[i])
                        i += 1
                    if i < n and lines[i].strip() == ":::":
                        i += 1
                    cur_diag = {
                        "html": "\n".join(frame_lines).strip(),
                        "prose": "",
                    }
                    continue

                if cur_diag is not None:
                    diag_prose_buf.append(lines[i])
                elif s:
                    warnings.append(f"Line {i + 1}: prose inside :::diagram-wave before first :::frame was ignored")
                i += 1

            if cur_diag is not None:
                cur_diag["prose"] = "\n".join(diag_prose_buf).strip()
                diag_steps.append(cur_diag)

            if not closed:
                warnings.append("Unclosed :::diagram-wave directive (missing closing :::)")
            if not diag_steps:
                warnings.append("Empty :::diagram-wave block (no :::frame steps found)")
            else:
                blocks.append({"type": "diagram-wave", "steps": diag_steps})
            continue

        prose_buf.append(lines[i])
        i += 1

    flush_prose()
    meta["blocks"] = blocks
    return meta


# ---------------------------------------------------------------------------
# HTML Compiler
# ---------------------------------------------------------------------------

def compile_document(
    doc: Dict[str, Any],
    template_html: str,
    theme_override: Optional[str],
    code_width_override: Optional[int],
    warnings: List[str],
) -> str:
    title = str(doc.get("title") or "Didact Tutorial")
    author = str(doc.get("author") or "")
    author_url = str(doc.get("author_url") or "")
    date_str = str(doc.get("date") or "")
    description = str(doc.get("description") or title)
    lang = str(doc.get("lang") or "en")
    theme_name = (theme_override or str(doc.get("theme") or "classic")).lower()
    if theme_name not in THEMES:
        warnings.append(f"Unknown theme '{theme_name}', falling back to 'classic'")
        theme_name = "classic"

    col_width = code_width_override or int(doc.get("code_width") or 420)
    col_width = max(340, min(560, col_width))
    breakpoint_px = max(1000, 2 * col_width + 160)
    min_desktop_width = 2 * col_width + 180

    theme = THEMES[theme_name]
    typo = get_typography_config(lang)
    theme_vars = (
        f"--code-accent: {theme['code_accent']};\n"
        f"      --inline-code: {theme['inline_code']};\n"
        f"      --light-code-accent: {theme['light_code_accent']};"
    )

    # Hero aside (author + date)
    hero_aside_parts: List[str] = []
    if author:
        if author_url:
            hero_aside_parts.append(
                f'<a class="didact-hero-author" href="{html.escape(author_url, quote=True)}">'
                f"{html.escape(author)}</a>"
            )
        else:
            hero_aside_parts.append(f'<span class="didact-hero-author">{html.escape(author)}</span>')
    if date_str:
        if hero_aside_parts:
            hero_aside_parts.append("<br />")
        hero_aside_parts.append(f'<span class="didact-hero-date">{html.escape(date_str)}</span>')

    hero_aside_html = (
        f'<aside class="didact-hero-aside"><p>{"".join(hero_aside_parts)}</p></aside>'
        if hero_aside_parts
        else ""
    )

    # Compile blocks
    content_chunks: List[str] = []
    waves_payload: Dict[str, Any] = {}
    wave_counter = 0

    for block in doc.get("blocks", []):
        btype = block.get("type")

        if btype == "prose":
            md_html = render_markdown(str(block.get("markdown") or ""))
            if md_html:
                content_chunks.append(f'<section class="didact-prose">\n{md_html}\n</section>')

        elif btype == "code-wave":
            wave_counter += 1
            wid = f"wave-{wave_counter}"
            steps_in = block.get("steps") or []
            compiled_steps: List[Dict[str, Any]] = []
            step_dom_parts: List[str] = []
            prev_raw_lines: Optional[List[str]] = None

            for idx, st in enumerate(steps_in):
                code_str = str(st.get("code") or "").replace("\r\n", "\n")
                # Trim single trailing newline only, preserve internal indentation
                if code_str.endswith("\n"):
                    code_str = code_str[:-1]
                raw_lines = code_str.split("\n") if code_str != "" else [""]
                st_lang = str(st.get("lang") or "")
                st_focus = str(st.get("focus") or "")
                st_title = str(st.get("title") or "")
                st_prose = str(st.get("prose") or "")

                focused, col_map = parse_focus_spec(
                    st_focus,
                    len(raw_lines),
                    prev_lines=prev_raw_lines,
                    cur_lines=raw_lines,
                    warnings=warnings,
                    step_label=f"{wid} step {idx + 1}",
                )
                prev_raw_lines = raw_lines

                html_lines = [
                    render_highlighted_line(line, st_lang, col_map.get(li))
                    for li, line in enumerate(raw_lines)
                ]

                compiled_steps.append(
                    {
                        "rawLines": raw_lines,
                        "htmlLines": html_lines,
                        "focused": focused,
                        "title": st_title,
                    }
                )

                prose_html = render_markdown(st_prose) if st_prose else "<p>&nbsp;</p>"
                step_dom_parts.append(
                    f'<div class="didact-step" data-step-index="{idx}">'
                    f'<div class="didact-step-rail" title="Jump to step {idx + 1}"></div>'
                    f'<div class="didact-step-bar"></div>'
                    f'<div class="didact-step-body">{prose_html}</div>'
                    f"</div>"
                )

            waves_payload[wid] = {"steps": compiled_steps}
            wave_html = (
                f'<section class="didact-wave" data-wave-id="{wid}" data-wave-type="code">\n'
                f'  <div class="didact-sticker-col">\n'
                f'    <div class="didact-sticker">\n'
                f'      <div class="cs-stage">\n'
                f'        <div class="cs-title"></div>\n'
                f'        <div class="cs-toolbar">\n'
                f'          <span class="cs-step-pill">1 / {len(compiled_steps)}</span>\n'
                f'          <button type="button" class="cs-copy-btn" aria-label="Copy code">Copy</button>\n'
                f'        </div>\n'
                f'        <div class="cs-viewport">\n'
                f'          <pre class="cs-pre"></pre>\n'
                f'        </div>\n'
                f'      </div>\n'
                f'    </div>\n'
                f'  </div>\n'
                f'  <div class="didact-scroller">\n'
                f'    {"\n    ".join(step_dom_parts)}\n'
                f'  </div>\n'
                f'</section>'
            )
            content_chunks.append(wave_html)

        elif btype == "diagram-wave":
            wave_counter += 1
            wid = f"wave-{wave_counter}"
            steps_in = block.get("steps") or []
            frame_parts: List[str] = []
            step_dom_parts = []

            for idx, st in enumerate(steps_in):
                frame_html = str(st.get("html") or "")
                st_prose = str(st.get("prose") or "")
                init_op = "1" if idx == 0 else "0"
                frame_parts.append(
                    f'<div class="dw-frame" style="opacity:{init_op}">{frame_html}</div>'
                )
                prose_html = render_markdown(st_prose) if st_prose else "<p>&nbsp;</p>"
                step_dom_parts.append(
                    f'<div class="didact-step" data-step-index="{idx}">'
                    f'<div class="didact-step-rail" title="Jump to step {idx + 1}"></div>'
                    f'<div class="didact-step-bar"></div>'
                    f'<div class="didact-step-body">{prose_html}</div>'
                    f"</div>"
                )

            wave_html = (
                f'<section class="didact-wave" data-wave-id="{wid}" data-wave-type="diagram">\n'
                f'  <div class="didact-sticker-col">\n'
                f'    <div class="didact-sticker">\n'
                f'      <div class="dw-stage">\n'
                f'        {"\n        ".join(frame_parts)}\n'
                f'      </div>\n'
                f'    </div>\n'
                f'  </div>\n'
                f'  <div class="didact-scroller">\n'
                f'    {"\n    ".join(step_dom_parts)}\n'
                f'  </div>\n'
                f'</section>'
            )
            content_chunks.append(wave_html)

    # Footer
    footer_md = str(doc.get("footer") or "").strip()
    if footer_md:
        footer_html = (
            '<footer class="didact-footer">\n'
            '  <p class="didact-footer-ornament">***</p>\n'
            f'  <div class="didact-footer-body">{render_markdown(footer_md)}</div>\n'
            '</footer>'
        )
    else:
        footer_html = (
            '<footer class="didact-footer">\n'
            '  <p class="didact-footer-ornament">***</p>\n'
            '</footer>'
        )

    # Safe JSON embedding (prevent </script> injection)
    didact_json = json.dumps({"waves": waves_payload}, ensure_ascii=False).replace("</", "<\\/")

    replacements = {
        "{{LANG}}": html.escape(lang, quote=True),
        "{{TITLE}}": html.escape(title),
        "{{DESCRIPTION}}": html.escape(description, quote=True),
        "{{GOOGLE_FONTS_URL}}": typo["google_fonts_url"],
        "{{FONT_HEADING}}": typo["font_heading"],
        "{{FONT_BODY}}": typo["font_body"],
        "{{BODY_LINE_HEIGHT}}": typo["body_line_height"],
        "{{THEME_VARS}}": theme_vars,
        "{{COL_WIDTH}}": str(col_width),
        "{{BREAKPOINT_PX}}": str(breakpoint_px),
        "{{MIN_DESKTOP_WIDTH}}": str(min_desktop_width),
        "{{HERO_ASIDE_HTML}}": hero_aside_html,
        "{{HERO_TITLE}}": html.escape(title),
        "{{CONTENT_HTML}}": "\n\n".join(content_chunks),
        "{{FOOTER_HTML}}": footer_html,
        "{{DIDACT_DATA_JSON}}": didact_json,
    }

    output = template_html
    for placeholder, value in replacements.items():
        output = output.replace(placeholder, value)
    return output


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compile a .didact.md or .json tutorial into a standalone Didact scrollycoding HTML file."
    )
    parser.add_argument("input", help="Path to .didact.md, .md, or .json source file")
    parser.add_argument("-o", "--output", required=True, help="Output .html file path")
    parser.add_argument("--theme", choices=sorted(THEMES.keys()), default=None, help="Override theme palette")
    parser.add_argument("--code-width", type=int, default=None, help="Override column width in px (340..560, default 420)")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any warnings are emitted")
    args = parser.parse_args()

    in_path = Path(args.input)
    if not in_path.is_file():
        print(f"Error: input file not found: {in_path}", file=sys.stderr)
        return 1

    template_path = Path(__file__).resolve().parent.parent / "assets" / "didact-template.html"
    if not template_path.is_file():
        print(f"Error: template not found: {template_path}", file=sys.stderr)
        return 1

    raw_text = in_path.read_text(encoding="utf-8")
    template_html = template_path.read_text(encoding="utf-8")
    warnings: List[str] = []

    if in_path.suffix.lower() == ".json":
        try:
            doc = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            print(f"Error: invalid JSON in {in_path}: {exc}", file=sys.stderr)
            return 1
    else:
        doc = parse_didact_markdown(raw_text, warnings)

    rendered = compile_document(
        doc=doc,
        template_html=template_html,
        theme_override=args.theme,
        code_width_override=args.code_width,
        warnings=warnings,
    )

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(rendered, encoding="utf-8")

    wave_count = sum(1 for b in doc.get("blocks", []) if b.get("type") in ("code-wave", "diagram-wave"))
    step_count = sum(len(b.get("steps", [])) for b in doc.get("blocks", []) if b.get("type") in ("code-wave", "diagram-wave"))
    print(f"Built {out_path} ({len(rendered):,} bytes, {wave_count} wave(s), {step_count} scroll step(s))")

    if warnings:
        for w in warnings:
            print(f"Warning: {w}", file=sys.stderr)
        if args.strict:
            return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
