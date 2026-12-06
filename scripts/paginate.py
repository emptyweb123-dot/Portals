#!/usr/bin/env python3
"""Build static 20-article pages for publication categories and tags.

Run from anywhere with: python3 scripts/paginate.py
Article HTML files are the source of truth; no external packages are required.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SITE = "https://murcho.com.ua"
PAGE_SIZE = 20
STYLE_VERSION = 12
CARD_RE = re.compile(r'<article class="article-card">.*?</article>', re.S)
LIST_RE = re.compile(r'(<section class="article-list"[^>]*>)(.*?)(</section>)', re.S)
PAGINATION_RE = re.compile(r'<nav class="listing-pagination".*?</nav>', re.S)
META_RE = re.compile(r'<meta\s+([^>]+)>')
ATTR_RE = re.compile(r'([\w:-]+)="([^"]*)"')


def attrs(tag: str) -> dict[str, str]:
    return {key: html.unescape(value) for key, value in ATTR_RE.findall(tag)}


def meta(source: str, key: str, value: str) -> str:
    for match in META_RE.finditer(source):
        fields = attrs(match.group())
        if fields.get(key) == value:
            return fields.get("content", "")
    return ""


def article_url(source: str) -> str:
    match = re.search(r'<link rel="canonical" href="([^"]+)"', source)
    if not match:
        raise ValueError("Article has no canonical URL")
    return match.group(1).replace(SITE, "")


@dataclass
class Article:
    url: str
    category: str
    tags: set[str]
    published: str
    title: str
    description: str
    image: str
    image_width: str
    image_height: str

    @classmethod
    def from_file(cls, path: Path) -> "Article":
        source = path.read_text(encoding="utf-8")
        title = re.search(r'<h1>(.*?)</h1>', source, re.S)
        tag_nav = re.search(r'<nav class="tags"[^>]*>(.*?)</nav>', source, re.S)
        if not title or not tag_nav:
            raise ValueError(f"Missing title or tags in {path}")
        image = meta(source, "property", "og:image")
        if not image:
            raise ValueError(f"Missing article image in {path}")
        return cls(
            url=article_url(source),
            category=path.parent.parent.name,
            tags=set(re.findall(r'href="/tags/([^/]+)/"', tag_nav.group(1))),
            published=meta(source, "property", "article:published_time"),
            title=html.unescape(re.sub(r"<[^>]+>", "", title.group(1))),
            description=meta(source, "name", "description"),
            image=image.replace(SITE, ""),
            image_width=meta(source, "property", "og:image:width") or "1200",
            image_height=meta(source, "property", "og:image:height") or "675",
        )


def card_url(card: str) -> str:
    match = re.search(r'href="(/publications/[^\"]+/)"', card)
    if not match:
        raise ValueError("Listing card has no article URL")
    return match.group(1)


def new_card(article: Article) -> str:
    title = html.escape(article.title, quote=True)
    description = html.escape(article.description, quote=True)
    return (
        f'<article class="article-card"><a class="card-image" href="{article.url}" '
        f'aria-label="Відкрити публікацію: {title}"><img src="{article.image}" '
        f'alt="" loading="lazy" width="{article.image_width}" height="{article.image_height}"></a>'
        f'<div class="card-copy"><h2><a href="{article.url}">{title}</a></h2>'
        f'<p>{description}</p></div></article>'
    )


def page_url(base: str, number: int) -> str:
    return base if number == 1 else f"{base}page/{number}/"


def pagination(base: str, current: int, total: int) -> str:
    if total == 1:
        return ""
    links = []
    if current > 1:
        links.append(f'<a href="{page_url(base, current - 1)}" rel="prev">← Назад</a>')
    for number in range(1, total + 1):
        url = page_url(base, number)
        if number == current:
            links.append(f'<span aria-current="page">{number}</span>')
        else:
            links.append(f'<a href="{url}" aria-label="Сторінка {number}">{number}</a>')
    if current < total:
        links.append(f'<a href="{page_url(base, current + 1)}" rel="next">Далі →</a>')
    return '<nav class="listing-pagination" aria-label="Сторінки публікацій">' + "".join(links) + "</nav>"


def list_cards(source: str) -> list[str]:
    match = LIST_RE.search(source)
    if not match:
        raise ValueError("Listing page has no article-list section")
    return CARD_RE.findall(match.group(2))


def existing_cards(root_file: Path) -> tuple[dict[str, str], dict[str, int]]:
    card_by_url: dict[str, str] = {}
    order: dict[str, int] = {}
    files = [root_file] + sorted(root_file.parent.glob("page/*/index.html"))
    for path in files:
        for card in list_cards(path.read_text(encoding="utf-8")):
            url = card_url(card)
            if url not in card_by_url:
                order[url] = len(order)
                card_by_url[url] = card
    return card_by_url, order


def render(source: str, cards: list[str], base: str, current: int, total: int) -> str:
    source = PAGINATION_RE.sub("", source)
    source = re.sub(r'/style\.css\?v=\d+', f'/style.css?v={STYLE_VERSION}', source)
    nav = pagination(base, current, total)
    match = LIST_RE.search(source)
    assert match
    section = match.group(1) + "".join(cards) + match.group(3)
    source = source[:match.start()] + section + nav + source[match.end():]
    if current == 1:
        return source

    url = SITE + page_url(base, current)
    source = source.replace(f'"{SITE}{base}"', f'"{url}"')
    source = re.sub(
        r"(<title>)(.*?)(</title>)",
        lambda match: f"{match.group(1)}{match.group(2)} — сторінка {current}{match.group(3)}",
        source,
        count=1,
    )
    source = re.sub(
        r'(<h1 class="category-title">)(.*?)(</h1>)',
        lambda match: f'{match.group(1)}{match.group(2)} — сторінка {current}{match.group(3)}',
        source,
        count=1,
    )
    return "<!-- Generated by scripts/paginate.py -->\n" + source


def write_if_changed(path: Path, source: str) -> bool:
    if path.exists() and path.read_text(encoding="utf-8") == source:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source, encoding="utf-8")
    return True


def build_listing(root_file: Path, articles: list[Article]) -> int:
    source = root_file.read_text(encoding="utf-8")
    base = "/" + str(root_file.parent.relative_to(ROOT)) + "/"
    old_cards, order = existing_cards(root_file)
    articles.sort(key=lambda item: (item.published, -order.get(item.url, -1), item.url), reverse=True)
    cards = [old_cards.get(item.url) or new_card(item) for item in articles]
    total = max(1, (len(cards) + PAGE_SIZE - 1) // PAGE_SIZE)
    changed = 0
    for number in range(1, total + 1):
        path = root_file if number == 1 else root_file.parent / "page" / str(number) / "index.html"
        page = render(source, cards[(number - 1) * PAGE_SIZE:number * PAGE_SIZE], base, number, total)
        changed += write_if_changed(path, page)
    for old_page in root_file.parent.glob("page/*/index.html"):
        if int(old_page.parent.name) > total:
            old_source = old_page.read_text(encoding="utf-8")
            if not old_source.startswith("<!-- Generated by scripts/paginate.py -->"):
                raise ValueError(f"Refusing to remove unknown page {old_page}")
            old_page.unlink()
            old_page.parent.rmdir()
            changed += 1
    return changed


def main() -> None:
    articles = [Article.from_file(path) for path in ROOT.glob("publications/*/*/index.html")]
    categories = {path.parent.name: path for path in ROOT.glob("publications/*/index.html")}
    tags = {path.parent.name: path for path in ROOT.glob("tags/*/index.html")}
    changed = 0
    for slug, path in categories.items():
        changed += build_listing(path, [article for article in articles if article.category == slug])
    for slug, path in tags.items():
        changed += build_listing(path, [article for article in articles if slug in article.tags])
    print(f"Updated {changed} listing pages; {len(articles)} articles, {PAGE_SIZE} per page.")


if __name__ == "__main__":
    main()
