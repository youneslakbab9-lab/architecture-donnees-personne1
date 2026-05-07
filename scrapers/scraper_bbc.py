"""
Scraper simple pour BBC News.
Exemple de source internationale pour la partie Personne 1.
"""

from __future__ import annotations

import re
import time

try:
    from .scraper_utils import (
        absolute_url,
        build_article,
        extract_content,
        extract_meta,
        first_text,
        get_soup,
        is_valid_article,
        save_jsonl,
    )
except ImportError:  # Permet aussi : python scrapers/scraper_bbc.py
    from scraper_utils import (  # type: ignore
        absolute_url,
        build_article,
        extract_content,
        extract_meta,
        first_text,
        get_soup,
        is_valid_article,
        save_jsonl,
    )

SOURCE = "BBC News"
HOME_URL = "https://www.bbc.com/news"


def get_article_links(limit: int = 10) -> list[str]:
    """Recupere des liens d'articles depuis la page BBC News."""
    soup = get_soup(HOME_URL)
    links: list[str] = []

    for tag in soup.find_all("a", href=True):
        url = absolute_url(HOME_URL, tag.get("href"))
        if not url:
            continue

        is_bbc_news = "bbc.com/news" in url
        looks_like_article = "/articles/" in url or re.search(r"/news/[a-zA-Z0-9-]+-\d+", url)
        is_not_live_page = "/live/" not in url

        if is_bbc_news and looks_like_article and is_not_live_page and url not in links:
            links.append(url)

        if len(links) >= limit:
            break

    return links


def scrape_article(url: str) -> dict:
    """Scrape une page article BBC News et retourne un dictionnaire JSON."""
    soup = get_soup(url)
    meta = extract_meta(soup)

    title = first_text(
        soup,
        [
            "h1",
            "[data-component='headline-block'] h1",
            "main h1",
        ],
    ) or meta.get("title")

    author = first_text(
        soup,
        [
            "[data-testid='byline-name']",
            ".byline__name",
            "span[class*='ContributorName']",
        ],
    ) or meta.get("author")

    published_at = meta.get("published_at")
    time_tag = soup.find("time")
    if time_tag and time_tag.get("datetime"):
        published_at = time_tag.get("datetime")

    category = meta.get("category") or "World News"

    content = extract_content(
        soup,
        [
            "[data-component='text-block'] p",
            "article p",
            "main p",
        ],
    )

    return build_article(
        source=SOURCE,
        url=url,
        title=title,
        author=author,
        published_at=published_at,
        category=category,
        content=content,
        image_url=meta.get("image_url"),
    )


def scrape_bbc(limit: int = 5, delay: float = 1.0) -> list[dict]:
    """Scrape plusieurs articles BBC News."""
    articles: list[dict] = []
    links = get_article_links(limit=limit)

    for url in links:
        try:
            article = scrape_article(url)
            if is_valid_article(article):
                articles.append(article)
            else:
                print(f"[BBC] Article ignore car incomplet : {url}")
        except Exception as error:
            print(f"[BBC] Erreur avec {url}: {error}")
        time.sleep(delay)

    return articles


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Scraper BBC News")
    parser.add_argument(
        "--limit",
        type=int,
        default=5,
        help="Nombre d'articles à scraper"
    )
    args = parser.parse_args()

    articles = scrape_bbc(limit=args.limit)

    output_file = "data_lake/bronze/bbc_articles.jsonl"
    save_jsonl(articles, output_file)

    print(f"{len(articles)} articles BBC sauvegardes dans {output_file}")