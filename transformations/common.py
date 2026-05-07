"""
Fonctions communes pour la partie Personne 2.
Objectif : garder le code simple et éviter de répéter les mêmes fonctions
entre bronze_to_silver.py, silver_to_gold.py et data_quality.py.
"""

from __future__ import annotations

import html
import json
import re
import unicodedata
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
from dateutil import parser as date_parser
from bs4 import BeautifulSoup
try:
    from langdetect import DetectorFactory, LangDetectException, detect
    # Pour obtenir des résultats plus stables avec langdetect
    DetectorFactory.seed = 0
except ImportError:  # permet au projet de fonctionner même si langdetect n'est pas encore installé
    detect = None

    class LangDetectException(Exception):
        pass

# Racine du projet : dossier parent de transformations/
ROOT_DIR = Path(__file__).resolve().parents[1]

BRONZE_DIR = ROOT_DIR / "data_lake" / "bronze"
SILVER_DIR = ROOT_DIR / "data_lake" / "silver"
GOLD_DIR = ROOT_DIR / "data_lake" / "gold"
REPORTS_DIR = ROOT_DIR / "reports"
LOGS_DIR = ROOT_DIR / "logs"

RAW_ARTICLES_PATH = BRONZE_DIR / "articles_raw.json"
SILVER_CSV_PATH = SILVER_DIR / "articles_clean.csv"
SILVER_JSON_PATH = SILVER_DIR / "articles_clean.json"
REJECTED_CSV_PATH = SILVER_DIR / "rejected_articles.csv"
QUALITY_REPORT_CSV_PATH = REPORTS_DIR / "data_quality_report.csv"
QUALITY_REPORT_TXT_PATH = REPORTS_DIR / "data_quality_report.txt"

EXPECTED_COLUMNS = [
    "titre",
    "auteur",
    "date_publication",
    "categorie",
    "contenu",
    "source",
    "url",
]

# Permet de s'adapter si la Personne 1 utilise des noms de colonnes anglais
COLUMN_ALIASES = {
    "titre": ["titre", "title", "headline"],
    "auteur": ["auteur", "author", "writer"],
    "date_publication": ["date_publication", "date", "published_at", "publication_date"],
    "categorie": ["categorie", "category", "rubrique", "theme", "topic"],
    "contenu": ["contenu", "content", "body", "texte", "text", "article"],
    "source": ["source", "site", "media", "newspaper"],
    "url": ["url", "link", "lien"],
}

STOPWORDS = {
    # Français
    "avec", "dans", "pour", "plus", "moins", "cette", "cela", "comme", "entre", "apres", "avant",
    "avoir", "etre", "sont", "nous", "vous", "leur", "leurs", "sans", "sous", "contre", "vers",
    "depuis", "aujourd", "hui", "article", "nouveau", "nouvelle", "annonce", "selon", "fait",
    "faire", "maroc", "marocaine", "marocain", "gouvernement", "ministere",
    # Anglais simple
    "this", "that", "with", "from", "have", "will", "about", "after", "before", "more", "less",
    "news", "article", "report", "said", "says", "government",
}


def ensure_directories() -> None:
    """Crée les dossiers nécessaires si leur création n'a pas encore été faite."""
    for directory in [BRONZE_DIR, SILVER_DIR, GOLD_DIR, REPORTS_DIR, LOGS_DIR]:
        directory.mkdir(parents=True, exist_ok=True)


def read_json_articles(path: Path = RAW_ARTICLES_PATH) -> List[Dict[str, Any]]:
    """
    Lit un fichier JSON contenant les articles.

    Formats acceptés :
    1) Liste JSON :
       [ {"titre": "..."}, {"titre": "..."} ]
    2) Objet JSON avec clé articles :
       {"articles": [ ... ]}
    3) JSON Lines :
       une ligne JSON par article.
    """
    if not path.exists():
        raise FileNotFoundError(
            f"Fichier introuvable : {path}. Place le fichier articles_raw.json dans data_lake/bronze/."
        )

    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []

    try:
        data = json.loads(text)
        if isinstance(data, list):
            return data
        if isinstance(data, dict) and "articles" in data and isinstance(data["articles"], list):
            return data["articles"]
        if isinstance(data, dict):
            # Cas où le fichier contient un seul article
            return [data]
    except json.JSONDecodeError:
        # On essaie le format JSON Lines
        articles = []
        for line_number, line in enumerate(text.splitlines(), start=1):
            line = line.strip()
            if not line:
                continue
            try:
                articles.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Erreur JSON à la ligne {line_number}. Vérifie le format du fichier Bronze."
                ) from exc
        return articles

    raise ValueError("Format JSON non reconnu. Utilise une liste JSON ou JSON Lines.")


