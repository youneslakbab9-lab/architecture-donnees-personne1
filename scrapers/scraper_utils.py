"""
Fonctions communes pour les scrapers.
Objectif : garder les scripts simples et faciles a comprendre.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36"
    ),
    "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8,ar;q=0.7",
}


def now_utc_iso() -> str:
    """Retourne la date/heure actuelle au format ISO UTC."""
    return datetime.now(timezone.utc).isoformat()


def get_soup(url: str, timeout: int = 15) -> BeautifulSoup:
    """Telecharge une page HTML et retourne un objet BeautifulSoup."""
    response = requests.get(url, headers=HEADERS, timeout=timeout)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")


def clean_text(text: str | None) -> str | None:
    """Nettoie un texte : espaces multiples, retours lignes, tabs."""
    if not text:
        return None
    text = re.sub(r"\s+", " ", text).strip()
    return text or None


def absolute_url(base_url: str, href: str | None) -> str | None:
    """Transforme un lien relatif en lien absolu."""
    if not href:
        return None
    return urljoin(base_url, href)


def make_article_id(source: str, url: str) -> str:
    """Cree un identifiant stable a partir de la source et de l'URL."""
    raw = f"{source.lower()}|{url}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def first_text(soup: BeautifulSoup, selectors: list[str]) -> str | None:
    """Retourne le premier texte trouve pour une liste de selecteurs CSS."""
    for selector in selectors:
        element = soup.select_one(selector)
        if element:
            value = clean_text(element.get_text(" ", strip=True))
            if value:
                return value
    return None


def extract_meta(soup: BeautifulSoup) -> dict:
    """Extrait quelques metadonnees standard presentes dans beaucoup de sites."""

    def meta_value(*names: str) -> str | None:
        for name in names:
            tag = soup.find("meta", attrs={"property": name}) or soup.find(
                "meta", attrs={"name": name}
            )
            if tag and tag.get("content"):
                return clean_text(tag.get("content"))
        return None

    return {
        "title": meta_value("og:title", "twitter:title"),
        "description": meta_value("og:description", "description"),
        "author": meta_value("author", "article:author"),
        "published_at": meta_value(
            "article:published_time", "pubdate", "date", "datePublished"
        ),
        "category": meta_value("article:section", "section"),
        "image_url": meta_value("og:image", "twitter:image"),
    }


def extract_content(soup: BeautifulSoup, selectors: list[str]) -> str | None:
    """Concatene les paragraphes d'un article a partir de selecteurs CSS."""
    paragraphs: list[str] = []

    for selector in selectors:
        for element in soup.select(selector):
            value = clean_text(element.get_text(" ", strip=True))
            if value and len(value) > 20 and value not in paragraphs:
                paragraphs.append(value)

        if len(paragraphs) >= 2:
            break

    if not paragraphs:
        # Fallback simple : tous les paragraphes de la page.
        for element in soup.find_all("p"):
            value = clean_text(element.get_text(" ", strip=True))
            if value and len(value) > 20 and value not in paragraphs:
                paragraphs.append(value)

    content = "\n".join(paragraphs)
    return clean_text(content)


def simple_language_guess(text: str | None) -> str:
    """
    Detection tres simple de la langue.
    Ce n'est pas une vraie detection NLP, mais c'est suffisant pour un projet debutant.
    """
    if not text:
        return "unknown"

    arabic_chars = len(re.findall(r"[\u0600-\u06FF]", text))
    latin_chars = len(re.findall(r"[A-Za-z]", text))

    if arabic_chars > latin_chars:
        return "ar"

    lower = text.lower()
    english_words = ["the", "and", "said", "news", "world"]
    french_words = ["le", "la", "les", "des", "actualité"]

    if sum(word in lower for word in english_words) >= 2:
        return "en"
    if sum(word in lower for word in french_words) >= 2:
        return "fr"
    return "unknown"


def build_article(
    source: str,
    url: str,
    title: str | None,
    author: str | None,
    published_at: str | None,
    category: str | None,
    content: str | None,
    image_url: str | None = None,
) -> dict:
    """Construit le dictionnaire JSON final d'un article."""
    title = clean_text(title)
    content = clean_text(content)

    return {
        "id": make_article_id(source, url),
        "title": title,
        "author": clean_text(author) or "unknown",
        "published_at": clean_text(published_at),
        "category": clean_text(category) or "unknown",
        "content": content,
        "source": source,
        "url": url,
        "image_url": image_url,
        "language": simple_language_guess(f"{title or ''} {content or ''}"),
        "scraped_at": now_utc_iso(),
    }


def is_valid_article(article: dict, min_content_length: int = 80) -> bool:
    """Verifie rapidement que l'article est exploitable par la personne 2."""
    if not article.get("title"):
        return False
    if not article.get("url"):
        return False
    if not article.get("content") or len(article["content"]) < min_content_length:
        return False
    return True


def save_jsonl(articles: Iterable[dict], output_path: str | Path) -> None:
    """Sauvegarde une liste d'articles au format JSON Lines."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        for article in articles:
            file.write(json.dumps(article, ensure_ascii=False) + "\n")


def read_jsonl(input_path: str | Path) -> list[dict]:
    """Lit un fichier JSON Lines et retourne une liste de dictionnaires."""
    articles: list[dict] = []
    with Path(input_path).open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                articles.append(json.loads(line))
    return articles
