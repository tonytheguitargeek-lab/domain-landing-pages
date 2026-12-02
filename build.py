#!/usr/bin/env python3
"""Build static landing pages: shared templates + brands/<slug>/ -> dist/<domain>/.

Each brand has a brand.json, an assets/ folder, and optionally a notes/ folder of
Markdown files that become a Field Notes section (index + one page per note).

Usage:
  python3 build.py              # build every brand (folders starting with "_" are skipped)
  python3 build.py badaudioguy  # build specific brands by folder name

No dependencies beyond the Python 3 standard library.
"""
import datetime
import html
import json
import os
import re
import shutil
import sys
from email.utils import format_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SHARED = ROOT / "shared"
BRANDS = ROOT / "brands"
DIST = ROOT / "dist"

REQUIRED = ["domain", "name", "title", "description", "tagline"]
NOTE_REQUIRED = ["title", "category", "summary"]
ARTICLE_REQUIRED = ["title", "summary", "date", "hero_image", "hero_alt"]
DEFAULT_THEME = {
    "bg": "#0e0f0f",
    "surface": "#161819",
    "screen": "#0a0c0b",
    "line": "#2a2d2e",
    "text": "#ebe8e1",
    "muted": "#a3a19a",
    "accent": "#ffb000",
    "alert": "#ff4d3d",
    "signal": "#5bd67a",
}


class BuildError(Exception):
    pass


def esc(value):
    return html.escape(str(value), quote=True)


def render(template, ctx):
    def sub(match):
        key = match.group(1)
        if key not in ctx:
            raise BuildError("template placeholder {{%s}} has no value" % key)
        return ctx[key]
    return re.sub(r"\{\{\s*(\w+)\s*\}\}", sub, template)


def find_todos(value, path=""):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from find_todos(v, "%s.%s" % (path, k) if path else k)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from find_todos(v, "%s[%d]" % (path, i))
    elif isinstance(value, str) and "TODO" in value:
        yield path


def theme_css(theme):
    merged = dict(DEFAULT_THEME)
    for key, val in theme.items():
        if key not in DEFAULT_THEME:
            raise BuildError("unknown theme key %r (allowed: %s)" % (key, ", ".join(DEFAULT_THEME)))
        if not re.fullmatch(r"#[0-9a-fA-F]{3,8}|[a-z]+", val):
            raise BuildError("theme.%s must be a hex color or color keyword, got %r" % (key, val))
        merged[key] = val
    return ":root{%s}" % "".join("--%s:%s;" % kv for kv in merged.items()), merged


# ---- Markdown (small subset: headings, paragraphs, "- " lists, **bold**, *em*, `code`, [links](url)).
# Paragraphs or list items starting with "TODO:" render as visible "pending" placeholders.
# Container blocks, each opened by a "::: <type> [label]" line and closed by ":::":
#   ::: gallery        numbered build log (see parse_gallery / Site.gallery_html)
#   ::: roadmap Label  "what's next" callout: status label, then normal Markdown; its
#                      "- " list renders as numbered milestones (see roadmap_html)

def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def md_inline(text):
    out = esc(text)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<em>\1</em>", out)

    def link(m):
        rel = ' rel="noopener"' if m.group(2).startswith("http") else ""
        return '<a href="%s"%s>%s</a>' % (m.group(2), rel, m.group(1))
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, out)


def todo_html(text, tag):
    return '<%s class="todo"><span class="todo-tag">Pending</span> %s</%s>' % (
        tag, md_inline(text[len("TODO:"):].strip()), tag)


BLOCK_RE = re.compile(r"^:::[ \t]*(\w+)[ \t]*([^\n]*)\n(.*?)\n:::[ \t]*$", re.M | re.S)
GALLERY_KEYS = {"image", "alt", "title", "caption", "kind"}


def parse_gallery(text):
    """A gallery block holds items separated by blank lines; each item is `key: value` lines."""
    items = []
    for chunk in re.split(r"\n\s*\n", text.strip()):
        item = {}
        for line in chunk.strip().splitlines():
            kv = re.match(r"\s*(\w+):\s*(.*)", line)
            if not kv or kv.group(1) not in GALLERY_KEYS:
                raise BuildError("gallery: can't parse line %r (keys: %s)" % (line, ", ".join(sorted(GALLERY_KEYS))))
            item[kv.group(1)] = kv.group(2).strip()
        missing = [k for k in ("image", "alt", "title") if not item.get(k)]
        if missing:
            raise BuildError("gallery item %r missing %s" % (item.get("image", "?"), ", ".join(missing)))
        items.append(item)
    return items


