# Landing pages

One shared template, many domains. Each brand is a folder with a `brand.json` and an
`assets/` folder; `build.py` renders a self-contained static site per domain into `dist/<domain>/`.

No dependencies: Python 3 standard library only. The output is plain HTML with all CSS inlined
(one request per page plus favicon), and loads no JavaScript or third-party resources, with one
exception:

> **Analytics exception.** A brand whose `brand.json` sets `cloudflare_analytics_token` gets the
> Cloudflare Web Analytics beacon in every page's `<head>`: one deferred script from
> `static.cloudflareinsights.com` that reports cookie-free page-view counts to Cloudflare. It is
> the only script and the only third-party request allowed; it is added in one place
> (`Site.analytics_html()` in `build.py`, via `{{analytics_html}}` in `shared/layout.html`), and
> the pages work the same if it is blocked. Currently enabled for **badaudioguy.com** only.
> Dashboard: dash.cloudflare.com → Analytics & Logs → Web Analytics → badaudioguy.com.
> Don't add other trackers, embeds, web fonts, or widgets without revisiting this rule.

```
shared/layout.html            page shell (head, SEO tags, header, footer) with {{placeholders}}
shared/home.html              home page body
shared/notes-index.html       Field Notes index body
shared/note.html              single note body
shared/styles.css             shared styles; brand colors come in as CSS custom properties
brands/<slug>/                brand.json + assets/ + optional notes/*.md ("_" folders are skipped)
dist/<domain>/                generated, deployable output (git-ignored; don't edit by hand)
.github/workflows/pages.yml   builds one brand and publishes it to GitHub Pages
```

> **DNS and email stay untouched.** Do not change DNS, registrar, MX/SPF/DKIM/DMARC, Mailgun,
> forwarding, or Squarespace settings without explicit approval. The live site is
> https://badaudioguy.com, served by GitHub Pages (see "GitHub Pages deployment" below).

## Build Bad Audio Guy

```
python3 build.py badaudioguy       # one brand
python3 build.py                   # every brand
```

Output goes to `dist/badaudioguy.com/`:

```
dist/badaudioguy.com/
├── index.html                          home page (CSS and hero SVG inlined)
├── field-notes/index.html              Field Notes index, grouped by category
├── field-notes/<note-slug>/index.html  one page per note
├── robots.txt
├── sitemap.xml                         every page above
└── assets/                             favicon and other brand assets, copied as-is
```

The build lists missing assets and any copy still marked `TODO`.

## Preview locally

```
python3 -m http.server 8080 -d dist/badaudioguy.com
```

For previews, build with `NO_ANALYTICS=1 python3 build.py` so local visits don't reach Cloudflare Web Analytics.

Open http://127.0.0.1:8080. To check from a phone on the same Wi-Fi, add `--bind 0.0.0.0` and
open `http://<this-mac's-LAN-IP>:8080` (`ipconfig getifaddr en1` on this iMac; `en0` on most laptops).

## Add a brand

1. `cp -R brands/_example brands/<slug>`
2. Edit `brands/<slug>/brand.json`: domain, name, copy, CTAs, and theme colors.
3. Replace `assets/hero.svg` and `assets/favicon.svg`. Add `og-image.png` (1200×630),
   `apple-touch-icon.png` (180×180), and `favicon.ico` if you want them.
4. `python3 build.py <slug>` and preview `dist/<domain>/`.

## Field Notes

A brand gets a Field Notes section when its `brand.json` has a `notes` block (see
`brands/badaudioguy/brand.json`): URL path, title, description, intro, home-page link text,
and the list of categories. Each Markdown file in `brands/<slug>/notes/` becomes
`/<path>/<file-name>/`. The index lists notes by category, and empty categories show
"Nothing filed here yet."

A note starts with front matter:

