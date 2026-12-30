#!/usr/bin/env python3
"""Build a a compatible research HTML page from a StudyArea lecture handout.

Generic version parameterized by a JSON config (see handouts/_tools/README.md).
Uses an explicitly selected compatible research page (lecture page format: blockquote
callouts, <figure> with data-latex-placement, HTML tables, MathJax inline
spans, sup timestamps).

Usage: build_research_html.py <config.json>
Config keys:
  ws          project dir (contains lecture_notes.tex, sections/, _build/)
  target      blog page dir (public/research/...)
  style_from  existing blog page whose <style> blocks are reused
  figure_alts {label: alt-text}
  page        {title, description, date, date_kind, updated, tags,
               topic_title, series_title, source, header_series, h1,
               subtitle, source_line, pdf_action_text, source_link_text}
  intro_blockquote  path to intro HTML block (optional)
  quote_label  label shown before timestamps in vtquote (default 播客转写)
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

CFG = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
WS = Path(CFG["ws"])
TARGET = Path(CFG["target"])
STYLE_FROM = Path(CFG["style_from"])
FIGURE_ALTS = CFG.get("figure_alts", {})
QUOTE_LABEL = CFG.get("quote_label", "播客转写")
QUOTE_MACROS: dict[str, str] = CFG.get("quote_macros", {})
QUOTE_MACROS2: dict[str, str] = CFG.get("quote_macros2", {})
BOX_MACROS2: set[str] = set(CFG.get("box_macros2", []))
PAGE_SHELL = bool(CFG.get("page_shell", False))
EXTRA_STYLE = CFG.get("extra_style", "")
P = CFG["page"]

def inline_inputs(tex: str) -> str:
    def repl(m):
        name = m.group(1)
        path = WS / name if not name.startswith("/") else Path(name)
        for cand in [path, path.with_suffix(".tex"), WS / f"{name}.tex"]:
            if cand.exists():
                return cand.read_text(encoding="utf-8")
        raise SystemExit(f"missing input: {name}")
    return re.sub(r"\\input\{([^}]+)\}", repl, tex)


def load_body() -> str:
    tex = inline_inputs((WS / "lecture_notes.tex").read_text(encoding="utf-8"))
    body = tex.split(r"\end{titlepage}", 1)[1]
    body = body.split(r"\end{document}", 1)[0]
    return body


def strip_comments(tex: str) -> str:
    out = []
    for line in tex.splitlines():
        stripped = re.sub(r"(?<!\\)%.*$", "", line)
        out.append(stripped)
    return "\n".join(out)

# ---------------------------------------------------------------- inline

MATH_CACHE: list[str] = []


def protect_math(text: str) -> str:
    """Replace $...$ with placeholders, so later cleaning cannot mangle math."""
    def repl(m):
        MATH_CACHE.append(m.group(1))
        return f"\x00M{len(MATH_CACHE)-1}\x00"
    # an escaped \$ is a literal dollar, never a math delimiter
    return re.sub(r"(?<!\\)\$([^$]+?)(?<!\\)\$", repl, text)


def render_inline(text: str) -> str:
    """Convert a line of TeX inline markup to HTML."""
    text = protect_math(text)
    text = text.replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"\\tsq?\{([^}]*)\}", r"<sup>\1</sup>", text)
    text = re.sub(r"\\H\{o\}", "ő", text)
    text = re.sub(r"\\ldots\{\}|\\ldots\b", "…", text)
    nested = r"((?:[^{}]|\{[^{}]*\})*)"
    text = re.sub(r"\\textbf\{" + nested + r"\}", r"<strong>\1</strong>", text)
    text = re.sub(r"\\emph\{" + nested + r"\}", r"<em>\1</em>", text)
    text = re.sub(r"\\texttt\{([^}]*)\}", r"<code>\1</code>", text)
    text = re.sub(r"\\textit\{" + nested + r"\}", r"<em>\1</em>", text)
    text = re.sub(r"\\textup\{([^}]*)\}", r"\1", text)
    text = re.sub(r"\\nolinkurl\{([^}]*)\}", r"<code>\1</code>", text)
    text = re.sub(r"\\star\b", "*", text)
    text = re.sub(r"\\log\b", "log", text)
    text = re.sub(r"\\url\{([^}]*)\}", r'<a href="\1">\1</a>', text)
    text = re.sub(r"\\href\{([^}]*)\}\{([^}]*)\}", r'<a href="\1">\2</a>', text)
    text = re.sub(r"``([^`]*?)''", r"「\1」", text)
    text = re.sub(r"\\textbackslash", r"\\", text)
    text = re.sub(r"\\noteauthors\b", "StudyArea", text)
    text = re.sub(r"\\allowbreak\s*", "", text)
    text = re.sub(r"~", " ", text)
    text = re.sub(r"\\%", "%", text)
    text = re.sub(r"\\\$", "$", text)
    text = re.sub(r"\\S\b", "§", text)
    text = re.sub(r"\\&", "&amp;", text)
    text = re.sub(r"\\_", "_", text)
    text = re.sub(r"\s+", " ", text).strip()
    def unprot(m):
        idx = int(m.group(1))
        return f'<span class="math inline">\\({MATH_CACHE[idx]}\\)</span>'
    text = re.sub(r"\x00M(\d+)\x00", unprot, text)
    return text


def simple_inline(text: str) -> str:
    """render_inline plus figure-ref substitution (needs global state)."""
    text = render_inline(text)
    for label, num in FIG_NUM.items():
        text = text.replace(rf"\ref{{{label}}}", str(num))
        text = text.replace(f"图 {label}", f"图 {num}")
    for label, num in TAB_NUM.items():
        text = text.replace(rf"\ref{{{label}}}", str(num))
        text = text.replace(f"表 {label}", f"表 {num}")
    for label, num in LST_NUM.items():
        text = text.replace(rf"\ref{{{label}}}", str(num))
        text = text.replace(f"代码 {label}", f"代码 {num}")
    for sid, snum, _t in SECTION_TOC:
        import html as _html
        ref_text = snum.strip() or _html.escape(_t)
        text = text.replace(rf"\ref{{{sid}}}", f'<a href="#{sid}">{ref_text}</a>')
    for sid, pnum in SUBSEC_REF.items():
        text = text.replace(rf"\ref{{{sid}}}", f'<a href="#{sid}">{pnum}</a>')
    return text

# ---------------------------------------------------------------- blocks

FIG_NUM: dict[str, int] = {}
TAB_NUM: dict[str, int] = {}
LST_NUM: dict[str, int] = {}
SECTION_TOC: list[tuple[str, str, str]] = []  # (id, number, title)
SUBSEC_REF: dict[str, str] = {}  # subsection label -> parent section number


def prescan(body: str) -> None:
    """Populate SECTION_TOC and FIG_NUM before rendering so forward references
    (\ref to later sections/figures) resolve."""
    lines = strip_comments(body).splitlines()
    sec_n = 0
    fig_n = 0
    tab_n = 0
    for i, raw in enumerate(lines):
        line = raw.strip()
        m = re.match(r"\\section\{(.*?)\}\s*(?:\\label\{([^}]+)\})?\s*$", line)
        if not m and re.match(r"\\section\{.*", line):
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            sid = f"sec:{sec_n + 1}"
            if j < len(lines) and lines[j].strip().startswith(r"\label"):
                sid = re.search(r"\\label\{([^}]+)\}", lines[j].strip()).group(1)
            m2 = re.match(r"\\section\{(.*?)\}\s*$", line)
            if m2:
                sec_n += 1
                num = "" if sid.startswith("app:") else f"{sec_n} "
                SECTION_TOC.append((sid, num, m2.group(1)))
            continue
        if m:
            sec_n += 1
            sid = m.group(2)
            if not sid:
                j = i + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines):
                    m2 = re.search(r"\\label\{([^}]+)\}", lines[j].strip())
                    if m2:
                        sid = m2.group(1)
            sid = sid or f"sec:{sec_n}"
            num = "" if sid.startswith("app:") else f"{sec_n} "
            SECTION_TOC.append((sid, num, m.group(1)))
        m_sref = re.match(r"\\(?:subsection|subsubsection)\{(.*?)\}\s*(?:\\label\{([^}]*)\})?\s*$", line)
        if m_sref and m_sref.group(2) and not m_sref.group(2).startswith(("fig:", "tab:", "lst:")):
            SUBSEC_REF[m_sref.group(2)] = f"{sec_n}"
        elif m_sref:
            j2 = i + 1
            while j2 < len(lines) and not lines[j2].strip():
                j2 += 1
            if j2 < len(lines) and lines[j2].strip().startswith(r"\label") and not re.match(r"\\label\{(fig|tab|lst):", lines[j2].strip()):
                SUBSEC_REF[re.search(r"\\label\{([^}]+)\}", lines[j2].strip()).group(1)] = f"{sec_n}"
        if line.startswith((r"\begin{figure}", r"\begin{wrapfigure}")):
            fig_n += 1
            j = i
            while j < len(lines) and not lines[j].strip().startswith((r"\end{figure}", r"\end{wrapfigure}")):
                lm = re.search(r"\\label\{(fig:[^}]+)\}", lines[j])
                if lm:
                    FIG_NUM[lm.group(1)] = fig_n
                    break
                j += 1



        if line.startswith(r"\begin{table}"):
            tab_n += 1
            j = i
            while j < len(lines) and not lines[j].strip().startswith(r"\end{table}"):
                lm = re.search(r"\\label\{(tab:[^}]+)\}", lines[j])
                if lm:
                    TAB_NUM[lm.group(1)] = tab_n
                    break
                j += 1


def read_brace_group(lines: list[str], i: int, macro: str) -> tuple[str, int]:
    """Read a brace-balanced {..} argument of \\macro starting at lines[i].
    Returns (content, next_line_index). Assumes the group closes at or before
    the end of a line and nothing meaningful follows it on that line."""
    joined = " ".join(l.strip() for l in lines[i:])
    # the regex consumes the opening brace; the depth counter starts right
    # after it (unlike read_two_args, which uses a lookahead and skips the
    # brace itself)
    m = re.match(re.escape("\\" + macro) + r"\{", joined)
    if not m:
        raise SystemExit(f"{macro} group parse fail at line {i}: {joined[:120]}")
    j = m.end()
    depth = 1
    chars: list[str] = []
    while j < len(joined):
        c = joined[j]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                break
        chars.append(c)
        j += 1
    content = "".join(chars).strip()
    # map consumed joined-text length back to whole source lines
    # map consumed joined-text length back to whole source lines
    consumed = j + 1
    acc = 0
    nl = 0
    while i + nl < len(lines):
        ln = lines[i + nl].strip()
        # "+1" accounts for the joining space after this line
        if acc > 0 and acc + len(ln) + 1 > consumed:
            # consumed falls at or before the end of this line
            nl += 1
            break
        acc += len(ln) + 1
        nl += 1
        if acc >= consumed:
            break
    return content, i + nl


def read_two_args(lines: list[str], i: int, macro: str) -> tuple[str, str, int]:
    """Read \macro{arg1}{arg2} starting at lines[i]; return (arg1, arg2, next_i)."""
    joined = " ".join(l.strip() for l in lines[i:])
    # lookahead: do NOT consume the opening brace of arg1 here; the loop below
    # expects to see "{" itself (same convention as the QUOTE_MACROS2 reader).
    m = re.match(re.escape("\\" + macro) + r"(?=\s*\{)", joined)
    if not m:
        raise SystemExit(f"{macro} two-arg parse fail at line {i}: {joined[:120]}")
    args = []
    k = m.end()
    for _ in range(2):
        while k < len(joined) and joined[k] in " \t":
            k += 1
        if k >= len(joined) or joined[k] != "{":
            raise SystemExit(f"{macro} arg parse fail at line {i}: {joined[:120]}")
        k += 1
        depth = 1
        chars = []
        while k < len(joined):
            c = joined[k]
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    k += 1
                    break
            chars.append(c)
            k += 1
        args.append("".join(chars).strip())
    consumed = k
    acc = 0
    nl = 0
    while i + nl < len(lines):
        ln = lines[i + nl].strip()
        if acc > 0 and acc + len(ln) + 1 > consumed:
            nl += 1
            break
        acc += len(ln) + 1
        nl += 1
        if acc >= consumed:
            break
    return args[0], args[1], i + nl


def extract_option(opts: str, key: str) -> str | None:
    """Extract key={balanced braces} or key=value from a lstlisting option line."""
    m = re.search(key + r"\s*=\s*", opts)
    if not m:
        return None
    j = m.end()
    if j < len(opts) and opts[j] == "{":
        depth = 1
        j += 1
        chars: list[str] = []
        while j < len(opts) and depth > 0:
            c = opts[j]
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    break
            chars.append(c)
            j += 1
        return "".join(chars).strip()
    m2 = re.match(r"[^,\]]*", opts[j:])
    return m2.group(0).strip() if m2 else None


def _pre_block(env: list[str]) -> str:
    code = "\n".join(env)
    code = re.sub(r"\\par\b", "", code)
    return (
        "      <blockquote>\n"
        f"        <pre><code>{html.escape(code.strip())}</code></pre>\n"
        "      </blockquote>"
    )


def build(body: str) -> str:
    lines = strip_comments(body).splitlines()
    # split an inline \talkquote{...}{...} (with text before it on the same line) onto its own line
    norm: list[str] = []
    for l in lines:
        if r"\talkquote" in l and not l.strip().startswith((r"\talkquote", "%")):
            parts = re.split(r"(\\talkquote\{.*?\}\s*\{[^}]*\})", l)
            for p in parts:
                if p.strip():
                    norm.append(p.strip())
        else:
            norm.append(l)
    lines = norm
    out: list[str] = []
    para: list[str] = []
    fig_counter = 0
    lst_counter = 0
    sec_counter = 0
    list_tag: str | None = None

    def flush():
        nonlocal para
        if para:
            raw = " ".join(para)
            para = []
            fn_txt = ""
            m_fn = re.search(r"\\footnotetext\{([^{}]*)\}", raw)
            if m_fn:
                raw = re.sub(r"\s*\\footnotetext\{[^{}]*\}", "", raw)
                fn_txt = ' <small>注：' + simple_inline(m_fn.group(1)) + "</small>"
            text = simple_inline(raw) if raw.strip() else ""
            if text:
                text = re.sub(r"^\{?\\(sloppy|small|centering|footnotesize)\s*", "", text)
                text = re.sub(r"\\paragraph\{([^{}]*)\}", r"<strong>\1</strong>", text)
                text = re.sub(r"\\par\s*\}?", "", text)
                text = re.sub(r"\\\\(\[[^\]]*\])?", "<br />", text)
                out.append(f"      <p>{text}{fn_txt}</p>")

    def collect_env(start_i: int, begin: str, end: str):
        """Return (env_lines, next_i) where env_lines exclude begin/end."""
        depth = 1
        j = start_i + 1
        env: list[str] = []
        while j < len(lines):
            l = lines[j].strip()
            if l.startswith(r"\begin{" + begin):
                depth += 1
            elif l.startswith(r"\end{" + end):
                depth -= 1
                if depth == 0:
                    return env, j + 1
            env.append(lines[j])
            j += 1
        raise SystemExit(f"unterminated env {begin} at line {start_i}")

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            flush()
            i += 1
            continue

        # ---- starred section (unnumbered)
        m_star = re.match(r"\\section\*\{(.*?)\}\s*$", line)
        if m_star:
            flush()
            sec_counter += 1
            title = simple_inline(m_star.group(1))
            out.append(f'      <h2 id="sec:{sec_counter}">{title}</h2>')
            i += 1
            continue
        # ---- section
        m = re.match(r"\\section\{(.*?)\}\s*(?:\\label\{([^}]+)\})?\s*$", line)
        if m:
            flush()
            sec_counter += 1
            title = simple_inline(m.group(1))
            sec_id = m.group(2)
            j = i + 1
            if not sec_id:
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and lines[j].strip().startswith(r"\label"):
                    sec_id = re.search(r"\\label\{([^}]+)\}", lines[j].strip()).group(1)
                    j += 1
                else:
                    sec_id = f"sec:{sec_counter}"
                    j = i + 1
            else:
                j = i + 1
            out.append(f'      <h2 id="{sec_id}">{"" if sec_id.startswith("app:") else f"{sec_counter} "}{title}</h2>')
            i = j
            continue

        # ---- starred subsection
        m_sub = re.match(r"\\subsection\*\{(.*?)\}\s*$", line)
        if m_sub:
            flush()
            out.append(f"      <h3>{simple_inline(m_sub.group(1))}</h3>")
            i += 1
            continue

        # ---- subsection
        # ---- subsection
        m = re.match(r"\\subsection\{(.*?)\}\s*(?:\\label\{([^}]*)\})?\s*$", line)
        if m:
            flush()
            title = simple_inline(m.group(1))
            sub_id = m.group(2)
            j = i + 1
            if not sub_id:
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and lines[j].strip().startswith(r"\label") and not re.match(r"\\label\{(fig|tab|lst):", lines[j].strip()):
                    sub_id = re.search(r"\\label\{([^}]+)\}", lines[j].strip()).group(1)
                    j += 1
                else:
                    j = i + 1
            tag = f' id="{sub_id}"' if sub_id else ""
            out.append(f"      <h3{tag}>{title}</h3>")
            i = j
            continue

        # ---- subsubsection
        m = re.match(r"\\subsubsection\{(.*?)\}\s*(?:\\label\{([^}]*)\})?\s*$", line)
        if m:
            flush()
            title = simple_inline(m.group(1))
            sub_id = m.group(2)
            j = i + 1
            if not sub_id:
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and lines[j].strip().startswith(r"\label") and not re.match(r"\\label\{(fig|tab|lst):", lines[j].strip()):
                    sub_id = re.search(r"\\label\{([^}]+)\}", lines[j].strip()).group(1)
                    j += 1
                else:
                    j = i + 1
            tag = f' id="{sub_id}"' if sub_id else ""
            out.append(f"      <h4{tag}>{title}</h4>")
            i = j
            continue

        # ---- boxes (keybox/checkbox/warnbox with {title})
        m = re.match(r"\\begin\{(keybox|checkbox|warnbox|warningbox|importantbox|timebox|knowledgebox|notebox|hintbox|evidencebox|closebox|quotebox)\}\{(.+)\}", line)
        if m:
            flush()
            env_name = m.group(1)
            title = simple_inline(m.group(2))
            env, i = collect_env(i, env_name, env_name)
            if "本讲义怎么读" in m.group(2):
                continue
            body_html = render_box_body(env)
            out.append(
                "      <blockquote>\n"
                f"        <p><strong>{title}</strong></p>\n"
                f"{body_html}"
                "      </blockquote>"
            )
            continue

        # ---- two-arg box commands (e.g. \evidencebox{title}{body})
        bm2 = next((name for name in BOX_MACROS2 if re.match(r"\\" + name + r"\{", line)), None)
        if bm2:
            flush()
            title_b, body_b, i = read_two_args(lines, i, bm2)
            body_b = re.sub(r"\\par\b", "<br />", body_b)
            body_b = re.sub(r"\\\\(\[[^\]]*\])?", "<br />", body_b)
            out.append(
                "      <blockquote>\n"
                f"        <p><strong>{simple_inline(title_b)}</strong></p>\n"
                f"        <p>{simple_inline(body_b)}</p>\n"
                "      </blockquote>"
            )
            continue

        # ---- plain quote environment (optional trailing font modifiers)
        if re.match(r"\\begin\{quote\}(\s*\\[a-zA-Z]+)*\s*$", line):
            flush()
            env, i = collect_env(i, "quote", "quote")
            if r"\ttfamily" in line:
                out.append(_pre_block(env))
            else:
                body_q = simple_inline(" ".join(l.strip() for l in env if l.strip()))
                out.append(
                    "      <blockquote>\n"
                    f"        <p><em>「{body_q}」</em></p>\n"
                    "      </blockquote>"
                )
            continue

        # ---- two-arg quote macros (e.g. \talkquote{body}{timestamp})
        qm2 = next((name for name in QUOTE_MACROS2 if re.match(r"\\" + name + r"\{", line)), None)
        if qm2:
            flush()
            joined2 = " ".join(l.strip() for l in lines[i:])
            j2 = len("\\" + qm2)
            depth2 = 0
            args2 = []
            k2 = j2
            while k2 < len(joined2) and len(args2) < 2:
                # skip whitespace and one opening brace
                while k2 < len(joined2) and joined2[k2] in " \t":
                    k2 += 1
                if k2 >= len(joined2) or joined2[k2] != "{":
                    break
                k2 += 1
                depth2 = 1
                chars2 = []
                while k2 < len(joined2):
                    c2 = joined2[k2]
                    if c2 == "{":
                        depth2 += 1
                    elif c2 == "}":
                        depth2 -= 1
                        if depth2 == 0:
                            k2 += 1
                            break
                    chars2.append(c2)
                    k2 += 1
                args2.append("".join(chars2).strip())
            if len(args2) < 2:
                raise SystemExit(f"{qm2} two-arg parse fail at line {i}: {joined2[:120]}")
            body_q = simple_inline(args2[0])
            tail2 = simple_inline(args2[1])
            out.append(
                "      <blockquote>\n"
                f"        <p><em>「{body_q}<br /><span>（{QUOTE_MACROS2[qm2]} {tail2}）</span></em></p>\n"
                "      </blockquote>"
            )
            i += count_lines_spanned(lines, i, args2[1])
            continue

        # ---- quote macros (e.g. \jyyquote{...}) -> labeled blockquote
        qm = next((name for name in QUOTE_MACROS if re.match(r"\\" + name + r"\{", line)), None)
        if qm:
            flush()
            content, i = read_brace_group(lines, i, qm)
            body_q = simple_inline(content)
            out.append(
                "      <blockquote>\n"
                f"        <p><em>「{body_q}」<br /><span>（{QUOTE_MACROS[qm]}）</span></em></p>\n"
                "      </blockquote>"
            )
            continue

        # ---- talkquote environment (interview quotebox with tail attribution)
        m_tq = re.match(r"\\begin\{talkquote\}(?:\s*\{([^{}]*)\})?\s*$", line)
        if m_tq:
            flush()
            env, i = collect_env(i, "talkquote", "talkquote")
            keep = []
            tail = m_tq.group(1) or ""
            for l in env:
                s = l.strip()
                if s.startswith((r"\begin{quotebox}", r"\end{quotebox}")):
                    continue
                m = re.match(r"^\\hfill\{\\scriptsize（([^（）]*)[）)]\}%?$", s)
                if m:
                    tail = m.group(1)
                    continue
                m2t = re.match(
                    r"^\\par\\vspace\{[^}]*\}\\normalfont\\upshape\\footnotesize\s*[—-]+\s*(.+?)\s*$", s)
                if m2t:
                    tail = m2t.group(1)
                    continue
                if s and not re.match(r"^\\(par|normalfont|hfill|small|itshape|ignorespaces)\b", s):
                    keep.append(s)
            body_q = simple_inline(" ".join(keep))
            span = f"<br /><span>（{simple_inline(tail)}）</span>" if tail else ""
            out.append(
                "      <blockquote>\n"
                f"        <p><em>「{body_q}{span}</em></p>\n"
                "      </blockquote>"
            )
            continue

        # ---- quotebox environment -> blockquote (or pre for \ttfamily)
        if re.match(r"\\begin\{quotebox\}(\s*\\[a-zA-Z]+)*\s*$", line):
            flush()
            env, i = collect_env(i, "quotebox", "quotebox")
            if r"\ttfamily" in line:
                out.append(_pre_block(env))
            else:
                keep = [
                    l.strip()
                    for l in env
                    if l.strip() and not re.match(r"^\\(par|normalfont|hfill|small|itshape|centering|large)\b", l.strip())
                ]
                body_q = simple_inline(" ".join(keep))
                out.append(
                    "      <blockquote>\n"
                    f"        <p><em>「{body_q}」</em></p>\n"
                    "      </blockquote>"
                )
            continue

        # ---- tcolorbox -> small note blockquote
        if re.match(r"\\begin\{tcolorbox\}(\[[^\]]*\])?\s*$", line):
            flush()
            env, i = collect_env(i, "tcolorbox", "tcolorbox")
            body_q = simple_inline(" ".join(l.strip() for l in env if l.strip()))
            out.append(
                "      <blockquote>\n"
                f"        <p><small>{body_q}</small></p>\n"
                "      </blockquote>"
            )
            continue

        # ---- display equations
        if re.match(r"\\begin\{equation\*?\}\s*$", line):
            flush()
            env, i = collect_env(i, "equation", "equation")
            raw = "\n".join(env)
            raw = re.sub(r"\\label\{[^}]*\}", "", raw)
            out.append(f'      <p class="display-math">\\[{raw.strip()}\\]</p>')
            continue

        # ---- lstlisting -> code figure
        if line.startswith(r"\begin{lstlisting}"):
            flush()
            opts = line[len(r"\begin{lstlisting}")].strip()
            env, i = collect_env(i, "lstlisting", "lstlisting")
            lst_counter += 1
            lm = re.search(r"label\s*=\s*\{([^}]*)\}", opts)
            if lm:
                LST_NUM[lm.group(1)] = lst_counter
            cap = extract_option(opts, "caption")
            cap_text = simple_inline(cap) if cap else ""
            lang = extract_option(opts, "language") or ""
            parts = ['      <figure class="code-block">']
            if cap_text:
                parts.append(f"        <figcaption>代码 {lst_counter}：{cap_text}</figcaption>")
            code = html.escape("\n".join(env).strip())
            cls = f' language-{lang}' if lang else ""
            parts.append(f"        <pre><code class=\"{cls}\">{code}</code></pre>")
            parts.append("      </figure>")
            out.append("\n".join(parts))
            continue

        # ---- latex-only lines: drop addcontentsline, render figure footnotes
        if line.startswith(r"\addcontentsline"):
            flush()
            i += 1
            continue
        if line.startswith(r"\footnotetext{") and line.endswith("}"):
            flush()
            note = simple_inline(line[len(r"\footnotetext{"):-1].strip())
            out.append(f"      <p><small>注：{note}</small></p>")
            i += 1
            continue

        # ---- figure (tikz) -> svg asset
        if line.startswith((r"\begin{figure}", r"\begin{wrapfigure}")):
            flush()
            envname = "wrapfigure" if line.startswith(r"\begin{wrapfigure}") else "figure"
            env, i = collect_env(i, envname, envname)
            fig_counter += 1
            fig_html = render_figure(env, fig_counter)
            if fig_html:
                out.append(fig_html)
            continue

        # ---- two-arg talkquote command: \talkquote{body}{timestamp}
        m_tq2 = re.match(r"\\talkquote\{", line)
        if m_tq2:
            flush()
            text_j = " ".join([l for l in lines[i:i+60]])
            mm2 = re.search(r"\\talkquote\{([\s\S]*?)\}\s*\{([^}]*)\}", text_j)
            if not mm2:
                raise SystemExit(f"talkquote parse fail at {i}: {text_j[:120]}")
            body_q = simple_inline(mm2.group(1))
            ts = simple_inline(mm2.group(2).strip())
            out.append(
                "      <blockquote>\n"
                f"        <p><em>「{body_q}<br /><span>（{QUOTE_LABEL} {ts}）</span></em></p>\n"
                "      </blockquote>"
            )
            i += count_lines_spanned(lines, i, mm2.group(2).strip())
            continue


        # ---- vtquote
        # ---- vtquote
        m = re.match(r"\\vtquote\{", line)
        if m:
            flush()
            text = " ".join([l for l in lines[i:i+40]])
            mm = re.search(r"\\vtquote\{([\s\S]*?)\}\s*\{([^}]*)\}", text)
            if not mm:
                raise SystemExit(f"vtquote parse fail at {i}: {text[:120]}")
            body_q = simple_inline(mm.group(1))
            ts = simple_inline(mm.group(2).strip())
            out.append(
                "      <blockquote>\n"
                f"        <p><em>「{body_q}<br /><span>（{QUOTE_LABEL} {ts}）</span></em></p>\n"
                "      </blockquote>"
            )
            i += count_lines_spanned(lines, i, mm.group(2).strip())
            continue

        # ---- lists
        m_list = re.match(r"\\begin\{(itemize|enumerate)\}(\[[^\]]*\])?\s*$", line)
        if m_list:
            flush()
            list_tag = "ul" if m_list.group(1) == "itemize" else "ol"
            out.append(f"      <{list_tag}>")
            i += 1
            continue
        m_endl = re.match(r"\\end\{(itemize|enumerate)\}\}?\s*$", line) if list_tag else None
        if m_endl and m_endl.group(1) == ("itemize" if list_tag == "ul" else "enumerate"):
            flush()
            out.append(f"      </{list_tag}>")
            list_tag = None
            i += 1
            continue
        if line.startswith(r"\item"):
            flush()
            text = simple_inline(line[len(r"\item"):])
            out.append(f"        <li>{text}</li>")
            i += 1
            continue

        # ---- longtable
        if line.startswith(r"\begin{longtable}"):
            flush()
            env, i = collect_env(i, "longtable", "longtable")
            out.append(render_longtable(env))
            continue

        # ---- table (booktabs tabular) -> HTML table with optional caption
        if line.startswith(r"\begin{table}"):
            flush()
            env, i = collect_env(i, "table", "table")
            out.append(render_table_block(env))
            continue

        # ---- bare tabular (e.g. wrapped in {\small ...})
        if line.startswith(r"\begin{tabular}"):
            flush()
            env, i = collect_env(i, "tabular", "tabular")
            out.append(render_table_block(env))
            continue

        # ---- center env: render enclosed tabular as a table
        if re.match(r"\\begin\{center\}(\s*\\[a-zA-Z]+)*\s*$", line):
            flush()
            env, i = collect_env(i, "center", "center")
            if any(r"\begin{tabular}" in l for l in env):
                inner = [l for l in env if r"\begin{tabular}" not in l and l.strip() not in (r"\small", r"\footnotesize")]
                out.append(render_table_block(inner))
            else:
                text_c = simple_inline(" ".join(l.strip() for l in env if l.strip()))
                if text_c:
                    out.append(f"      <p style=\"text-align: center\">{text_c}</p>")
            continue

        # ---- one-arg misc commands
        if re.match(r"\\noteauthors\{", line):
            flush()
            content, i = read_brace_group(lines, i, "noteauthors")
            out.append(
                f'      <p style="text-align: center"><small>{simple_inline(content)}</small></p>'
            )
            continue
        if re.match(r"\\teaser\{", line):
            flush()
            content, i = read_brace_group(lines, i, "teaser")
            out.append(
                f'      <p style="text-align: center"><em>{simple_inline(content)}</em></p>'
            )
            continue

        # ---- markers to skip
        if re.match(r"^\\label\{[^}]*\}$", line) or line in (r"\small", r"\footnotesize", r"\centering", r"\noindent", r"\normalsize", r"\par", r"{\small", r"{\sloppy", "}", "}}") or re.match(r"^\{?\\small\\tableofcontents\}?$", line) or line.startswith(r"\tableofcontents") or line.startswith(r"\clearpage") or line.startswith(r"\vspace") or line.startswith(r"\appendix") or line.startswith(r"\newpage") or line.startswith(r"\vfill"):
            i += 1
            continue

        para.append(line)
        i += 1

    flush()
    return "\n".join(out)


def count_lines_spanned(lines: list[str], start: int, tail_marker: str) -> int:
    marker = tail_marker.strip()
    n = 0
    for j in range(start, min(start + 40, len(lines))):
        n += 1
        if marker in lines[j]:
            return n
    raise SystemExit(f"vtquote tail marker not found near line {start+1}: {marker!r}")


def render_box_body(env: list[str]) -> str:
    """Render box body: text paragraphs plus itemize/enumerate as HTML lists."""
    out_html: list[str] = []
    para: list[str] = []
    list_tag: str | None = None
    items: list[str] = []

    def flush_para():
        text = " ".join(x.strip() for x in para if x.strip())
        para.clear()
        if not text:
            return
        text = re.sub(r"^\{?\\(sloppy|small|centering|footnotesize)\s*", "", text)
        text = re.sub(r"\\(small|normalsize)\b", " ", text)
        text = re.sub(r"\\vspace\*?\{[^}]*\}", " ", text)
        text = re.sub(r"\\par\b", "<br />", text)
        text = re.sub(r"\\footnotetext\{([^{}]*)\}", r" <small>注：\1</small>", text)
        text = re.sub(r"\\\\(\[[^\]]*\])?", "<br />", text)
        out_html.append(f"        <p>{simple_inline(text)}</p>\n")

    i = 0
    while i < len(env):
        l = env[i].strip()
        m_b = re.match(r"\\begin\{(itemize|enumerate)\}(\[[^\]]*\])?\s*$", l)
        if m_b:
            flush_para()
            list_tag = "ul" if m_b.group(1) == "itemize" else "ol"
            items = []
            i += 1
        elif list_tag and l == rf"\end{{{'itemize' if list_tag == 'ul' else 'enumerate'}}}":
            out_html.append(f"        <{list_tag}>\n")
            for it in items:
                out_html.append(f"          <li>{simple_inline(it)}</li>\n")
            out_html.append(f"        </{list_tag}>\n")
            list_tag = None
            items = []
            i += 1
        elif list_tag and l.startswith(r"\item"):
            items.append(l[len(r"\item"):].strip())
            i += 1
        elif re.match(r"\\begin\{quote\}(\s*\\[a-zA-Z]+)*\s*$", l):
            flush_para()
            i += 1
            qlines: list[str] = []
            while i < len(env) and env[i].strip() != r"\end{quote}":
                qlines.append(env[i].strip())
                i += 1
            if i >= len(env):
                raise SystemExit("unterminated quote inside box")
            i += 1
            if r"\\ttfamily" in l:
                out_html.append(_pre_block(qlines))
            else:
                body_q = simple_inline(" ".join(x for x in qlines if x))
                out_html.append(
                    "        <blockquote>\n"
                    f"          <p><em>「{body_q}」</em></p>\n"
                    "        </blockquote>\n"
                )
        elif l:
            para.append(l)
            i += 1
        else:
            i += 1
    flush_para()
    if list_tag is not None:
        raise SystemExit("unterminated list inside box")
    return "".join(out_html)


def render_figure(env: list[str], num: int) -> str:
    text = "\n".join(env)
    label = re.search(r"\\label\{([^}]+)\}", text)
    label = label.group(1) if label else f"fig:{num}"
    FIG_NUM[label] = num
    cap = re.search(r"\\caption\{([\s\S]*?)\}\s*\n\s*\\label\{", text)
    if not cap:
        cap = re.search(r"\\caption\{([\s\S]*)\}\s*$", text)
    cap_text = simple_inline(cap.group(1).strip()) if cap else ""
    alt = FIGURE_ALTS.get(label) or re.sub(
        r"\s+", " ", re.sub(r"<[^>]*>", " ", cap_text[:60])
    ).strip()
    alt = alt.replace('"', "&quot;")
    src = f"assets/figure-{num:02d}.svg"
    return (
        f'      <figure id="{label}" data-latex-placement="H">\n'
        f'        <img src="{src}" alt="{alt}" />\n'
        "        <figcaption>\n"
        f"          图 {num}：{cap_text}\n"
        "        </figcaption>\n"
        "      </figure>"
    )


def render_longtable(env: list[str]) -> str:
    text = "\n".join(env)
    head_part = text.split(r"\endhead")[0]
    header = re.search(r"\\toprule\s*(.*?)\\midrule", head_part, re.S)
    headers = []
    if header:
        headers = [simple_inline(c) for c in split_row(header.group(1))]
    rows = []
    body_part = text.split(r"\endhead", 1)[1] if r"\endhead" in text else text
    body_part = body_part.split(r"\bottomrule")[0]
    for raw in re.split(r"\\\\(?:\[[^\]]*\])?\s*\n", body_part):
        row = raw.strip()
        if not row or row.startswith(r"\midrule") or row.startswith(r"\toprule") or row.startswith(r"\bottomrule"):
            continue
        cells = [simple_inline(c) for c in split_row(row)]
        if cells and any(c.strip() for c in cells):
            rows.append(cells)
    out = ['      <table>', "        <thead>", "          <tr>"]
    for h in headers:
        out.append(f'            <th style="text-align: left"><strong>{h}</strong></th>')
    out += ["          </tr>", "        </thead>", "        <tbody>"]
    for cells in rows:
        out.append("          <tr>")
        for c in cells:
            out.append(f'            <td style="text-align: left">{c}</td>')
        out.append("        </tr>")
    out += ["        </tbody>", "      </table>"]
    return "\n".join(out)


def render_table_block(env: list[str]) -> str:
    text = "\n".join(env)
    tab = text.split(r"\begin{tabular}", 1)[1] if r"\begin{tabular}" in text else text
    tab = tab.split(r"\end{tabular}", 1)[0]
    # drop column spec line remnant on the same line as \begin{tabular}
    tab = re.sub(r"^\s*\}?", "", tab)
    header = re.search(r"\\toprule\s*(.*?)\\midrule", tab, re.S)
    headers = [simple_inline(c) for c in split_row(header.group(1))] if header else []
    rows = []
    for raw in re.split(r"\\(?:\[[^\]]*\])?\s*\n", tab):
        row = raw.strip()
        if not row or row.startswith((r"\midrule", r"\toprule", r"\bottomrule", r"\caption", "}", "{")):
            continue
        cells = [simple_inline(c) for c in split_row(row)]
        if cells and any(c.strip() for c in cells):
            rows.append(cells)
    cap = re.search(r"\\caption\{([\s\S]*?)\}\s*(?:\n\s*\\label\{[^}]*\})?", text)
    cap_text = simple_inline(cap.group(1).strip()) if cap else ""
    parts = ['      <figure class="table-block">']
    if cap_text:
        parts += ["        <figcaption>" + cap_text + "</figcaption>"]
    parts += ["        <table>", "          <thead>", "          <tr>"]
    for h in headers:
        parts.append(f'            <th style="text-align: left"><strong>{h}</strong></th>')
    parts += ["          </tr>", "          </thead>", "          <tbody>"]
    for cells in rows:
        parts.append("          <tr>")
        for c in cells:
            parts.append(f'            <td style="text-align: left">{c}</td>')
        parts.append("        </tr>")
    parts += ["          </tbody>", "        </table>", "      </figure>"]
    return "\n".join(parts)


def split_row(row: str) -> list[str]:
    parts = re.split(r"(?<!\\)&", row)
    return [p for p in parts]

# ---------------------------------------------------------------- page

def page(body_html: str) -> str:
    toc_items = "\n".join(
        f'          <li><a href="#{sid}">{num}{title}</a></li>'
        for sid, num, title in SECTION_TOC
    )
    intro = ""
    if CFG.get("intro_blockquote"):
        intro = "\n".join(
            "  " + l if l else ""
            for l in Path(CFG["intro_blockquote"]).read_text(encoding="utf-8").strip().splitlines()
        ) + "\n"
    main_open = (
        '    <div class="page-shell">\n      <main>' if PAGE_SHELL else "    <main>"
    )
    main_close = (
        "      </main>\n    </div>" if PAGE_SHELL else "    </main>"
    )
    return f"""<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{P['title']}</title>
    <meta name="research-title" content="{P['title']}" />
    <meta name="research-description" content="{P['description']}" />
    <meta name="research-date" content="{P['date']}" />
    <meta name="research-date-kind" content="{P.get('date_kind', 'source')}" />
    <meta name="research-updated" content="{P.get('updated', P['date'])}" />
    <meta name="research-tags" content="{P['tags']}" />
    <meta name="research-topic-title" content="{P['topic_title']}" />
    <meta name="research-series-title" content="{P['series_title']}" />
    <meta name="research-source" content="{P['source']}" />
    <script>
      window.MathJax = {{
        tex: {{
          inlineMath: [
            ["$", "$"],
            ["\\(", "\\)"],
          ],
        }},
      }};
    </script>
    <script
      defer
      src="/vendor/mathjax/3.2.2/tex-svg.js"
    ></script>
{STYLE_BLOCK}
{RETURN_BLOCK}
  </head>
  <body data-pagefind-body>
{RET_DIV}
{main_open}
      <header>
        <p>{P['header_series']}</p>
        <h1>{P['h1']}</h1>
        <p>{P['subtitle']}</p>
        <p>{P['source_line']}</p>
        <p>
          <a class="button" href="assets/lecture_notes.pdf">{P.get('pdf_action_text', '打开 PDF 讲义')}</a>　<a
            href="{P['source']}"
            >{P.get('source_link_text', '来源')}</a
          >
        </p>
      </header>
{intro}      <nav aria-label="目录">
        <h2>目录</h2>
        <ol>
{toc_items}
        </ol>
      </nav>
{body_html}
{main_close}
  </body>
