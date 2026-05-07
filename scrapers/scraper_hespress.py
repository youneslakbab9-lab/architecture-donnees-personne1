"""
Scraper simple pour Hespress.
Exemple de source marocaine pour la partie Personne 1.
"""

from __future__ import annotations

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
except ImportError:  # Permet aussi : python scrapers/scraper_hespress.py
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

SOURCE = "Hespress"
HOME_URL = "https://www.hespress.com/"


def get_article_links(limit: int = 10) -> list[str]:
    """Recupere des liens d'articles depuis la page d'accueil Hespress."""
    soup = get_soup(HOME_URL)
    links: list[str] = []

    for tag in soup.find_all("a", href=True):
        url = absolute_url(HOME_URL, tag.get("href"))
        if not url:
            continue

        # La plupart des pages article Hespress finissent par .html.
        if "hespress.com" in url and url.endswith(".html") and url not in links:
            links.append(url)

        if len(links) >= limit:
            break

    return links


def scrape_article(url: str) -> dict:
    """Scrape une page article Hespress et retourne un dictionnaire JSON."""
    soup = get_soup(url)
    meta = extract_meta(soup)

    title = first_text(
        soup,
        [
            "h1",
            "h1.article-title",
            ".article-title",
            ".post-title",
        ],
    ) or meta.get("title")

    author = first_text(
        soup,
        [
            "a[rel='author']",
            ".author",
            ".article-author",
            ".post-author",
        ],
    ) or meta.get("author")

    published_at = meta.get("published_at")
    time_tag = soup.find("time")
    if time_tag and time_tag.get("datetime"):
        published_at = time_tag.get("datetime")

    category = first_text(
        soup,
        [
            "a[rel='category tag']",
            ".breadcrumb a:last-child",
            ".category",
            ".article-category",
        ],
    ) or meta.get("category")

    content = extract_content(
        soup,
        [
            "div.article-content p",
            "div.entry-content p",
            "article p",
            ".post-content p",
            ".content p",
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


def scrape_hespress(limit: int = 5, delay: float = 1.0) -> list[dict]:
    """Scrape plusieurs articles Hespress."""
    articles: list[dict] = []
    links = get_article_links(limit=limit)

    for url in links:
        try:
            article = scrape_article(url)
            if is_valid_article(article):
                articles.append(article)
            else:
                print(f"[Hespress] Article ignore car incomplet : {url}")
        except Exception as error:
            print(f"[Hespress] Erreur avec {url}: {error}")
        time.sleep(delay)

    return articles


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Scraper Hespress")
    parser.add_argument(
        "--limit",
        type=int,
        default=5,
        help="Nombre d'articles à scraper"
    )
    args = parser.parse_args()

    articles = scrape_hespress(limit=args.limit)

    output_file = "data_lake/bronze/hespress_articles.jsonl"
    save_jsonl(articles, output_file)

    print(f"{len(articles)} articles Hespress sauvegardes dans {output_file}")