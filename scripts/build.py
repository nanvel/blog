#!/usr/bin/env python3
"""Static site builder for blog.nanvel.com blog.

Usage:
    uv run python build.py
"""

import hashlib
import re
import shutil
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader
from pygments.formatters import HtmlFormatter

BLOG_ROOT = Path(__file__).parent.parent
OUT = BLOG_ROOT / "_site"
TEMPLATES_DIR = BLOG_ROOT / "templates"
SKIP_DIRS = {".git", ".venv", "templates", "_site", ".github", ".idea", "__pycache__", "scripts"}
SKIP_SUFFIXES = {".py", ".toml", ".txt", ".cfg", ".ini"}
# Asset extensions copied alongside pages
ASSET_SUFFIXES = {".pdf", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".mp4", ".zip", ".ico"}


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class Page:
    path: Path
    uri: str          # e.g. "2025/03/gold-ledger"
    title: str
    tags: list[str]
    created: datetime
    modified: datetime
    heading_html: str  # the leading <h1>
    html: str          # everything after it
    place: str = ""
    comments: bool = False
    description: str = ""
    image: str = ""


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def _parse_dt(value) -> datetime:
    if isinstance(value, datetime):
        return value
    if isinstance(value, date):
        return datetime(value.year, value.month, value.day)
    s = str(value)
    for fmt in ("%Y-%m-%dT%H:%M", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return datetime(2000, 1, 1)


def _resolve_obsidian_links(text: str) -> str:
    """Convert [[path|display]] and [[path]] to root-absolute markdown links."""
    def replace(m: re.Match) -> str:
        inner = m.group(1)
        if "|" in inner:
            path, display = inner.split("|", 1)
        else:
            path = display = inner
        # The slash belongs before the anchor: /page/#heading
        path, hash_, anchor = path.partition("#")
        return f"[{display}](/{path}/{hash_}{anchor})"
    return re.sub(r"\[\[([^\]]+)\]\]", replace, text)


def _absolutize_assets(text: str, dir_uri: str) -> str:
    """Rewrite relative asset references to absolute paths.

    Pages are served from /<uri>/ but assets live at /<dir_uri>/<file>,
    so relative references in markdown would resolve incorrectly.
    """
    base = f"/{dir_uri}"

    # Markdown images: ![alt](relative)
    def fix_img(m: re.Match) -> str:
        alt, path = m.group(1), m.group(2)
        if re.match(r"https?://|/|#", path):
            return m.group(0)
        return f"![{alt}]({base}/{path})"
    text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", fix_img, text)

    # Markdown links to local assets: [text](file.pdf)
    def fix_asset_link(m: re.Match) -> str:
        link_text, path = m.group(1), m.group(2)
        if re.match(r"https?://|/|#|\[", path):
            return m.group(0)
        if Path(path).suffix.lower() in ASSET_SUFFIXES:
            return f"[{link_text}]({base}/{path})"
        return m.group(0)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", fix_asset_link, text)

    # HTML attributes: data="file" and src="file" (object/embed tags)
    def fix_html_attr(m: re.Match) -> str:
        attr, path = m.group(1), m.group(2)
        if re.match(r"https?://|/|#", path):
            return m.group(0)
        return f'{attr}="{base}/{path}"'
    text = re.sub(r'\b(data|src)="([^"]*\.[a-zA-Z0-9]+)"', fix_html_attr, text)

    return text


_MD = markdown.Markdown(
    extensions=["toc", "fenced_code", "tables", "attr_list", "admonition", "codehilite"],
    extension_configs={
        "toc": {"anchorlink": True, "toc_depth": "2-3"},
        "codehilite": {"guess_lang": False, "css_class": "highlight"},
    },
)


# Contents lists longer than this start collapsed
TOC_OPEN_MAX = 12


def _collapsible_toc(html: str) -> str:
    """Turn the [TOC] output into <details>; drop it when it has no entries."""
    def replace(m: re.Match) -> str:
        entries = m.group(1).count("<li>")
        if not entries:
            return ""
        open_ = " open" if entries <= TOC_OPEN_MAX else ""
        return f'<details class="toc"{open_}><summary>Contents</summary>{m.group(1)}</details>'
    return re.sub(r'<div class="toc">(.*?)</div>', replace, html, count=1, flags=re.DOTALL)


def _highlight_css() -> str:
    """Pygments rules for light and dark; both keep code at 4.5:1 contrast."""
    return "\n".join(
        f"@media (prefers-color-scheme: {scheme}) {{\n"
        + HtmlFormatter(style=style, nobackground=True).get_style_defs(".highlight")
        + "\n}"
        for scheme, style in (("light", "default"), ("dark", "github-dark"))
    )


def parse_page(path: Path) -> Page | None:
    content = path.read_text(encoding="utf-8")

    if not content.startswith("---"):
        return None

    try:
        end = content.index("\n---", 3)
    except ValueError:
        return None

    fm = yaml.safe_load(content[3:end]) or {}
    body = content[end + 4:].lstrip("\n")

    tags_raw = fm.get("tags", [])
    if isinstance(tags_raw, str):
        tags = [t.strip() for t in tags_raw.split(",")]
    else:
        tags = [str(t).strip() for t in tags_raw]

    # URI = path relative to blog root, without extension
    uri = str(path.relative_to(BLOG_ROOT).with_suffix(""))
    # source dir relative to blog root (for asset absolutizing)
    dir_uri = str(path.parent.relative_to(BLOG_ROOT))

    body = _resolve_obsidian_links(body)
    body = _absolutize_assets(body, dir_uri)

    # Close any unclosed fenced code block (old posts omitted the closing ```)
    if len(re.findall(r"^```", body, re.MULTILINE)) % 2 != 0:
        body = body.rstrip() + "\n```\n"

    _MD.reset()
    html = _collapsible_toc(_MD.convert(body))

    title_m = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.DOTALL)
    title = re.sub(r"<[^>]+>", "", title_m.group(1)) if title_m else path.stem
    # Split off the title so the template can put the dates under it
    heading_html = ""
    if title_m and not html[:title_m.start()].strip():
        heading_html, html = title_m.group(0), html[title_m.end():]

    created_raw = fm.get("created", "2000-01-01")
    modified_raw = fm.get("modified", created_raw)

    return Page(
        path=path,
        uri=uri,
        title=title.strip(),
        tags=tags,
        created=_parse_dt(created_raw),
        modified=_parse_dt(modified_raw),
        heading_html=heading_html,
        html=html,
        place=fm.get("place", ""),
        comments=str(fm.get("comments", "false")).lower() == "true",
        description=str(fm.get("description", "")),
        image=str(fm.get("image", "")),
    )


# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------

def build() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    # --- Parse all pages -------------------------------------------------
    all_pages: list[Page] = []
    for path in sorted(BLOG_ROOT.rglob("*.md")):
        if any(d in SKIP_DIRS for d in path.parts):
            continue
        page = parse_page(path)
        if page:
            all_pages.append(page)

    all_pages.sort(key=lambda p: p.created, reverse=True)

    all_tags = sorted({tag for page in all_pages for tag in page.tags})

    # --- Copy source assets to _site (mirror directory structure) --------
    for path in BLOG_ROOT.rglob("*"):
        if any(d in SKIP_DIRS for d in path.parts):
            continue
        if not path.is_file():
            continue
        if path.suffix in SKIP_SUFFIXES or path.suffix == ".md":
            continue
        dest = OUT / path.relative_to(BLOG_ROOT)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)

    # Copy static template assets, appending Pygments CSS to style.css
    combined_css = (TEMPLATES_DIR / "style.css").read_text() + "\n" + _highlight_css() + "\n"
    (OUT / "style.css").write_text(combined_css, encoding="utf-8")
    # Changes with the content, so browsers never pair new HTML with cached CSS
    css_version = hashlib.sha256(combined_css.encode()).hexdigest()[:8]
    shutil.copy2(TEMPLATES_DIR / "favicon.ico", OUT / "favicon.ico")

    # --- Jinja2 environment ----------------------------------------------
    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)), autoescape=False)
    year = datetime.now().year
    base_ctx = {"all_tags": all_tags, "year": year, "css_version": css_version}

    page_tmpl = env.get_template("page.html")
    index_tmpl = env.get_template("index.html")
    tag_tmpl = env.get_template("tag.html")
    sitemap_tmpl = env.get_template("sitemap.xml")

    # --- Render individual pages -----------------------------------------
    for page in all_pages:
        out_dir = OUT / page.uri
        out_dir.mkdir(parents=True, exist_ok=True)
        html = page_tmpl.render(**base_ctx, page=page, current_tag=None)
        (out_dir / "index.html").write_text(html, encoding="utf-8")

    # --- Index (blog-tagged pages only) ----------------------------------
    blog_pages = [p for p in all_pages if "blog" in p.tags]
    html = index_tmpl.render(**base_ctx, pages=blog_pages, current_tag=None)
    (OUT / "index.html").write_text(html, encoding="utf-8")

    # --- Tag pages -------------------------------------------------------
    (OUT / "tags").mkdir(exist_ok=True)
    for tag in all_tags:
        tag_pages = [p for p in all_pages if tag in p.tags]
        out_dir = OUT / "tags" / tag
        out_dir.mkdir(exist_ok=True)
        html = tag_tmpl.render(**base_ctx, pages=tag_pages, current_tag=tag)
        (out_dir / "index.html").write_text(html, encoding="utf-8")

    # --- Sitemap ---------------------------------------------------------
    xml = sitemap_tmpl.render(pages=all_pages)
    (OUT / "sitemap.xml").write_text(xml, encoding="utf-8")

    # --- 404 -------------------------------------------------------------
    html = env.get_template("404.html").render(**base_ctx)
    (OUT / "404.html").write_text(html, encoding="utf-8")

    print(f"Built {len(all_pages)} pages · {len(all_tags)} tags → _site/")


if __name__ == "__main__":
    build()