</html>
"""


# ---------------------------------------------------------------- run

def main() -> None:
    src = STYLE_FROM.read_text(encoding="utf-8")
    global STYLE_BLOCK, INTRO_BLOCKQUOTE, RETURN_BLOCK, RET_DIV
    style = re.search(r"    <style>\n([\s\S]*?)    </style>", src).group(0)
    if EXTRA_STYLE:
        extra = Path(EXTRA_STYLE).read_text(encoding="utf-8").rstrip("\n")
        indented = "\n".join("      " + l if l else "" for l in extra.splitlines())
        style = style.replace("    </style>", indented + "\n    </style>")
    STYLE_BLOCK = style
    ret_style = re.search(r'    <style id="research-site-return-style">[\s\S]*?    </style>', src).group(0)
    ret_div = re.search(
        r'    <div\n      class="research-site-return"[\s\S]*?    </div>\n', src).group(0)
    RETURN_BLOCK = ret_style + "\n    <script defer src=\"/assets/research-image-layout.js\"></script>"
    RET_DIV = ret_div.rstrip()
    INTRO_BLOCKQUOTE = ""

    body = load_body()
    prescan(body)  # populate SECTION_TOC / FIG_NUM so forward \ref resolve
    body_html = build(body)
    TARGET.mkdir(parents=True, exist_ok=True)
    out = TARGET / "index.html"
    out.write_text(page(body_html), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size} bytes), sections={len(SECTION_TOC)}, figures={len(FIG_NUM)}")
    for label, n in FIG_NUM.items():
        print(f"  figure {n}: {label}")


if __name__ == "__main__":
    main()
