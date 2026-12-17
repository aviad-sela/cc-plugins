"""Build the explainer page from the design note.

Usage, from the effort folder: python3 page/build.py

Reads session-aware-board.md (the source), page/style.css and the figures in page/figures-*.html, each between
<!-- FIG:name --> and <!-- /FIG -->, where the note has <!-- FIG:name -->. Writes session-aware-board.html.
"""
from pathlib import Path
import html
import re
import sys


def inline(text):
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for part in parts:
        if part.startswith("`") and part.endswith("`") and len(part) > 1:
            out.append("<code>" + html.escape(part[1:-1]) + "</code>")
            continue
        part = html.escape(part, quote=False)
        part = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", part)
        part = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', part)
        out.append(part)
    return "".join(out)


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:48]


def new_figures(text):
    return dict(re.findall(r"<!-- FIG:(\w+) -->\n(.*?)\n<!-- /FIG -->", text, re.S))


def table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, body = cells[0], cells[2:]
    out = ['<div class="tbl"><table class="stack"><thead><tr>']
    out += ["<th>" + inline(c) + "</th>" for c in head]
    out.append("</tr></thead><tbody>")
    for row in body:
        out.append("<tr>" + "".join("<td>" + inline(c) + "</td>" for c in row) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def blocks(lines, figures):
    """Markdown body lines to HTML, with the table of contents entries."""
    out, toc, i = [], [], 0
    in_dec = False
    part_no = 0

    def close_dec():
        nonlocal in_dec
        if in_dec:
            out.append("</div>")
            in_dec = False

    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        fig = re.match(r"<!-- FIG:(\w+) -->", line)
        if fig:
            out.append(figures[fig.group(1)])
            i += 1
            continue
        if line.startswith("# "):
            close_dec()
            if part_no:
                out.append("</div></section>")
            part_no += 1
            title = line[2:]
            anchor = slug(title)
            mist = " mist" if part_no % 2 == 0 else ""
            out.append(f'<section class="band{mist}" id="{anchor}"><div class="wrap"><h2>{inline(title)}</h2>')
            toc.append((anchor, title, 0))
            i += 1
            continue
        if line.startswith("## "):
            close_dec()
            title = line[3:]
            anchor = slug(title)
            out.append(f'<h3 id="{anchor}">{inline(title)}</h3>')
            toc.append((anchor, title, 1))
            i += 1
            continue
        if line.startswith("### "):
            close_dec()
            title = line[4:]
            anchor = slug(title.split(".")[0]) if re.match(r"D\d+\.", title) else slug(title)
            out.append(f'<div class="dec" id="{anchor}"><h4>{inline(title)}</h4>')
            in_dec = True
            i += 1
            continue
        if line.startswith("```"):
            j = i + 1
            while not lines[j].startswith("```"):
                j += 1
            out.append("<pre>" + html.escape("\n".join(lines[i + 1:j])) + "</pre>")
            i = j + 1
            continue
        if line.startswith("|"):
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            out.append(table(lines[i:j]))
            i = j
            continue
        bullet = re.match(r"(- |\d+\. )", line)
        if bullet:
            ordered = bullet.group(1)[0].isdigit()
            items, j = [], i
            while j < len(lines) and re.match(r"(- |\d+\. )", lines[j]) and bool(lines[j][0].isdigit()) == ordered:
                item = re.sub(r"^(- |\d+\. )", "", lines[j])
                j += 1
                while j < len(lines) and lines[j].startswith("  ") and lines[j].strip():
                    item += " " + lines[j].strip()
                    j += 1
                items.append(item)
            tag = "ol" if ordered else "ul"
            cls = ' class="pass"' if ordered else ""
            out.append(f"<{tag}{cls}>" + "".join("<li>" + inline(t) + "</li>" for t in items) + f"</{tag}>")
            i = j
            continue
        para = [line]
        j = i + 1
        while j < len(lines) and lines[j].strip() and not re.match(r"(#|\||- |\d+\. |```|<!-- FIG)", lines[j]):
            para.append(lines[j])
            j += 1
        text = " ".join(p.strip() for p in para)
        cls = ' class="rec"' if text.startswith("**Recommendation.**") else ""
        cls = ' class="ruling"' if text.strip() == "**Ruling.**" else cls
        out.append(f"<p{cls}>" + inline(text) + "</p>")
        i = j
    close_dec()
    out.append("</div></section>")
    return "\n".join(out), toc


def build(note, css_text, figure_texts):
    lines = note.split("\n")
    title = lines[0][2:]
    first_part = next(k for k, l in enumerate(lines) if l.startswith("# Part"))
    intro = [l for l in lines[1:first_part]]
    figures = {}
    for text in figure_texts:
        figures.update(new_figures(text))
    intro_html, _ = blocks(intro, figures)
    intro_html = intro_html.replace("</div></section>", "")
    body, toc = blocks(lines[first_part:], figures)
    css = "<style>\n" + css_text + EXTRA_CSS + "</style>"
    nav = "".join(
        f'<a href="#{a}"{" class=sub" if level else ""}>{html.escape(t)}</a>' for a, t, level in toc)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="claude:search" content="A design explainer for a local project board that Claude Code conversations write to: how a conversation finds its board today, the two ways it misses it, the target design, the waves of small pull requests, and each decision with the situation behind it.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
{css}
<script>new MutationObserver(()=>{{for(const c of document.querySelectorAll('.stack td:not([data-l])')){{let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}}}).observe(document,{{childList:true,subtree:true}})</script>
</head>
<body>
<header class="band hero" id="top"><div class="wrap">
<h1>{html.escape(title)}</h1>
{intro_html}
</div></header>
<nav id="toc" aria-label="Sections"><b>Sections</b><a href="#top">Overview</a>{nav}</nav>
<main>
{body}
</main>
<script>
const links=[...document.querySelectorAll('nav#toc a')];
const io=new IntersectionObserver(es=>{{for(const e of es)if(e.isIntersecting){{links.forEach(a=>a.classList.toggle('on',a.getAttribute('href')==='#'+e.target.id))}}}},{{rootMargin:'-20% 0px -70% 0px'}});
links.forEach(a=>{{const t=document.querySelector(a.getAttribute('href'));if(t)io.observe(t)}});
</script>
</body>
</html>
"""


EXTRA_CSS = """
h4{font-family:"Space Grotesk",Inter,sans-serif;font-size:19px;margin:0 0 .6em}
.dec p{margin:.5em 0}
.dec ul{margin:.4em 0}
p.rec{border-left:3px solid var(--green);padding-left:10px}
p.ruling{background:var(--warnsoft);color:var(--warn);border-radius:4px;padding:4px 10px;max-width:none}
p.ruling::after{content:" open: your ruling";font-weight:400}
nav#toc a.sub{padding-left:22px;font-size:14px}
@media(min-width:1100px){nav#toc a.sub{padding-left:22px}}
.hero h3,.hero p{max-width:70ch}
figure{margin:18px 0}
"""


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent.parent
    figure_texts = [p.read_text() for p in sorted((folder / "page").glob("figures-*.html"))]
    page = build((folder / "session-aware-board.md").read_text(), (folder / "page" / "style.css").read_text(), figure_texts)
    out = folder / "session-aware-board.html"
    out.write_text(page)
    print(out, len(page))