```
---
title: Triax Connectors
category: cables-connectors
summary: One or two sentences; used on the index and as the meta description.
video_title: Triax Connectors
video_url: https://www.youtube.com/watch?v=...
creator: n392ep
series: Truck Guy Training with Sunny D
published: May 15, 2022
covers:
  - Replacing triax connectors
---
```

`title`, `category` (a category slug from brand.json), and `summary` are required. The rest are
optional and fill the "Source" box. The file name becomes the URL slug unless `slug:` is set.

The body supports `## headings`, paragraphs, `- lists`, `**bold**`, `*italic*`, `` `code` ``,
and `[links](url)`. A paragraph or list item starting with `TODO:` shows on the page as a
"Pending" placeholder, and the build lists every one, so unfinished notes stay useful and
easy to track. Videos are linked, never embedded (no third-party requests beyond the analytics
exception above).

### Build-log galleries

A note can include a chronological gallery. Put images in `brands/<slug>/assets/...` and add:

```
::: gallery
image: projects/headset-tester/01-rev-a3-pcb-render.png
kind: render
title: PCB design
caption: Rev A3 board design, prepared for fabrication.
alt: Describe what the image shows for screen readers and search.

image: projects/headset-tester/03-xlr-fit-test-plate.jpg
kind: photo
title: Connector fit test
caption: ...
alt: ...
:::
```

