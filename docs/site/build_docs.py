"""Render the user documents (docs/*.md) as web pages for the GitHub Pages site.

    python docs/site/build_docs.py <site folder>        # needs: pip install markdown

Writes <site>/docs/<name>.html for every page in PAGES, and copies the pictures, the wiring diagrams and the tutorial
board files next to them. Links between the pages become links between the pages; a link to a file that is not on the site
(the to-do list, the protocol, ...) goes to its place on GitHub.
"""
import html
import re
import shutil
import sys
from pathlib import Path

import markdown

DOCS = Path(__file__).resolve().parent.parent          # the docs folder
REPO = "https://github.com/Open-Source-Model-Railway-Electronics/GPIOcore"
BLOB, TREE = REPO + "/blob/master/docs/", REPO + "/tree/master/docs/"

# file -> (title, short text for the cards). The order is the order of the menu.
PAGES = {
    "Tutorial.md": ("Tutorial", "Ten lessons from one coil turnout to signals and joysticks"),
    "Features.md": ("Features", "Everything IOcore can do, on one page"),
    "Manual.md": ("Manual", "The complete reference of the program and the boards"),
    "examples.md": ("Examples", "Recipes and ready-made board files"),
    "Board.md": ("Board guide", "Which board do I need and where do the wires go"),
}

CSS = """
:root { --bg: #fff; --panel: #f4f6f9; --line: #d8dee6; --text: #1b2430; --muted: #5b6776; --accent: #1d5fd6; --code: #eef1f5; }
@media (prefers-color-scheme: dark) {
  :root { --bg: #0f1216; --panel: #171b21; --line: #2a313b; --text: #e6e9ee; --muted: #9aa4b2; --accent: #6ea8ff; --code: #1c222a; }
}
html { scroll-behavior: smooth; }
body { margin: 0; background: var(--bg); color: var(--text); font: 16px/1.6 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
nav { position: sticky; top: 0; z-index: 5; background: var(--panel); border-bottom: 1px solid var(--line); }
nav div { max-width: 980px; margin: 0 auto; padding: 10px 20px; display: flex; flex-wrap: wrap; gap: 6px 18px; align-items: baseline; }
nav a { color: var(--text); text-decoration: none; }
nav a.here { color: var(--accent); font-weight: 600; }
nav a.home { font-weight: 700; margin-right: 8px; }
nav a:hover { color: var(--accent); }
main { max-width: 980px; margin: 0 auto; padding: 24px 20px 64px; }
h1, h2, h3, h4 { line-height: 1.25; scroll-margin-top: 60px; }
h1 { font-size: 2rem; margin-top: 1.2em; } h2 { margin-top: 2em; padding-top: .3em; border-top: 1px solid var(--line); }
a { color: var(--accent); }
img { max-width: 100%; height: auto; border-radius: 6px; }
table { border-collapse: collapse; display: block; overflow-x: auto; margin: 1em 0; }
th, td { border: 1px solid var(--line); padding: 6px 10px; text-align: left; vertical-align: top; }
th { background: var(--panel); }
code { background: var(--code); border-radius: 4px; padding: .1em .35em; font-size: .92em; }
pre { background: var(--code); border-radius: 8px; padding: 12px 14px; overflow-x: auto; }
pre code { background: none; padding: 0; }
blockquote { margin: 1em 0; padding: .1em 1em; border-left: 4px solid var(--accent); background: var(--panel); border-radius: 0 6px 6px 0; }
hr { border: 0; border-top: 1px solid var(--line); margin: 2em 0; }
footer { max-width: 980px; margin: 0 auto; padding: 0 20px 40px; color: var(--muted); font-size: .9rem; }
"""


def slugify(value, separator):
    """Anchors like GitHub makes them, so the links inside the documents keep working."""
    value = re.sub(r"[^\w\- ]", "", value.strip().lower())
    return value.replace(" ", separator)


def convert_href(url, here):
    """A link in a document -> the link on the site."""
    if re.match(r"^(https?:|mailto:|#)", url):
        return url
    path, _, anchor = url.partition("#")
    suffix = "#" + anchor if anchor else ""
    target = (DOCS / path).resolve() if path else (DOCS / here).resolve()
    try:
        rel = target.relative_to(DOCS)
    except ValueError:
        return url
    name = rel.as_posix()
    if name in PAGES:
        return Path(name).with_suffix(".html").name + suffix
    if rel.suffix in (".png", ".jpg", ".jpeg", ".gif", ".svg", ".json"):
        return name + suffix                              # copied along, same place
    if rel.suffix == "" or target.is_dir():
        return TREE + name.rstrip("/") + "/" + suffix     # a folder: on GitHub
    return BLOB + name + suffix                           # any other file: on GitHub


def render(md_file, title, out):
    text = (DOCS / md_file).read_text(encoding="utf-8")
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "toc"],
                             extension_configs={"toc": {"slugify": slugify}})
    body = re.sub(r'(href|src)="([^"]*)"',
                  lambda m: '%s="%s"' % (m.group(1), html.escape(convert_href(html.unescape(m.group(2)), md_file), quote=True)),
                  body)
    nav = ['<a class="home" href="../">IOcore</a>']
    for f, (t, _) in PAGES.items():
        here = ' class="here"' if f == md_file else ""
        nav.append('<a%s href="%s">%s</a>' % (here, Path(f).with_suffix(".html").name, t))
    nav.append('<a href="../nx-editor/">NX-Editor</a>')
    nav.append('<a href="%s">GitHub</a>' % REPO)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} - IOcore</title>
<style>{CSS}</style>
</head>
<body>
<nav><div>{"".join(nav)}</div></nav>
<main>
{body}
</main>
<footer>Source: <a href="{BLOB}{md_file}">docs/{md_file}</a> on GitHub. Found a mistake? Open an issue or a pull request.</footer>
</body>
</html>
"""
    (out / Path(md_file).with_suffix(".html").name).write_text(page, encoding="utf-8")


def copy_tree(src, dst, suffixes):
    for f in src.rglob("*"):
        if f.is_file() and f.suffix.lower() in suffixes and "__pycache__" not in f.parts:
            target = dst / f.relative_to(src)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, target)


def main():
    site = Path(sys.argv[1]).resolve()
    out = site / "docs"
    out.mkdir(parents=True, exist_ok=True)
    for f, (title, _) in PAGES.items():
        render(f, title, out)
        print(f, "->", Path(f).with_suffix(".html").name)
    copy_tree(DOCS / "images", out / "images", {".png", ".jpg", ".jpeg", ".gif", ".svg"})
    copy_tree(DOCS / "wiring", out / "wiring", {".png"})
    copy_tree(DOCS / "tutorial", out / "tutorial", {".json"})


if __name__ == "__main__":
    main()