def image_size(path):
    """(width, height) of a PNG, JPEG, WebP or SVG (viewBox), standard library only."""
    data = path.read_bytes()
    if path.suffix.lower() == ".svg":
        box = re.search(rb'viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)"', data)
        if box:
            return round(float(box.group(1))), round(float(box.group(2)))
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    if data[:2] == b"\xff\xd8":
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                return int.from_bytes(data[i + 7:i + 9], "big"), int.from_bytes(data[i + 5:i + 7], "big")
            i += 2 + int.from_bytes(data[i + 2:i + 4], "big")
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        chunk = data[12:16]
        if chunk == b"VP8X":  # extended (alpha, etc.): 24-bit little-endian width-1 / height-1
            return int.from_bytes(data[24:27], "little") + 1, int.from_bytes(data[27:30], "little") + 1
        if chunk == b"VP8L":  # lossless: 14-bit width-1 / height-1 packed after a 0x2f signature byte
            bits = int.from_bytes(data[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
        if chunk == b"VP8 ":  # lossy: 14-bit sizes after the frame start code
            return (int.from_bytes(data[26:28], "little") & 0x3FFF,
                    int.from_bytes(data[28:30], "little") & 0x3FFF)
    raise BuildError("%s: can't read image size (PNG, JPEG, WebP, or SVG with a viewBox)" % path.name)


def roadmap_html(label, inner, indent):
    status = ""
    if label.strip():
        status = '%s  <p class="roadmap-status"><span class="roadmap-dot" aria-hidden="true"></span>%s</p>\n' % (
            indent, md_inline(label.strip()))
    return '%s<aside class="roadmap">\n%s%s\n%s</aside>' % (
        indent, status, md_blocks(inner, indent + "  "), indent)


SPEC_STATUSES = {"Reported", "Confirmed", "Configured", "Inspected", "Measured", "TBD"}
FIGURE_KEYS = {"image", "alt", "caption"}
FINDING_KEYS = (("observed", "Observed"), ("window", "Test window"), ("evidence", "Evidence"),
                ("interpretation", "Interpretation"), ("confidence", "Confidence"),
                ("disprove", "What would disprove it"))


def parse_keys(text, allowed, what):
    """`key: value` lines -> dict, rejecting unknown keys."""
    out = {}
    for line in text.strip().splitlines():
        if not line.strip():
            continue
        kv = re.match(r"\s*(\w+):\s*(.*)", line)
        if not kv or kv.group(1) not in allowed:
            raise BuildError("%s: can't parse line %r (keys: %s)" % (what, line, ", ".join(sorted(allowed))))
        out[kv.group(1)] = kv.group(2).strip()
    return out


def sidebar_html(label, inner, indent):
    if not label.strip():
        raise BuildError("sidebar needs a title: ::: sidebar Title")
    return '%s<aside class="sidebar">\n%s  <h3>%s</h3>\n%s\n%s</aside>' % (
        indent, indent, md_inline(label.strip()), md_blocks(inner, indent + "  "), indent)


def specs_html(label, inner, indent):
    """"Label | value | status" lines; status is optional and must be one of SPEC_STATUSES."""
    rows = []
    for line in inner.strip().splitlines():
        if not line.strip():
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) not in (2, 3) or not parts[0] or not parts[1]:
            raise BuildError("specs line %r needs 'Label | value' or 'Label | value | status'" % line)
        status = ""
        if len(parts) == 3:
            if parts[2] not in SPEC_STATUSES:
                raise BuildError("specs status %r (use: %s)" % (parts[2], ", ".join(sorted(SPEC_STATUSES))))
            status = ' <span class="spec-status">%s</span>' % esc(parts[2])
        rows.append('%s    <div><dt>%s</dt><dd>%s%s</dd></div>' % (indent, md_inline(parts[0]), md_inline(parts[1]), status))
    if not rows:
        raise BuildError("specs block is empty")
    title = '%s  <h3>%s</h3>\n' % (indent, md_inline(label.strip())) if label.strip() else ""
    return '%s<aside class="specs">\n%s%s  <dl>\n%s\n%s  </dl>\n%s</aside>' % (
        indent, title, indent, "\n".join(rows), indent, indent)


def finding_html(label, inner, indent):
    data = parse_keys(inner, {k for k, _ in FINDING_KEYS}, "finding")
    if not data.get("observed"):
        raise BuildError("finding needs an observed: line")
    if not label.strip():
        raise BuildError("finding needs a title: ::: finding Title")
    rows = "\n".join('%s    <div><dt>%s</dt><dd>%s</dd></div>' % (indent, name, md_inline(data[k]))
                     for k, name in FINDING_KEYS if data.get(k))
    return '%s<aside class="finding">\n%s  <h3>%s</h3>\n%s  <dl>\n%s\n%s  </dl>\n%s</aside>' % (
        indent, indent, md_inline(label.strip()), indent, rows, indent, indent)


def md_to_html(src, indent="          ", render_gallery=None, render_figure=None):
    parts, pos = [], 0
    for m in BLOCK_RE.finditer(src):
        kind, label, inner = m.group(1), m.group(2), m.group(3)
        parts.append(md_blocks(src[pos:m.start()], indent))
        if kind == "gallery":
            if render_gallery is None:
                raise BuildError("gallery blocks aren't supported here")
            parts.append(render_gallery(parse_gallery(inner), indent, label.strip()))
        elif kind == "roadmap":
            parts.append(roadmap_html(label, inner, indent))
        elif kind == "sidebar":
            parts.append(sidebar_html(label, inner, indent))
        elif kind == "specs":
            parts.append(specs_html(label, inner, indent))
        elif kind == "finding":
            parts.append(finding_html(label, inner, indent))
        elif kind == "figure":
            if render_figure is None:
                raise BuildError("figure blocks aren't supported here")
            parts.append(render_figure(parse_keys(inner, FIGURE_KEYS, "figure"), indent))
        else:
            raise BuildError("unknown block type ::: %s (known: figure, finding, gallery, roadmap, sidebar, specs)" % kind)
        pos = m.end()
    parts.append(md_blocks(src[pos:], indent))
    return "\n".join(p for p in parts if p)


def md_blocks(src, indent):
    blocks = []
    if not src.strip():
        return ""
    for block in re.split(r"\n\s*\n", src.strip()):
        lines = [l.rstrip() for l in block.strip().splitlines()]
        heading = re.match(r"(#{1,4})\s+(.+?)(?:\s+\{#([a-z0-9-]+)\})?\s*$", lines[0])
        if heading and len(lines) == 1:
            # "## Title {#anchor}" pins a stable id that other pages can link to.
            level = max(2, len(heading.group(1)))
            text = heading.group(2).strip()
            anchor = heading.group(3) or slugify(text)
            blocks.append('<h%d id="%s">%s</h%d>' % (level, anchor, md_inline(text), level))
        elif all(l.startswith("- ") for l in lines):
            items = []
            for l in lines:
                item = l[2:].strip()
                items.append(todo_html(item, "li") if item.startswith("TODO:")
                             else "<li>%s</li>" % md_inline(item))
            blocks.append("<ul>\n%s\n%s</ul>" % ("\n".join(indent + "  " + i for i in items), indent))
        else:
            text = " ".join(l.strip() for l in lines)
            blocks.append(todo_html(text, "p") if text.startswith("TODO:") else "<p>%s</p>" % md_inline(text))
    return "\n".join(indent + b for b in blocks)


def human_date(iso, short=False):
    d = datetime.date.fromisoformat(iso)
    return "%s %d, %d" % (d.strftime("%b" if short else "%B"), d.day, d.year)


def checked_date(meta, key):
    """An optional YYYY-MM-DD front-matter date, or None."""
    value = meta.get(key)
    if value and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise BuildError("%s: %s must be YYYY-MM-DD" % (meta.get("title", "?"), key))
    return value or None


def kicker_text(meta):
    """The label above a feature title: its series, or a one-off kicker."""
    return meta.get("series") or meta.get("kicker") or "Feature"


def checked_time(meta, key, date):
    """An optional, real ISO timestamp with a UTC offset, on the given date; or None."""
    value = meta.get(key)
    if value and not re.fullmatch(re.escape(date) + r"T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}", value):
        raise BuildError("%s: %s must be %sThh:mm:ss with a UTC offset" % (meta.get("title", "?"), key, date))
    return value or None


def parse_note(path):
    """Split a note into (front-matter dict, markdown body). Front matter is `key: value`
    lines between --- markers; indented `- item` lines make the previous key a list."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise BuildError("%s: missing --- front matter" % path.name)
    end = text.find("\n---\n", 4)
    if end < 0:
        raise BuildError("%s: front matter not closed with ---" % path.name)
    meta, key = {}, None
    for line in text[4:end].splitlines():
        if not line.strip():
            continue
        item = re.match(r"\s+-\s+(.*)", line)
        if item and key:
            if not isinstance(meta[key], list):
                meta[key] = []
            meta[key].append(item.group(1).strip())
            continue
        kv = re.match(r"(\w+):\s*(.*)", line)
        if not kv:
            raise BuildError("%s: can't parse front matter line %r" % (path.name, line))
        key = kv.group(1)
        meta[key] = kv.group(2).strip()
    return meta, text[end + 5:]


# ---- Page assembly

class Site:
    def __init__(self, brand_dir, cfg, templates, shared_css, warn):
        self.dir = brand_dir
        self.cfg = cfg
        self.t = templates
        self.shared_css = shared_css
        self.warn = warn
        self.domain = cfg["domain"]
        self.base_url = "https://%s/" % (cfg.get("canonical_host") or self.domain)
        self.indexable = cfg.get("indexable", True)
        self.css_vars, self.theme = theme_css(cfg.get("theme", {}))
        self.out = DIST / self.domain
        self.urls = []
        self.lastmod = {}
        self.og_image = self._og_image()

    def analytics_html(self):
        # Cloudflare Web Analytics: the README's one allowed script / third-party request.
        # Only brands with "cloudflare_analytics_token" in brand.json get it.
        token = self.cfg.get("cloudflare_analytics_token")
        if not token or os.environ.get("NO_ANALYTICS"):  # NO_ANALYTICS=1 for local previews
            return ""
        if not re.fullmatch(r"[0-9a-f]{32}", token):
            raise BuildError("cloudflare_analytics_token should be 32 hex characters")
        return ("<!-- Cloudflare Web Analytics --><script type='module' "
                "src='https://static.cloudflareinsights.com/beacon.min.js' "
                "data-cf-beacon='{\"token\": \"%s\"}'></script>"
                "<!-- End Cloudflare Web Analytics -->" % token)

    def _og_image(self):
        """Absolute URL + size of the link-preview image. Previews need an absolute URL, so it
        uses ASSET_BASE_URL when set (the Pages workflow passes the site's live base URL, so
        previews work on the temporary github.io address and later on the custom domain),
        otherwise the canonical host."""
        og = self.cfg.get("og_image")
        if not (og and (self.dir / og).is_file()):
            self.warn("og_image missing (%s) — 1200x630 PNG/JPG for link previews" % og)
            return None
        return self.og_for(og, "%s: %s" % (self.cfg["name"], self.cfg["tagline"]))

    def og_for(self, rel, alt):
        """(absolute URL, width, height, alt) for a link-preview image under the brand folder."""
        base = os.environ.get("ASSET_BASE_URL", "").strip() or self.base_url
        width, height = image_size(self.dir / rel)
        if (width, height) != (1200, 630):
            self.warn("%s is %dx%d; 1200x630 is recommended for link previews" % (rel, width, height))
        return base.rstrip("/") + "/" + rel, width, height, alt

    def icon_links(self, root):
        links = []
        favicon = self.cfg.get("favicon")
        if favicon and (self.dir / favicon).is_file():
            kind = ' type="image/svg+xml"' if favicon.endswith(".svg") else ""
            links.append('<link rel="icon" href="%s%s"%s>' % (root, esc(favicon), kind))
        if (self.dir / "assets" / "favicon.ico").is_file():
            links.insert(0, '<link rel="icon" href="%sfavicon.ico" sizes="16x16 32x32 48x48">' % root)
        touch = self.cfg.get("apple_touch_icon")
        if touch and (self.dir / touch).is_file():
            links.append('<link rel="apple-touch-icon" href="%s%s">' % (root, esc(touch)))
        return "\n".join(links)

    def social_html(self):
        """Footer row of the brand's own profiles (brand.json "social": [{label, url}])."""
        items = []
        for link in self.cfg.get("social", []):
            url = link.get("url", "")
            if not url.startswith("https://"):
                raise BuildError("social link %r must be an https:// URL" % link.get("label"))
            items.append('        <li><a href="%s" rel="me noopener">%s<span aria-hidden="true"> &#8599;</span>'
                         '<span class="visually-hidden"> (%s profile)</span></a></li>'
                         % (esc(url), esc(link["label"]), esc(self.cfg["name"])))
        if not items:
            return ""
        return ('    <nav class="social" aria-label="%s elsewhere">\n      <ul>\n%s\n      </ul>\n    </nav>'
                % (esc(self.cfg["name"]), "\n".join(items)))

    def write_page(self, rel_path, title, description, content, og_type="website", main_class="home",
                   og_image=None, head_extra="", social_title=None, social_description=None, lastmod=None, error_page=False, crumbs=(), schema=()):
        """rel_path is "" for the home page or e.g. "field-notes/triax-connectors/".
        og_image overrides the brand's link-preview image for this page; social_title is the
        og:title when it should differ from the search title; lastmod goes in the sitemap.
        error_page writes rel_path itself (404.html): absolute links, noindex, not in the sitemap.
        crumbs is [(name, rel_path)] after the home page; schema is extra schema.org objects."""
        depth = rel_path.count("/")
        root = "../" * depth if not error_page else (os.environ.get("ASSET_BASE_URL", "").strip() or self.base_url).rstrip("/") + "/"
        url = self.base_url + rel_path
        og_meta, card = "", "summary"
        og = og_image or self.og_image
        if og:
            og_url, og_w, og_h, alt = og
            og_meta = ('<meta property="og:image" content="%s">\n'
                       '<meta property="og:image:width" content="%d">\n'
                       '<meta property="og:image:height" content="%d">\n'
                       '<meta property="og:image:alt" content="%s">\n'
                       '<meta name="twitter:image" content="%s">\n'
                       '<meta name="twitter:image:alt" content="%s">') % (
                esc(og_url), og_w, og_h, esc(alt), esc(og_url), esc(alt))
            card = "summary_large_image"
        ctx = {
            "lang": esc(self.cfg.get("lang", "en")),
            "og_locale": esc(self.cfg.get("og_locale", "en_US")),
            "og_type": og_type,
            "title": esc(title),
            "social_title": esc(social_title or title),
            "social_description": esc(social_description or description),
            "description": esc(description),
            "robots_meta": "" if self.indexable and not error_page else '<meta name="robots" content="noindex, nofollow">',
            "canonical_url": esc(url),
            "canonical_link": "" if error_page else '<link rel="canonical" href="%s">' % esc(url),
            "theme_color": esc(self.theme["bg"]),
            "name": esc(self.cfg["name"]),
            "og_image_meta": og_meta,
            "head_extra": "\n".join(x for x in (head_extra, self.schema_html(crumbs, schema)) if x),
            "twitter_card": card,
            "icon_links": self.icon_links(root),
            "theme_css": self.css_vars,
            "shared_css": self.shared_css.strip(),
            "eyebrow": esc(self.cfg.get("eyebrow", "")),
            "domain": esc(self.domain),
            "home_href": root or "./",
            "site_nav": self.site_nav_html(root, rel_path),
            "feed_link": self.feed_link(),
            "main_class": main_class,
            "content": content,
            "year": str(datetime.date.today().year),
            "copyright_holder": esc(self.cfg.get("copyright_holder", self.cfg["name"])),
            "social_html": self.social_html(),
            "analytics_html": self.analytics_html(),
        }
        target = self.out / rel_path if error_page else self.out / rel_path / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(self.t["layout"], ctx), encoding="utf-8")
        if not error_page:
            self.urls.append(url)
            self.lastmod[url] = lastmod

    def site_nav_html(self, root, rel_path):
        """Header links to the features and field notes indexes."""
        links = [self.cfg[k] for k in ("projects", "notes") if self.cfg.get(k)]
        if not links:
            return ""
        items = "".join('<li><a href="%s%s/"%s>%s</a></li>' % (
            root, esc(c["path"]), ' aria-current="page"' if rel_path == c["path"] + "/" else "", esc(c["title"])) for c in links)
        return '    <nav class="site-nav" aria-label="Site"><ul>%s</ul></nav>\n' % items

    def feed_link(self):
        if not self.cfg.get("articles"):
            return ""
        return '<link rel="alternate" type="application/rss+xml" title="%s" href="%sfeed.xml">' % (
            esc(self.cfg["name"]), esc(self.base_url))

    # -- structured data (schema.org JSON-LD; brand.json "structured_data": true). Data only, never executed.

    def jsonld(self, data):
        # "<" is escaped so no value can close the script element.
        return '<script type="application/ld+json">%s</script>' % json.dumps(
            dict({"@context": "https://schema.org"}, **data), ensure_ascii=False).replace("<", "\\u003c")

    def organization(self):
        return {"@type": "Organization", "@id": self.base_url + "#organization", "name": self.cfg["name"], "url": self.base_url}

    def schema_html(self, crumbs, schema):
        if not self.cfg.get("structured_data"):
            return ""
        blocks = list(schema)
        if crumbs:
            trail = [(self.cfg["name"], "")] + list(crumbs)
            blocks.append({"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": i, "name": n, "item": self.base_url + p} for i, (n, p) in enumerate(trail, 1)]})
        return "\n".join(self.jsonld(b) for b in blocks)

    # -- responsive images

    def small_srcset(self, rel, root, sizes):
        """srcset when a smaller copy named <name>-small.webp sits beside the image."""
        path = self.dir / rel
        small = path.with_name(path.stem + "-small.webp")
        if path.suffix.lower() == ".svg" or not small.is_file():
            return ""
        return ' srcset="%s%s %dw, %s%s %dw" sizes="%s"' % (
            root, esc(small.relative_to(self.dir).as_posix()), image_size(small)[0], root, esc(rel), image_size(path)[0], sizes)

    # -- home

    def hero_art_html(self):
        art = self.cfg.get("hero_art")
        if not art or not art.get("src"):
            return ""
        src = art["src"]
        path = self.dir / src
        if not path.is_file():
            self.warn("hero_art.src %s not found" % src)
            return ""
        if path.suffix.lower() == ".svg":
            # Inline SVG: zero extra requests, and CSS theme vars can style it.
            media = re.sub(r"<\?xml[^>]*\?>\s*", "", path.read_text(encoding="utf-8")).strip()
        else:
            media = '<img src="%s" alt="%s" width="640" height="360" decoding="async">' % (
                esc(src), esc(art.get("alt", "")))
        left, right = art.get("caption_left", ""), art.get("caption_right", "")
        caption = ""
        if left or right:
            caption = '\n        <figcaption><span>%s</span><span class="alert">%s</span></figcaption>' % (
                esc(left), esc(right))
        return '      <figure class="hero-art">\n        %s%s\n      </figure>' % (media, caption)

    @staticmethod
    def cta_inner(num, label, blurb):
        return ('<span class="cta-num" aria-hidden="true">%02d</span>'
                '<span class="cta-label">%s</span>'
                '<span class="cta-blurb">%s</span>' % (num, esc(label), esc(blurb)))

    def ctas_html(self, ctas):
        items = []
        for i, cta in enumerate(ctas, 1):
            href = cta.get("href", "").strip()
            status = esc(cta.get("status", ""))
            inner = self.cta_inner(i, cta["label"], cta.get("blurb", ""))
            if href:
                inner += '<span class="cta-status" aria-hidden="true">%s &rarr;</span>' % (status or "Open")
                ext = ' rel="noopener"' if href.startswith("http") else ""
                items.append('        <li><a class="cta" href="%s"%s>%s</a></li>' % (esc(href), ext, inner))
            else:
                # No destination yet: render as a non-interactive card rather than a dead link.
                inner += '<span class="cta-status">%s</span>' % (status or "Coming soon")
                items.append('        <li><div class="cta is-pending">%s</div></li>' % inner)
        return "\n".join(items)

    def featured_html(self, articles):
        """The lead feature (featured_article), then any more_features as smaller cards."""
        lead = self.cfg.get("featured_article")
        more = self.cfg.get("more_features", [])
        if isinstance(more, int):  # a number means the newest other articles
            newest = sorted((m for m, _ in articles if m["slug"] != lead), key=lambda m: m["date"], reverse=True)
            more = [m["slug"] for m in newest[:more]]
        slugs = ([lead] if lead else []) + more
        return "\n".join(self.feature_card(s, articles, s == lead) for s in slugs)

    def feature_card(self, slug, articles, lead):
        meta = next((m for m, _ in articles if m["slug"] == slug), None)
        if meta is None:
            raise BuildError("featured article %r has no matching article" % slug)
        art = meta.get("feature_image") or meta["hero_image"]
        w, h = image_size(self.dir / art)
        kicker = "%s &middot; %s" % (esc(kicker_text(meta)), esc(human_date(meta["date"], short=True)))
        return (
            '    <a class="feature%s" href="%s/">\n'
            '      <img class="feature-art" src="%s" alt="" width="%d" height="%d" decoding="async">\n'
            '      <span class="feature-copy">'
            '<span class="feature-kicker"><span class="feature-dot" aria-hidden="true"></span>%s</span>'
            '<span class="feature-title">%s</span>'
            '<span class="feature-text">%s</span>'
            '<span class="cta-status" aria-hidden="true">Read the story &rarr;</span></span>\n'
            '    </a>' % ("" if lead else " is-secondary", esc(slug), esc(art), w, h, kicker, esc(meta.get("short_title", meta["title"])),
                         esc(meta.get("feature_text") or meta.get("dek") or meta["summary"])))

    def build_home(self, notes_cfg, notes, articles=()):
        cfg = self.cfg
        intro = cfg.get("intro", [])
        if isinstance(intro, str):
            intro = [intro]
        ctas = cfg.get("ctas", [])
        notes_link = ""
        if notes_cfg:
            link = notes_cfg.get("home_link", {})
            count = len(notes)
            inner = self.cta_inner(len(ctas) + 1, link.get("label", notes_cfg["title"]), link.get("blurb", ""))
            inner += '<span class="cta-status" aria-hidden="true">%d note%s &rarr;</span>' % (
                count, "" if count == 1 else "s")
            notes_link = '      <a class="cta cta-wide" href="%s/">%s</a>' % (notes_cfg["path"], inner)
        content = render(self.t["home"], {
            "name": esc(cfg["name"]),
            "tagline": esc(cfg["tagline"]),
            "intro_html": "\n".join("          <p>%s</p>" % esc(p) for p in intro),
            "hero_art_html": self.hero_art_html(),
            "cta_heading": esc(cfg.get("cta_heading", "Links")),
            "ctas_html": self.ctas_html(ctas),
            "notes_link_html": notes_link,
            "featured_html": self.featured_html(articles),
        })
        org = self.organization()
        if cfg.get("social"):
            org["sameAs"] = [s["url"] for s in cfg["social"]]
        if cfg.get("apple_touch_icon"):
            org["logo"] = self.base_url + cfg["apple_touch_icon"]
        site = {"@type": "WebSite", "name": cfg["name"], "url": self.base_url, "description": cfg["description"],
                "inLanguage": cfg.get("lang", "en"), "publisher": {"@id": org["@id"]}}
        self.write_page("", cfg["title"], cfg["description"], content, schema=[site, org])

    # -- field notes

    def load_notes(self, notes_cfg):
        cats = {c["slug"]: c for c in notes_cfg.get("categories", [])}
        notes = []
        folder = self.dir / notes_cfg.get("dir", "notes")
        for path in sorted(folder.glob("*.md")):
            meta, body = parse_note(path)
            missing = [k for k in NOTE_REQUIRED if not meta.get(k)]
            if missing:
                raise BuildError("%s: missing %s" % (path.name, ", ".join(missing)))
            if meta["category"] not in cats:
                raise BuildError("%s: unknown category %r (known: %s)" % (
                    path.name, meta["category"], ", ".join(cats)))
            meta["slug"] = meta.get("slug") or path.stem
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", meta["slug"]):
                raise BuildError("%s: slug %r must be lowercase words joined by hyphens" % (path.name, meta["slug"]))
            for line in (body + "\n" + json.dumps(meta)).splitlines():
                for todo in re.findall(r"TODO:[^\"\n]*", line):
                    self.warn("%s: %s" % (path.name, todo.strip()))
            notes.append((meta, body))
        notes.sort(key=lambda n: n[0]["title"].lower())
        return cats, notes

    def resource_html(self, meta):
        rows = []
        for key, label in (("video_title", "Video"), ("creator", "Creator"), ("series", "Series"),
                           ("published", "Published")):
            if meta.get(key):
                value = esc(meta[key])
                if key == "creator":
                    value += " (YouTube)"
                rows.append('            <div><dt>%s</dt><dd>%s</dd></div>' % (label, value))
        covers = meta.get("covers")
        if covers:
            covers = covers if isinstance(covers, list) else [covers]
            rows.append('            <div><dt>Covers</dt><dd><ul>%s</ul></dd></div>' % "".join(
                "<li>%s</li>" % esc(c) for c in covers))
        link = ""
        if meta.get("video_url"):
            link = ('\n          <a class="button" href="%s" rel="noopener">Watch on YouTube'
                    ' <span aria-hidden="true">&#8599;</span></a>') % esc(meta["video_url"])
        return ('        <aside class="resource" aria-label="Source">\n'
                '          <p class="resource-label">Source</p>\n'
                '          <dl>\n%s\n          </dl>%s\n'
                '        </aside>') % ("\n".join(rows), link)

    def gallery_html(self, items, indent, root, variant=""):
        """Chronological build log: numbered figures, each linking to its full-size image.
        "::: gallery wide" shows one image per row at its natural shape (screenshots)."""
        if variant not in ("", "wide"):
            raise BuildError("unknown gallery variant %r (use 'wide' or nothing)" % variant)
        steps = []
        for i, item in enumerate(items, 1):
            rel = item["image"].lstrip("/")
            path = self.dir / "assets" / rel
            if not path.is_file():
                raise BuildError("gallery image assets/%s not found" % rel)
            w, h = image_size(path)
            kind = item.get("kind") or ("photo" if path.suffix.lower() in (".jpg", ".jpeg") else "render")
            src = "%sassets/%s" % (root, esc(rel))
            small = self.small_srcset("assets/" + rel, root, "(min-width: 56rem) 690px, calc(100vw - 6rem)" if variant == "wide"
                                      else "(min-width: 40rem) 7rem, 4rem" if h > w * 1.5  # tall images are shown narrower
                                      else "(min-width: 40rem) 14rem, 8rem")
            caption = '<span class="build-text">%s</span>' % md_inline(item["caption"]) if item.get("caption") else ""
            steps.append(
                '%s  <li class="build-step is-%s">\n'
                '%s    <figure>\n'
                '%s      <a class="build-media" href="%s"><img src="%s"%s alt="%s" width="%d" height="%d"'
                ' loading="lazy" decoding="async"><span class="visually-hidden"> (open full-size image)</span></a>\n'
                '%s      <figcaption><span class="build-meta"><span class="build-num">%02d</span> &middot; %s</span>'
                '<span class="build-title">%s</span>%s</figcaption>\n'
                '%s    </figure>\n'
                '%s  </li>' % (indent, esc(kind), indent, indent, src, src, small, esc(item["alt"]), w, h,
                               indent, i, esc(kind.capitalize()), md_inline(item["title"]), caption, indent, indent))
        cls = "build-log is-wide" if variant == "wide" else "build-log"
        return '%s<ol class="%s">\n%s\n%s</ol>' % (indent, cls, "\n".join(steps), indent)

    def figure_html(self, item, indent, root):
        """One image (PNG, JPEG, WebP or SVG) with alt text and an optional caption."""
        for key in ("image", "alt"):
            if not item.get(key):
                raise BuildError("figure missing %s" % key)
        rel = item["image"].lstrip("/")
        path = self.dir / "assets" / rel
        if not path.is_file():
            raise BuildError("figure image assets/%s not found" % rel)
        w, h = image_size(path)
        src = "%sassets/%s" % (root, esc(rel))
        caption = '\n%s  <figcaption>%s</figcaption>' % (indent, md_inline(item["caption"])) if item.get("caption") else ""
        return ('%s<figure class="figure">\n%s  <a href="%s"><img src="%s"%s alt="%s" width="%d" height="%d"'
                ' loading="lazy" decoding="async"><span class="visually-hidden"> (open full-size image)</span></a>%s\n%s</figure>'
                % (indent, indent, src, src, self.small_srcset("assets/" + rel, root, "(min-width: 48rem) 600px, calc(100vw - 4.6rem)"),
                   esc(item["alt"]), w, h, caption, indent))

    def page_schema(self, kind, name, description, rel_path, modified=None):
        data = {"@type": kind, "name": name, "description": description, "url": self.base_url + rel_path,
                "publisher": self.organization()}
        if modified:
            data["dateModified"] = modified
        return data

    def build_notes(self, notes_cfg, cats, notes):
        path = notes_cfg["path"]
        title = notes_cfg["title"]
        name = self.cfg["name"]

        for meta, body in notes:
            cat = cats[meta["category"]]
            content = render(self.t["note"], {
                "name": esc(name),
                "notes_title": esc(title),
                "notes_title_lower": esc(title.lower()),
                "note_title": esc(meta["title"]),
                "note_short_title": esc(meta.get("short_title", meta["title"])),
                "note_summary": esc(meta["summary"]),
                "category_slug": esc(cat["slug"]),
                "category_name": esc(cat["name"]),
                "resource_html": self.resource_html(meta),
                "related_html": self.related_html(meta, "../../"),
                "body_html": md_to_html(body, render_gallery=lambda items, ind, v: self.gallery_html(items, ind, "../../", v),
                                        render_figure=lambda item, ind: self.figure_html(item, ind, "../../")),
            })
            self.write_page("%s/%s/" % (path, meta["slug"]),
                            meta.get("seo_title", "%s — %s — %s" % (meta["title"], title, name)),
                            meta["summary"], content, og_type="article", main_class="page",
                            lastmod=checked_date(meta, "updated"),
                            crumbs=[(title, path + "/"), (meta.get("short_title", meta["title"]), "%s/%s/" % (path, meta["slug"]))],
                            schema=[self.page_schema("WebPage", meta["title"], meta["summary"], "%s/%s/" % (path, meta["slug"]),
                                                     checked_date(meta, "updated"))])

        jump, sections = [], []
        for slug, cat in cats.items():
            in_cat = [m for m, _ in notes if m["category"] == slug]
            if not in_cat:
                continue  # empty categories stay hidden until something is filed
            jump.append('        <li><a href="#%s">%s <span class="count">%d</span></a></li>' % (
                esc(slug), esc(cat["name"]), len(in_cat)))
            cards = "\n".join(
                '        <li><a class="note-card" href="%s/">'
                '<span class="note-card-kicker">%s</span>'
                '<span class="note-card-title">%s</span>'
                '<span class="note-card-summary">%s</span></a></li>' % (
                    esc(m["slug"]), esc("Video · " + m["creator"]) if m.get("creator") else "Note",
                    esc(m["title"]), esc(m["summary"]))
                for m in in_cat)
            listing = '      <ul class="note-list">\n%s\n      </ul>' % cards
            sections.append(
                '    <section class="note-cat" id="%s" aria-labelledby="cat-%s">\n'
                '      <h2 id="cat-%s">%s</h2>\n'
                '      <p class="cat-blurb">%s</p>\n%s\n'
                '    </section>' % (esc(slug), esc(slug), esc(slug), esc(cat["name"]),
                                    esc(cat.get("blurb", "")), listing))
        content = render(self.t["notes_index"], {
            "name": esc(name),
            "notes_title": esc(title),
            "notes_intro": esc(notes_cfg.get("intro", "")),
            "cat_jump_html": "\n".join(jump),
            "categories_html": "\n\n".join(sections),
        })
        self.write_page(path + "/", notes_cfg.get("seo_title", "%s — %s" % (title, name)), notes_cfg["description"], content,
                        main_class="page", crumbs=[(title, path + "/")],
                        schema=[self.page_schema("CollectionPage", title, notes_cfg["description"], path + "/")])

    # -- articles: root-level project stories, /<slug>/

    def load_articles(self):
        cfg = self.cfg.get("articles")
        if not cfg:
            return []
        reserved = {"assets", (self.cfg.get("notes") or {}).get("path"), (self.cfg.get("projects") or {}).get("path")}
        articles = []
        for path in sorted((self.dir / cfg.get("dir", "articles")).glob("*.md")):
            meta, body = parse_note(path)
            missing = [k for k in ARTICLE_REQUIRED if not meta.get(k)]
            if missing:
                raise BuildError("%s: missing %s" % (path.name, ", ".join(missing)))
            meta["slug"] = meta.get("slug") or path.stem
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", meta["slug"]) or meta["slug"] in reserved:
                raise BuildError("%s: slug %r is not a usable URL segment" % (path.name, meta["slug"]))
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", meta["date"]):
                raise BuildError("%s: date must be YYYY-MM-DD" % path.name)
            if meta.get("hero_layout", "square") not in ("square", "wide"):
                raise BuildError("%s: hero_layout must be square or wide" % path.name)
            for key in ("hero_image", "hero_small", "feature_image", "og_image"):
                if meta.get(key) and not (self.dir / meta[key]).is_file():
                    raise BuildError("%s: %s %s not found" % (path.name, key, meta[key]))
            if meta.get("series") and meta["series"] not in self.cfg.get("series", []):
                raise BuildError("%s: unknown series %r (known: %s)" % (path.name, meta["series"], ", ".join(self.cfg.get("series", []))))
            for line in body.splitlines():
                for todo in re.findall(r"TODO:.*", line):
                    self.warn("%s: %s" % (path.name, todo.strip()))
            articles.append((meta, body))
        # Articles in the same series are related automatically, ahead of the hand-picked links.
        for meta, _ in articles:
            same = [m for m, _ in articles if m is not meta and meta.get("series") and m.get("series") == meta["series"]]
            picked = meta.get("related") or []
            picked = [picked] if isinstance(picked, str) else picked
            have = {p.partition("|")[2].strip() for p in picked}
            meta["related"] = ["%s | %s/" % (m.get("short_title", m["title"]), m["slug"]) for m in same if m["slug"] + "/" not in have] + picked
        return articles

    def related_html(self, meta, root):
        """Optional front-matter list 'related:' of "Label | site/relative/path" lines."""
        items = meta.get("related") or []
        if isinstance(items, str):
            items = [items]
        links = []
        for item in items:
            label, _, href = (p.strip() for p in item.partition("|"))
            if not href:
                raise BuildError("related item %r needs 'Label | path'" % item)
            links.append('          <li><a href="%s%s">%s <span aria-hidden="true">&rarr;</span></a></li>'
                         % (root, esc(href), esc(label)))
        if not links:
            return ""
        return ('      <nav class="related" aria-labelledby="related-heading">\n'
                '        <h2 id="related-heading">More from the bench</h2>\n        <ul>\n%s\n        </ul>\n'
                '      </nav>' % "\n".join(links))

    def hero_srcset(self, meta, root, full_width):
        """Optional front matter hero_small: a smaller copy of the hero for phones."""
        small = meta.get("hero_small")
        if not small:
            return ""
        sizes = ("(min-width: 68rem) 1004px, calc(100vw - 4rem)" if meta.get("hero_layout") == "wide"
                 else "(min-width: 56rem) 19rem, min(20rem, calc(100vw - 4.6rem))")
        return ' srcset="%s%s %dw, %s%s %dw" sizes="%s"' % (
            root, esc(small), image_size(self.dir / small)[0], root, esc(meta["hero_image"]), full_width, sizes)

    def article_jsonld(self, meta, og, published, modified):
        """schema.org Article data (brand.json "structured_data": true). Data only, never executed."""
        name, url = self.cfg["name"], self.base_url + meta["slug"] + "/"
        data = {"@type": "Article", "headline": meta["title"],
                "description": meta["summary"], "mainEntityOfPage": url, "datePublished": published,
                "dateModified": modified, "author": {"@type": "Person", "name": meta.get("author", name), "url": self.base_url},
                "publisher": self.organization()}
        if meta.get("series"):
            data["articleSection"] = meta["series"]
        image = og or self.og_image
        if image:
            data["image"] = [image[0]]
        return self.jsonld(data)

    def build_articles(self, articles):
        name = self.cfg["name"]
        for meta, body in articles:
            root = "../"
            w, h = image_size(self.dir / meta["hero_image"])
            projects = self.cfg.get("projects")
            crumb = ('        <li><a href="%s%s/">%s</a></li>\n' % (root, esc(projects["path"]), esc(projects["title"]))
                     if projects else "")
            content = render(self.t["article"], {
                "name": esc(name),
                "projects_crumb": crumb,
                "short_title": esc(meta.get("short_title", meta["title"])),
                "head_class": " is-wide" if meta.get("hero_layout") == "wide" else "",
                "kicker": esc(kicker_text(meta)),
                "title": esc(meta["title"]),
                "dek": esc(meta.get("dek", "")),
                "date_iso": esc(meta["date"]),
                "date_human": esc(human_date(meta["date"])),
                "author": esc(meta.get("author", name)),
                "hero_src": root + esc(meta["hero_image"]),
                "hero_alt": esc(meta["hero_alt"]),
                "hero_w": str(w),
                "hero_h": str(h),
                "hero_srcset": self.hero_srcset(meta, root, w),
                "body_html": md_to_html(body, render_gallery=lambda items, ind, v: self.gallery_html(items, ind, root, v),
                                        render_figure=lambda item, ind: self.figure_html(item, ind, root)),
                "related_html": self.related_html(meta, root),
            })
            og = self.og_for(meta["og_image"], meta.get("og_image_alt", meta["title"])) if meta.get("og_image") else None
            modified = checked_date(meta, "updated") or meta["date"]
            published_at = checked_time(meta, "published_at", meta["date"]) or meta["date"]
            modified_at = checked_time(meta, "updated_at", modified) or (
                published_at if modified == meta["date"] else modified)
            head = '<meta property="article:published_time" content="%s">' % esc(published_at)
            if self.cfg.get("structured_data"):
                head += "\n" + self.article_jsonld(meta, og, published_at, modified_at)
            self.write_page("%s/" % meta["slug"], meta.get("seo_title", "%s — %s" % (meta["title"], name)),
                            meta["summary"], content, og_type="article", main_class="page",
                            og_image=og, head_extra=head, lastmod=modified,
                            social_title=meta.get("social_title", "%s — %s" % (meta["title"], name)),
                            social_description=meta.get("social_description"),
                            crumbs=([(projects["title"], projects["path"] + "/")] if projects else [])
                            + [(meta.get("short_title", meta["title"]), meta["slug"] + "/")])

    # -- projects index: brand.json "projects" {path, title, description, intro, items: [...]}

    def build_projects(self):
        cfg = self.cfg.get("projects")
        if not cfg:
            return
        for key in ("path", "title", "description", "items"):
            if not cfg.get(key):
                raise BuildError("projects.%s is required" % key)
        root = "../"
        cards = []
        for item in cfg["items"]:
            for key in ("title", "href", "summary", "image", "image_alt"):
                if not item.get(key):
                    raise BuildError("projects item %r missing %s" % (item.get("title", "?"), key))
            if not (self.dir / item["image"]).is_file():
                raise BuildError("projects image %s not found" % item["image"])
            w, h = image_size(self.dir / item["image"])
            cards.append(
                '        <li><a class="project-card" href="%s%s">\n'
                '          <span class="project-art"><img src="%s%s" alt="%s" width="%d" height="%d" decoding="async"></span>\n'
                '          <span class="project-copy"><span class="note-card-kicker">%s</span>'
                '<span class="project-title">%s</span><span class="note-card-summary">%s</span>'
                '<span class="cta-status" aria-hidden="true">%s &rarr;</span></span>\n'
                '        </a></li>' % (root, esc(item["href"]), root, esc(item["image"]), esc(item["image_alt"]), w, h,
                                    esc(item.get("kicker", "")), esc(item["title"]), esc(item["summary"]),
                                    esc(item.get("status", "Read more"))))
        content = render(self.t["projects"], {
            "name": esc(self.cfg["name"]),
            "projects_title": esc(cfg["title"]),
            "projects_intro": esc(cfg.get("intro", "")),
            "projects_html": "\n".join(cards),
        })
        self.write_page(cfg["path"] + "/", cfg.get("seo_title", "%s — %s" % (cfg["title"], self.cfg["name"])), cfg["description"],
                        content, main_class="page", crumbs=[(cfg["title"], cfg["path"] + "/")],
                        schema=[self.page_schema("CollectionPage", cfg["title"], cfg["description"], cfg["path"] + "/")])

    # -- 404 page (GitHub Pages serves /404.html for missing addresses at any depth)

    def build_404(self, notes_cfg, articles):
        root = (os.environ.get("ASSET_BASE_URL", "").strip() or self.base_url).rstrip("/") + "/"
        links = [("Home", "")]
        if self.cfg.get("projects"):
            links.append((self.cfg["projects"]["title"], self.cfg["projects"]["path"] + "/"))
        if notes_cfg:
            links.append((notes_cfg["title"], notes_cfg["path"] + "/"))
        lead = next((m for m, _ in articles if m["slug"] == self.cfg.get("featured_article")), None)
        if lead:
            links.append((lead.get("short_title", lead["title"]), lead["slug"] + "/"))
        content = render(self.t["404"], {"links_html": "\n".join(
            '        <li><a href="%s%s">%s <span aria-hidden="true">&rarr;</span></a></li>' % (esc(root), esc(h), esc(t))
            for t, h in links)})
        self.write_page("404.html", "Page not found — %s" % self.cfg["name"], "That page isn't here.", content,
                        main_class="page", error_page=True)

    # -- RSS feed of articles (/feed.xml). pubDate appears only when the real time is known.

    def build_feed(self, articles):
        if not articles:
            return
        items = []
        for meta, _ in sorted(articles, key=lambda a: a[0].get("published_at") or a[0]["date"], reverse=True):
            url = self.base_url + meta["slug"] + "/"
            extra = ""
            if meta.get("published_at"):
                extra += "\n      <pubDate>%s</pubDate>" % format_datetime(datetime.datetime.fromisoformat(meta["published_at"]))
            if meta.get("series"):
                extra += "\n      <category>%s</category>" % esc(meta["series"])
            items.append("    <item>\n      <title>%s</title>\n      <link>%s</link>\n      <guid isPermaLink=\"true\">%s</guid>\n"
                         "      <description>%s</description>%s\n    </item>" % (
                             esc(meta["title"]), esc(url), esc(url), esc(meta["summary"]), extra))
        (self.out / "feed.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n  <channel>\n'
            '    <title>%s</title>\n    <link>%s</link>\n    <description>%s</description>\n    <language>%s</language>\n'
            '    <atom:link href="%sfeed.xml" rel="self" type="application/rss+xml"/>\n%s\n  </channel>\n</rss>\n' % (
                esc(self.cfg["name"]), esc(self.base_url), esc(self.cfg["description"]), esc(self.cfg.get("lang", "en")),
                esc(self.base_url), "\n".join(items)), encoding="utf-8")

    # -- build checks: broken pages fail the build; long titles and descriptions only warn

    def check_site(self):
        pages = {p: p.read_text(encoding="utf-8") for p in sorted(self.out.rglob("*.html"))}
        ids = {p: set(re.findall(r'\bid="([^"]+)"', t)) for p, t in pages.items()}
        absolute = (os.environ.get("ASSET_BASE_URL", "").strip() or self.base_url).rstrip("/") + "/"
        problems, seen = [], {}
        for page, text in pages.items():
            rel = page.relative_to(self.out).as_posix()
            body = re.sub(r"<style>.*?</style>", "", text, flags=re.S)
            targets = re.findall(r'<(?:a|img|link)\b[^>]*?\b(?:href|src)="([^"]*)"', body)
            for group in re.findall(r'srcset="([^"]+)"', body):
                targets += [part.split()[0] for part in group.split(",")]
            for target in map(html.unescape, targets):
                if target.startswith(absolute) and rel == "404.html":
                    target, base = target[len(absolute):] or "./", self.out
                elif re.match(r"[a-z]+:", target):
                    continue
                else:
                    base = page.parent
                name, _, frag = target.partition("#")
                dest = Path(os.path.normpath(base / name)) if name else page
                if dest.is_dir():
                    dest = dest / "index.html"
                if not dest.is_file():
                    problems.append("%s: broken link %s" % (rel, target))
                elif frag and dest in ids and frag not in ids[dest]:
                    problems.append("%s: missing anchor %s" % (rel, target))
            for img in re.findall(r"<img\b[^>]*>", body):
                if not re.search(r'\balt="', img):
                    problems.append("%s: image without alt: %s" % (rel, img[:80]))
            for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', body, re.S):
                try:
                    json.loads(block)
                except ValueError as exc:
                    problems.append("%s: structured data is not valid JSON (%s)" % (rel, exc))
            title = re.search(r"<title>(.*?)</title>", body, re.S)
            desc = re.search(r'<meta name="description" content="(.*?)">', body, re.S)
            title, desc = (html.unescape(m.group(1)).strip() if m else "" for m in (title, desc))
            if not title or not desc:
                problems.append("%s: missing title or description" % rel)
            if len(re.findall(r"<h1\b", body)) != 1:
                problems.append("%s: needs exactly one h1" % rel)
            if rel == "404.html":
                continue
            if '<link rel="canonical"' not in body:
                problems.append("%s: missing canonical" % rel)
            for kind, value in (("title", title), ("description", desc)):
                if (kind, value) in seen:
                    problems.append("%s: same %s as %s" % (rel, kind, seen[kind, value]))
                seen[kind, value] = rel
            if len(title) > 65:
                self.warn("%s: search title is %d characters (aim for 65 or fewer)" % (rel, len(title)))
            if not 50 <= len(desc) <= 165:
                self.warn("%s: description is %d characters (aim for 50 to 165)" % (rel, len(desc)))
        if problems:
            raise BuildError("site check failed:\n    " + "\n    ".join(problems))

    # -- whole site

    def build(self):
        notes_cfg = self.cfg.get("notes")
        cats, notes = {}, []
        if notes_cfg:
            for key in ("path", "title", "description"):
                if not notes_cfg.get(key):
                    raise BuildError("notes.%s is required" % key)
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", notes_cfg["path"]):
                raise BuildError("notes.path must be a single lowercase-hyphenated segment")
            cats, notes = self.load_notes(notes_cfg)

        if self.out.exists():
            shutil.rmtree(self.out)
        self.out.mkdir(parents=True)
        if (self.dir / "assets").is_dir():
            shutil.copytree(self.dir / "assets", self.out / "assets")
            if (self.out / "assets" / "favicon.ico").is_file():
                shutil.copy2(self.out / "assets" / "favicon.ico", self.out / "favicon.ico")
        if not (self.dir / "assets" / "favicon.ico").is_file():
            self.warn("assets/favicon.ico missing (legacy browsers request /favicon.ico)")
        touch = self.cfg.get("apple_touch_icon")
        if not (touch and (self.dir / touch).is_file()):
            self.warn("apple_touch_icon missing (%s) — 180x180 PNG" % touch)

        articles = self.load_articles()
        self.build_home(notes_cfg, notes, articles)
        self.build_articles(articles)
        self.build_projects()
        if notes_cfg:
            self.build_notes(notes_cfg, cats, notes)
        self.build_404(notes_cfg, articles)
        self.build_feed(articles)

        if self.indexable:
            robots = "User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n" % self.base_url
            (self.out / "sitemap.xml").write_text(
                '<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % "\n".join(
                    "  <url><loc>%s</loc>%s</url>" % (esc(u), "<lastmod>%s</lastmod>" % esc(self.lastmod[u])
                                                      if self.lastmod.get(u) else "")
                    for u in self.urls), encoding="utf-8")
        else:
            robots = "User-agent: *\nDisallow: /\n"
        (self.out / "robots.txt").write_text(robots, encoding="utf-8")
        self.check_site()