`image` (relative to the brand's `assets/`), `alt`, and `title` are required; `caption` and `kind`
(`render` or `photo`) are optional. Items render as a numbered list, with each image lazy-loaded,
sized with width/height, and linked to the full-size file. On phones each step is a thumbnail
beside its caption; wider screens use a 3-up grid.

### "What's next" callouts

For multi-part project pages, a `roadmap` block renders a highlighted callout with a status
label; its content is normal Markdown, and a `- ` list inside it becomes numbered milestones:

```
::: roadmap Part 2 coming soon
## Part 2: From Prototype to Field Tool

Short status paragraph.

- **Milestone:** what happens in this step.
- **Next milestone:** ...
:::
```

**Prepare every image with `tools/export_web_image.py` before publishing.** It writes a new file
with no EXIF/GPS metadata, applies rotation, converts to sRGB, and crops and resizes it:

```
python3 tools/export_web_image.py ~/Downloads/IMG_1234.jpg \
  brands/badaudioguy/assets/projects/<project>/04-descriptive-name.jpg \
  --crop LEFT,TOP,RIGHT,BOTTOM --max 1300 --quality 72
```

It needs Pillow (local only; the site build itself stays standard-library). Check each photo for
reflections, screens, labels, and addresses first, and crop them out.

## GitHub Pages deployment

`dist/` is not committed. On every push to `main` (or a manual run from the Actions tab),
`.github/workflows/pages.yml`:

1. runs `python3 build.py $PAGES_BRAND` (currently `badaudioguy`),
2. uploads `dist/<that brand's domain>/` as the Pages artifact,
3. deploys it to GitHub Pages, served at **https://badaudioguy.com**.

Current Pages settings (**Settings → Pages**):
- **Source:** GitHub Actions.
- **Custom domain:** `badaudioguy.com`. It is set in Settings, not with a `CNAME` file (Actions
  deployments ignore `CNAME` files). `www.badaudioguy.com` redirects to the apex.
- **Enforce HTTPS:** on. GitHub's certificate covers `badaudioguy.com` and `www.badaudioguy.com`
  and renews automatically.

DNS (managed at Squarespace Domains, the registrar; leave as is):
- `badaudioguy.com` A records → GitHub Pages IPs `185.199.108.153`, `.109.153`, `.110.153`, `.111.153`.
- `www.badaudioguy.com` CNAME → `tonytheguitargeek-lab.github.io`.
- MX/SPF for Mailgun are unrelated to the site and must not be touched.
- TXT `_github-pages-challenge-tonytheguitargeek-lab` → GitHub's domain-verification code.
  `badaudioguy.com` is a **verified domain** on the `tonytheguitargeek-lab` account (github.com →
  Settings → Pages), so no other GitHub account can publish a Pages site on it. Leave this record
  in place; GitHub re-checks it periodically.

If HTTPS breaks (browser certificate warning, or "Enforce HTTPS" greyed out with "certificate
does not exist yet"), remove the custom domain in Settings → Pages, save, re-add
`badaudioguy.com`, wait for the certificate, then tick **Enforce HTTPS** again. DNS needs no change.

A repository has exactly one Pages site, so this repo publishes one brand. When a second brand
needs hosting, either give it its own repo (copy this one and change `PAGES_BRAND`) or move to a
host that serves several sites from one repo. That choice can wait until it's needed.

Notes:
- The link-preview image (`og:image`) must be an absolute URL. The workflow passes Pages' own
  base URL as `ASSET_BASE_URL`, which is the custom domain now that one is connected. Local
  builds fall back to the canonical host.
- Asset paths are relative, so the page also works under a `/<repo>/` subpath if the custom
  domain is ever removed.
- Canonical, Open Graph, and sitemap URLs come from `brand.json` (`canonical_host`).
- Pages from a **private** repo require a paid GitHub plan, and the published site is still
  publicly reachable.

## Brand images

`brands/badaudioguy/branding/make_assets.py` regenerates `og-image.png` (1200×630),
`apple-touch-icon.png` (180×180), and a 16/32/48 px `favicon.ico` from the brand colors and
copy in `brand.json`. It needs Pillow and the macOS system fonts; it's a local tool, not part of
the build. `favicon.ico` in `assets/` is also copied to the site root.

## brand.json notes

- `canonical_host`: `example.com` or `www.example.com`. Canonical, OG, and sitemap URLs use it.
  Redirect the other host to it at the host or CDN.
- `cloudflare_analytics_token`: optional; the 32-hex-character token from the Cloudflare Web
  Analytics snippet. Omit it to build the brand with no script at all (see the analytics exception).
- `indexable: false` adds `noindex` and a disallow-all `robots.txt` (useful for staging).
- CTA with an empty `href`: renders as a non-clickable "pending" card that shows `status`.
- An SVG `hero_art` is inlined so theme colors can style it (`.scope-*` classes in styles.css).

## Search and image options

- Article front matter (all optional): `seo_title` (search title), `social_title` (link-preview title), `updated` (YYYY-MM-DD, sitemap and structured data), `hero_small` (smaller hero for phones), `feature_image` (home-page thumbnail).
- Field note front matter: `updated` (YYYY-MM-DD, sitemap). Change it only for substantive updates.
- brand.json `structured_data`: true adds Article JSON-LD to article pages. Off by default.
- Article front matter `published_at` / `updated_at`: real timestamps with a UTC offset, on the `date` / `updated` day. Leave them out when the time isn't known; the plain date is used.
- Field note front matter: `short_title` (breadcrumb), `seo_title` (search title).
- brand.json `more_features`: article slugs shown as smaller cards under `featured_article` on the home page.
- Field Notes categories with no notes stay hidden. `404.html` is built from `shared/404.html` (noindex, not in the sitemap).
- Series: brand.json `series` lists the allowed names; an article's `series` must be one of them. It sets the label above the title, the structured-data section and the feed category, and links articles in the same series. No series pages are built.
- brand.json `more_features` can also be a number: the newest other articles.
- Small images: `<name>-small.webp` beside a gallery or figure image is served to small screens. Make one with `python3 tools/export_web_image.py SRC NAME-small.webp --max 800`.
- Field notes accept `related` lines, like articles. `notes` and `projects` in brand.json accept `seo_title`.
- `/feed.xml` (RSS) lists the articles; `pubDate` appears only when `published_at` is set.
- Every build checks links, anchors, image alt text, titles, descriptions, canonicals, headings and structured data. Broken pages fail the build; long titles or descriptions only warn.
- Article front matter `social_description`: link-preview description, when it should differ from `summary`.
