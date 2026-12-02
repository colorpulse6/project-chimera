"""Check discovery files against the pages Astro actually emitted in dist/."""
import os
import re
import sys
from pathlib import Path
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree

dist = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
prefix = os.environ.get("SITE_BASE", "").strip("/")
home = urljoin(os.environ.get("SITE_URL", "https://projectchimera.dev"), f"/{prefix}/" if prefix else "/")
xml_ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
image_ns = "{http://www.google.com/schemas/sitemap-image/1.1}"
atom_ns = "{http://www.w3.org/2005/Atom}"

# The custom 404 and Echo are intentionally not indexable. Every other rendered
# HTML page, including standalone files such as the rights notice, belongs here.
def route_for(page):
    path = page.relative_to(dist).as_posix()
    return path.removesuffix("index.html") if page.name == "index.html" else path

routes = {route_for(page) for page in dist.rglob("*.html")}
routes -= {"404.html", "echo/"}
core = {"", "download/", "subscribe/", "updates/", "characters/"}
assert core <= routes, f"Missing core pages: {core - routes}"
assert any(p.startswith("updates/") and p != "updates/" for p in routes), "The dated update archive is empty"

root = ElementTree.parse(dist / "sitemap.xml").getroot()
assert root.tag == xml_ns + "urlset", "Invalid sitemap namespace or root element"
locations = []
for entry in root:
    locs = entry.findall(xml_ns + "loc")
    assert entry.tag == xml_ns + "url" and len(locs) == 1 and locs[0].text, "Each sitemap URL needs one location"
    locations.append(locs[0].text)

expected = {urljoin(home, path) for path in routes}
assert len(set(locations)) == len(locations), "Duplicate locations in sitemap.xml"
assert set(locations) == expected, f"Sitemap differences: {sorted(set(locations) ^ expected)}"


class PrimaryImage(HTMLParser):
    """Read the first image in a record's lead figure, including its responsive alternatives."""

    def __init__(self, required_class):
        super().__init__()
        self.required_class = required_class
        self.in_main = False
        self.in_figure = False
        self.urls = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "main":
            self.in_main = True
        elif tag == "figure" and self.in_main:
            self.in_figure = self.required_class is None or self.required_class in values.get("class", "").split()
        elif tag == "img" and self.in_figure and not self.urls:
            self.urls = [values["src"]]
            self.urls.extend(candidate.split()[0] for candidate in values.get("srcset", "").split(",") if candidate.strip())

    def handle_endtag(self, tag):
        if tag == "figure":
            self.in_figure = False
        elif tag == "main":
            self.in_main = False


figure_classes = {"characters": "portrait", "world": None, "updates": "cover"}
image_locations = []
for entry, location in zip(root, locations):
    route = location.removeprefix(home)
    section, _, slug = route.rstrip("/").partition("/")
    candidates = set()
    if slug and section in figure_classes:
        primary = PrimaryImage(figure_classes[section])
        primary.feed((dist / route / "index.html").read_text(encoding="utf-8"))
        candidates = {urljoin(location, image) for image in primary.urls}
        if section != "updates":
            assert candidates, f"Missing primary record image: {route}"

    images = entry.findall("{*}image")
    assert all(node.tag == image_ns + "image" for node in images), f"Incorrect image namespace: {route}"
    assert len(images) == int(bool(candidates)), f"Wrong number of image entries: {route}"
    if not images:
        continue
    children = list(images[0])
    assert len(children) == 1 and children[0].tag == image_ns + "loc", f"Expected one image:loc: {route}"
    url = children[0].text
    assert url and url.startswith(home), f"Image outside site origin/base: {url}"
    assert url in candidates, f"Sitemap image is not the visible primary image for {route}: {url}"
    image_locations.append(url)

robots_text = (dist / "robots.txt").read_text(encoding="utf-8")
assert re.search(r"^User-agent:\s*\*\s*$", robots_text, re.I | re.M), "Missing wildcard robots group"
robots = RobotFileParser()
robots.parse(robots_text.splitlines())
sitemap_url = urljoin(home, "sitemap.xml")
assert robots.site_maps() == [sitemap_url], f"Unexpected Sitemap directives: {robots.site_maps()}"
for url in [sitemap_url, *locations, *image_locations]:
    assert robots.can_fetch("*", url), f"robots.txt blocks {url}"

guide = (dist / "llms.txt").read_text(encoding="utf-8")
assert guide.startswith("# Chimera\n"), "Missing llms.txt title"
assert re.search(r"^> .+public.+record", guide, re.I | re.M), "Missing llms.txt summary"
links = set(re.findall(r"\[[^\]]+\]\(([^)]+)\)", guide))
rights = urljoin(home, "copyright.html")
feed_url = urljoin(home, "updates/feed.xml")
required = {urljoin(home, path) for path in core} | {sitemap_url, rights, feed_url}
assert required <= links, f"Missing llms.txt links: {sorted(required - links)}"
assert (dist / "copyright.html").is_file(), "Missing linked rights notice"
assert rights in locations, "Sitemap must include the public rights notice"
allowed = expected | {sitemap_url, rights, feed_url}
assert links <= allowed, f"Unexpected llms.txt links: {sorted(links - allowed)}"

rss = ElementTree.parse(dist / "updates/feed.xml").getroot()
assert rss.tag == "rss" and rss.get("version") == "2.0", "Expected RSS 2.0"
channel = rss.find("channel")
assert channel is not None, "Missing RSS channel"
archive_url = urljoin(home, "updates/")
assert channel.findtext("title") and channel.findtext("language"), "Missing RSS channel title or language"
assert channel.findtext("link") == archive_url and archive_url != feed_url, "Wrong RSS archive URL"
self_links = [link for link in channel.findall(atom_ns + "link") if link.get("rel") == "self"]
assert len(self_links) == 1, "Expected exactly one Atom self link"
self_link = self_links[0]
assert self_link.get("href") == feed_url and self_link.get("type") == "application/rss+xml", "Wrong Atom self link"
items = channel.findall("item")
item_urls = [entry.findtext("link") for entry in items]
updates = {urljoin(home, p) for p in routes if p.startswith("updates/") and p != "updates/"}
assert len(items) == len(updates) and set(item_urls) == updates, "RSS items must match all dated updates"
dates = []
for item, url in zip(items, item_urls):
    assert item.findtext("title") and item.findtext("description"), f"Missing RSS text for {url}"
    assert item.findtext("guid") == url, f"Wrong RSS identifier for {url}"
    dates.append(parsedate_to_datetime(item.findtext("pubDate")))
assert dates == sorted(dates, reverse=True), "RSS items are out of date order"
print(f"Discovery checks passed for {len(routes)} public routes, {len(image_locations)} lead images, and {len(items)} feed entries.")
