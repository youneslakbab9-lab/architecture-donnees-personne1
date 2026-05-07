"""
Script 1 : Transformation Bronze -> Silver

Entrée  : data_lake/bronze/articles_raw.json
Sorties : data_lake/silver/articles_clean.csv
          data_lake/silver/articles_clean.json
          data_lake/silver/rejected_articles.csv

Rôle : nettoyer et normaliser les articles bruts fournis par la Personne 1.
"""

from __future__ import annotations

import pandas as pd

from common import (
    RAW_ARTICLES_PATH,
    REJECTED_CSV_PATH,
    REPORTS_DIR,
    SILVER_CSV_PATH,
    SILVER_JSON_PATH,
    detect_language_safe,
    ensure_directories,
    normalize_category,
    normalize_spaces,
    parse_dates,
    read_json_articles,
    remove_html,
    standardize_columns,
)

MIN_CONTENT_LENGTH = 50


def build_rejection_reasons(row: pd.Series) -> str:
    """Retourne les raisons de rejet d'un article sous forme de texte."""
    reasons = []

    if not row["titre"]:
        reasons.append("titre manquant")

    if pd.isna(row["date_publication"]):
        reasons.append("date manquante ou invalide")

    if len(row["contenu"]) < MIN_CONTENT_LENGTH:
        reasons.append("contenu trop court")

    if not row["source"]:
        reasons.append("source manquante")

    if not row["url"]:
        reasons.append("url manquante")

    if row.get("is_duplicate_url", False):
        reasons.append("url dupliquée")

    return "; ".join(reasons)


def transform_bronze_to_silver() -> None:
    """Fonction principale du script Bronze -> Silver."""
    ensure_directories()

    print("[1/5] Lecture des articles bruts depuis Bronze...")
    articles = read_json_articles(RAW_ARTICLES_PATH)
    df = standardize_columns(articles)

    print(f"Nombre d'articles bruts lus : {len(df)}")

    if df.empty:
        print("Aucun article à traiter. Vérifie le fichier data_lake/bronze/articles_raw.json.")
        return

    print("[2/5] Nettoyage HTML et normalisation du texte...")
    for col in ["titre", "auteur", "categorie", "source", "url"]:
        df[col] = df[col].apply(normalize_spaces)

    df["contenu"] = df["contenu"].apply(remove_html)
    df["titre"] = df["titre"].apply(remove_html)
    df["categorie"] = df["categorie"].apply(normalize_category)

    print("[3/5] Correction et formatage des dates...")
    df["date_publication"] = parse_dates(df["date_publication"])
    df["date_jour"] = df["date_publication"].dt.date.astype("string")

    print("[4/5] Détection de langue et suppression des doublons...")
    df["langue"] = df.apply(lambda row: detect_language_safe(row["titre"], row["contenu"]), axis=1)
    df["longueur_contenu"] = df["contenu"].str.len()

    # Une URL identifie normalement un article. Si l'URL apparaît plusieurs fois, on garde la première version.
    df["is_duplicate_url"] = df.duplicated(subset=["url"], keep="first") & df["url"].ne("")

    print("[5/5] Contrôle des articles incomplets...")
    df["rejection_reason"] = df.apply(build_rejection_reasons, axis=1)

    rejected_df = df[df["rejection_reason"].ne("")].copy()
    clean_df = df[df["rejection_reason"].eq("")].copy()

    # On ajoute un identifiant simple pour faciliter l'exploitation par la Personne 3.
    clean_df = clean_df.drop(columns=["is_duplicate_url", "rejection_reason"])
    clean_df.insert(0, "article_id", range(1, len(clean_df) + 1))

    # Dates au format texte standard dans les fichiers de sortie
    clean_df["date_publication"] = clean_df["date_publication"].dt.strftime("%Y-%m-%d %H:%M:%S")

    rejected_df["date_publication"] = rejected_df["date_publication"].dt.strftime("%Y-%m-%d %H:%M:%S")

    clean_df.to_csv(SILVER_CSV_PATH, index=False, encoding="utf-8-sig")
    clean_df.to_json(SILVER_JSON_PATH, orient="records", force_ascii=False, indent=2)
    rejected_df.to_csv(REJECTED_CSV_PATH, index=False, encoding="utf-8-sig")

    summary_path = REPORTS_DIR / "bronze_to_silver_summary.txt"
    summary_text = f"""Résumé Bronze -> Silver
========================
Articles bruts lus        : {len(df)}
Articles valides Silver   : {len(clean_df)}
Articles rejetés          : {len(rejected_df)}
Fichier Silver CSV        : {SILVER_CSV_PATH}
Fichier Silver JSON       : {SILVER_JSON_PATH}
Fichier articles rejetés  : {REJECTED_CSV_PATH}
"""
    summary_path.write_text(summary_text, encoding="utf-8")

    print("\nTransformation Bronze -> Silver terminée.")
    print(summary_text)


if __name__ == "__main__":
    transform_bronze_to_silver()