def build_brand(brand_dir, templates, shared_css):
    warnings = []
    cfg = json.loads((brand_dir / "brand.json").read_text(encoding="utf-8"))
    missing = [k for k in REQUIRED if not cfg.get(k)]
    if missing:
        raise BuildError("missing required keys: %s" % ", ".join(missing))
    for path in find_todos(cfg):
        warnings.append("placeholder copy still marked TODO: %s" % path)
    site = Site(brand_dir, cfg, templates, shared_css, warnings.append)
    site.build()
    return site, warnings


def main(argv):
    templates = {name: (SHARED / ("%s.html" % name.replace("_", "-"))).read_text(encoding="utf-8")
                 for name in ("layout", "home", "note", "notes_index", "article", "404", "projects")}
    shared_css = (SHARED / "styles.css").read_text(encoding="utf-8")
    if argv:
        dirs = [BRANDS / name for name in argv]
    else:
        dirs = sorted(p for p in BRANDS.iterdir() if p.is_dir() and not p.name.startswith("_"))

    failed = False
    for brand_dir in dirs:
        try:
            if not (brand_dir / "brand.json").is_file():
                raise BuildError("no brand.json in %s" % brand_dir)
            site, warnings = build_brand(brand_dir, templates, shared_css)
        except (BuildError, json.JSONDecodeError, KeyError) as exc:
            print("✗ %s: %s" % (brand_dir.name, exc))
            failed = True
            continue
        print("✓ %s -> %s (%d pages)" % (brand_dir.name, site.out.relative_to(ROOT), len(site.urls)))
        for u in site.urls:
            print("    %s" % u)
        for w in warnings:
            print("    ! %s" % w)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
