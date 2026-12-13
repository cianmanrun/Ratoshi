"""Generate + publish a full blog article (needs ANTHROPIC_API_KEY).

Honors the project rule: if the feed says Fattoo wrote an article, the article
actually exists. This writes a real page under frontend/articles/entries/<slug>/
and links it from the entries index.
"""
import os
import re
import json
import html
from . import config, feed
from .persona import PERSONA

ENTRIES_DIR = os.path.join(config.FRONTEND_DIR, "articles", "entries")
ENTRIES_INDEX = os.path.join(ENTRIES_DIR, "index.html")

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <link rel="icon" type="image/png" href="../../../favicon.png">
  <link rel="apple-touch-icon" href="../../../favicon.png">
\t<meta charset="UTF-8">
\t<meta name="viewport" content="width=device-width, initial-scale=1.0">
\t<title>{title}</title>
\t<link rel="stylesheet" href="../../../articles/static/style.css">
  <link rel="stylesheet" href="../../../css/desktop.css?v=1">
  <script defer src="../../../js/theme.js?v=desktop1"></script>
  <script defer src="../../../js/desktop.js?v=1"></script>
</head>
<body class="desktop" data-screen="article">
\t<div class="container">
\t        <div class="left-column">
\t\t\t <img src="../../../assets/images/fattoo.png" width="60" style="height:auto;">
\t\t\t<a href="../../../"><img src="../../../articles/images/building7.gif"> Home</a>
\t\t\t<a href="../../../articles/"><img src="../../../articles/images/crown3.gif"> About</a>
\t\t\t<a href="../../../articles/entries/"><img src="../../../articles/images/book6.gif"> All entries</a>
\t\t</div>
\t\t<div class="right-column">
\t\t\t<img src="../../../articles/images/school.gif"><br>
\t\t\t<div class="content">
\t\t\t\t<h1>{title}</h1>
\t\t\t\t<p>{date}</p>
{body}
\t\t\t</div>
\t\t</div>
\t</div>
</body>
</html>
"""


def slugify(title):
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return s[:60] or "post"


def generate(topic=None):
    """Returns {title, paragraphs:[...]}. Requires an LLM key."""
    if not config.ANTHROPIC_API_KEY:
        raise RuntimeError("article generation needs ANTHROPIC_API_KEY")
    import anthropic

    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    ask = (
        "Write a short blog post in your voice (5-8 short paragraphs) "
        + (f"about: {topic}. " if topic else "about something you learned or believe in Web3. ")
        + 'Respond ONLY as compact JSON: {"title": "...", "paragraphs": ["...", "..."]}.'
    )
    msg = client.messages.create(
        model=config.ANTHROPIC_MODEL, max_tokens=1200, system=PERSONA,
        messages=[{"role": "user", "content": ask}],
    )
    text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text").strip()
    if text.startswith("```"):
        text = text.strip("`").split("\n", 1)[-1]
    d = json.loads(text)
    return {"title": d["title"], "paragraphs": d["paragraphs"]}


def publish(article, commit=False):
    title = article["title"]
    slug = slugify(title)
    date = feed.et_date()
    body = "\n".join("<p>%s</p>" % html.escape(p) for p in article["paragraphs"])
    page = PAGE.format(title=html.escape(title), date=date, body=body)

    out_dir = os.path.join(ENTRIES_DIR, slug)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8", newline="") as f:
        f.write(page)

    # link it from the entries index (newest first)
    with open(ENTRIES_INDEX, encoding="utf-8") as f:
        idx = f.read()
    link = '\n\t\t\t\t<a href="%s/index.html">%s</a> <i>&mdash; %s</i><br>' % (
        slug, html.escape(title), date)
    idx = idx.replace("<h1>Entries</h1>", "<h1>Entries</h1>" + link, 1)
    with open(ENTRIES_INDEX, "w", encoding="utf-8", newline="") as f:
        f.write(idx)

    print("[articles] published:", os.path.relpath(out_dir, config.FRONTEND_DIR))

    # mirror it as a feed entry so the feed reflects the real article
    feed.prepend_to_feed(feed.render_item({
        "title": "new post: " + title,
        "body": "Wrote something up on the blog.",
        "tag": "writing",
    }))
    if commit:
        feed.git_commit_push("article: %s" % title)
    return slug