def standardize_columns(articles: List[Dict[str, Any]]) -> pd.DataFrame:
    """Transforme la liste d'articles en DataFrame avec des colonnes standard."""
    df = pd.DataFrame(articles)

    if df.empty:
        return pd.DataFrame(columns=EXPECTED_COLUMNS)

    # Renommer les colonnes si la Personne 1 a utilisé des noms différents
    rename_map = {}
    lower_columns = {str(col).lower().strip(): col for col in df.columns}

    for standard_name, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            alias_lower = alias.lower().strip()
            if alias_lower in lower_columns:
                rename_map[lower_columns[alias_lower]] = standard_name
                break

    df = df.rename(columns=rename_map)

    # Ajouter les colonnes manquantes avec une valeur vide
    for col in EXPECTED_COLUMNS:
        if col not in df.columns:
            df[col] = ""

    return df[EXPECTED_COLUMNS].copy()


def remove_html(text: Any) -> str:
    """Supprime les balises HTML et décode les caractères spéciaux HTML."""
    if pd.isna(text):
        return ""
    text = str(text)
    text = html.unescape(text)
    text = BeautifulSoup(text, "html.parser").get_text(separator=" ")
    return normalize_spaces(text)


def normalize_spaces(text: Any) -> str:
    """Supprime les espaces multiples et les retours à la ligne inutiles."""
    if pd.isna(text):
        return ""
    text = str(text).replace("\n", " ").replace("\t", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def normalize_text_for_analysis(text: Any) -> str:
    """
    Normalise le texte pour l'analyse des mots-clés :
    - minuscule
    - suppression des accents
    - suppression ponctuation excessive
    """
    text = normalize_spaces(text).lower()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(char for char in text if not unicodedata.combining(char))
    text = re.sub(r"[^a-zA-Z0-9À-ÿ\s'-]", " ", text)
    return normalize_spaces(text)


def normalize_category(value: Any) -> str:
    """Uniformise les catégories pour éviter Economie, économie, ECONOMIE, etc."""
    value = normalize_spaces(value)
    if not value:
        return "inconnue"
    value = value.lower()
    value = value.replace("é", "e").replace("è", "e").replace("ê", "e")
    value = value.replace("actualite", "actualité")
    mapping = {
        "economie": "économie",
        "eco": "économie",
        "sport": "sport",
        "sports": "sport",
        "politique": "politique",
        "societe": "société",
        "education": "éducation",
        "international": "international",
        "monde": "international",
    }
    return mapping.get(value, value)


def _parse_one_date(value: Any):
    """Convertit une date individuelle en timestamp, en gardant les dates ISO correctes."""
    value = normalize_spaces(value)
    if not value:
        return pd.NaT

    # Si la date commence par l'année, ex: 2026-05-01, on privilégie yearfirst.
    try:
        if re.match(r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}", value):
            return pd.Timestamp(date_parser.parse(value, yearfirst=True, dayfirst=False))
        # Sinon, on accepte les formats fréquents en français, ex: 01/05/2026.
        return pd.Timestamp(date_parser.parse(value, dayfirst=True))
    except Exception:
        return pd.NaT


def parse_dates(series: pd.Series) -> pd.Series:
    """Convertit différentes formes de dates en datetime pandas."""
    return series.apply(_parse_one_date)


def detect_language_safe(title: Any, content: Any) -> str:
    """Détecte la langue avec langdetect. En cas d'échec, renvoie 'unknown'."""
    text = f"{normalize_spaces(title)} {normalize_spaces(content)}".strip()
    if len(text) < 30:
        return "unknown"
    if detect is None:
        return "unknown"
    try:
        return detect(text)
    except LangDetectException:
        return "unknown"


def extract_keywords(text: str, min_length: int = 4) -> List[str]:
    """Extrait des mots-clés simples à partir d'un texte."""
    normalized = normalize_text_for_analysis(text)
    words = re.findall(r"\b[a-zA-ZÀ-ÿ]{%d,}\b" % min_length, normalized)
    return [word for word in words if word not in STOPWORDS]
