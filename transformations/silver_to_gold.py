"""
Script 2 : Transformation Silver -> Gold

Entrée  : data_lake/silver/articles_clean.csv
Sorties : data_lake/gold/articles_gold.csv
          data_lake/gold/articles_par_jour.csv
          data_lake/gold/articles_par_source.csv
          data_lake/gold/articles_par_categorie.csv
          data_lake/gold/top_mots_cles.csv
          data_lake/gold/tendances_actualite.csv

Rôle : produire des tables analytiques simples pour la Personne 3.
"""

from __future__ import annotations

from collections import Counter
from typing import List

import pandas as pd

from common import GOLD_DIR, SILVER_CSV_PATH, ensure_directories, extract_keywords

TOP_KEYWORDS_LIMIT = 30
TOP_KEYWORDS_PER_DAY = 10


def create_top_keywords(df: pd.DataFrame) -> pd.DataFrame:
    """Crée la table des mots-clés les plus fréquents."""
    all_keywords: List[str] = []

    for _, row in df.iterrows():
        text = f"{row.get('titre', '')} {row.get('contenu', '')}"
        all_keywords.extend(extract_keywords(text))

    counter = Counter(all_keywords)
    rows = [
        {"mot_cle": word, "frequence": count}
        for word, count in counter.most_common(TOP_KEYWORDS_LIMIT)
    ]
    return pd.DataFrame(rows)


def create_trends_by_day(df: pd.DataFrame) -> pd.DataFrame:
    """Crée une table de tendances : les mots-clés fréquents par jour."""
    trend_rows = []

    for date_jour, group in df.groupby("date_jour"):
        keywords = []
        for _, row in group.iterrows():
            text = f"{row.get('titre', '')} {row.get('contenu', '')}"
            keywords.extend(extract_keywords(text))

        counter = Counter(keywords)
        for word, count in counter.most_common(TOP_KEYWORDS_PER_DAY):
            trend_rows.append(
                {
                    "date_jour": date_jour,
                    "mot_cle": word,
                    "frequence": count,
                }
            )

    return pd.DataFrame(trend_rows)


def transform_silver_to_gold() -> None:
    """Fonction principale du script Silver -> Gold."""
    ensure_directories()

    if not SILVER_CSV_PATH.exists():
        raise FileNotFoundError(
            "Le fichier Silver n'existe pas. Lance d'abord : python transformations/bronze_to_silver.py"
        )

    print("[1/6] Lecture du fichier Silver...")
    df = pd.read_csv(SILVER_CSV_PATH)

    if df.empty:
        print("Le fichier Silver est vide. Impossible de produire la couche Gold.")
        return

    print("[2/6] Préparation de la table articles_gold...")
    df["date_publication"] = pd.to_datetime(df["date_publication"], errors="coerce")
    df["date_jour"] = df["date_publication"].dt.date.astype("string")
    df["annee"] = df["date_publication"].dt.year
    df["mois"] = df["date_publication"].dt.month
    df["jour"] = df["date_publication"].dt.day

    articles_gold = df.copy()

    print("[3/6] Agrégation : articles par jour...")
    articles_par_jour = (
        df.groupby("date_jour")
        .size()
        .reset_index(name="nombre_articles")
        .sort_values("date_jour")
    )

    print("[4/6] Agrégation : articles par source...")
    articles_par_source = (
        df.groupby("source")
        .size()
        .reset_index(name="nombre_articles")
        .sort_values("nombre_articles", ascending=False)
    )

    print("[5/6] Agrégation : articles par catégorie...")
    articles_par_categorie = (
        df.groupby("categorie")
        .size()
        .reset_index(name="nombre_articles")
        .sort_values("nombre_articles", ascending=False)
    )

    print("[6/6] Extraction des mots-clés et tendances...")
    top_mots_cles = create_top_keywords(df)
    tendances_actualite = create_trends_by_day(df)

    articles_gold.to_csv(GOLD_DIR / "articles_gold.csv", index=False, encoding="utf-8-sig")
    articles_par_jour.to_csv(GOLD_DIR / "articles_par_jour.csv", index=False, encoding="utf-8-sig")
    articles_par_source.to_csv(GOLD_DIR / "articles_par_source.csv", index=False, encoding="utf-8-sig")
    articles_par_categorie.to_csv(GOLD_DIR / "articles_par_categorie.csv", index=False, encoding="utf-8-sig")
    top_mots_cles.to_csv(GOLD_DIR / "top_mots_cles.csv", index=False, encoding="utf-8-sig")
    tendances_actualite.to_csv(GOLD_DIR / "tendances_actualite.csv", index=False, encoding="utf-8-sig")

    print("\nTransformation Silver -> Gold terminée.")
    print(f"Fichiers créés dans : {GOLD_DIR}")
    print("- articles_gold.csv")
    print("- articles_par_jour.csv")
    print("- articles_par_source.csv")
    print("- articles_par_categorie.csv")
    print("- top_mots_cles.csv")
    print("- tendances_actualite.csv")


if __name__ == "__main__":
    transform_silver_to_gold()
