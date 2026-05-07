"""
Script 3 : Tests simples de qualité des données

Entrées possibles :
- data_lake/bronze/articles_raw.json
- data_lake/silver/articles_clean.csv
- data_lake/silver/rejected_articles.csv

Sorties :
- reports/data_quality_report.csv
- reports/data_quality_report.txt

Rôle : produire un rapport de qualité compréhensible pour la démonstration.
"""

from __future__ import annotations

import pandas as pd

from common import (
    QUALITY_REPORT_CSV_PATH,
    QUALITY_REPORT_TXT_PATH,
    RAW_ARTICLES_PATH,
    REJECTED_CSV_PATH,
    SILVER_CSV_PATH,
    ensure_directories,
    normalize_spaces,
    parse_dates,
    read_json_articles,
    remove_html,
    standardize_columns,
)

MIN_CONTENT_LENGTH = 50


def count_test_result(df: pd.DataFrame) -> pd.DataFrame:
    """Calcule les tests de qualité sur les articles bruts."""
    if df.empty:
        return pd.DataFrame(
            columns=["test", "dimension", "nombre_erreurs", "description"]
        )

    # Nettoyage minimum pour tester correctement
    for col in ["titre", "source", "url"]:
        df[col] = df[col].apply(normalize_spaces)
    df["contenu_clean"] = df["contenu"].apply(remove_html)
    df["date_parsed"] = parse_dates(df["date_publication"])
    df["is_duplicate_url"] = df.duplicated(subset=["url"], keep="first") & df["url"].ne("")

    total = len(df)

    tests = [
        {
            "test": "article_sans_titre",
            "dimension": "complétude",
            "nombre_erreurs": int(df["titre"].eq("").sum()),
            "description": "Articles dont le titre est vide ou manquant.",
        },
        {
            "test": "date_manquante_ou_invalide",
            "dimension": "validité",
            "nombre_erreurs": int(df["date_parsed"].isna().sum()),
            "description": "Articles sans date ou avec une date impossible à convertir.",
        },
        {
            "test": "contenu_trop_court",
            "dimension": "complétude",
            "nombre_erreurs": int(df["contenu_clean"].str.len().lt(MIN_CONTENT_LENGTH).sum()),
            "description": f"Articles avec un contenu inférieur à {MIN_CONTENT_LENGTH} caractères.",
        },
        {
            "test": "url_dupliquee",
            "dimension": "cohérence",
            "nombre_erreurs": int(df["is_duplicate_url"].sum()),
            "description": "Articles ayant une URL déjà présente dans le fichier brut.",
        },
        {
            "test": "source_manquante",
            "dimension": "complétude",
            "nombre_erreurs": int(df["source"].eq("").sum()),
            "description": "Articles dont la source est vide ou manquante.",
        },
    ]

    report_df = pd.DataFrame(tests)
    report_df["nombre_articles_bruts"] = total
    report_df["taux_erreur_%"] = (report_df["nombre_erreurs"] / total * 100).round(2)
    return report_df


def write_text_report(report_df: pd.DataFrame, total_raw: int, total_clean: int, total_rejected: int) -> None:
    """Crée un rapport TXT lisible."""
    lines = []
    lines.append("Rapport de qualité des données")
    lines.append("==============================")
    lines.append("")
    lines.append(f"Nombre total d'articles bruts   : {total_raw}")
    lines.append(f"Nombre d'articles valides Silver: {total_clean}")
    lines.append(f"Nombre d'articles rejetés       : {total_rejected}")
    lines.append("")
    lines.append("Tests effectués :")

    for _, row in report_df.iterrows():
        lines.append(
            f"- {row['test']} | dimension: {row['dimension']} | erreurs: {row['nombre_erreurs']} | taux: {row['taux_erreur_%']}%"
        )

    lines.append("")
    lines.append("Interprétation :")
    lines.append("- Complétude : vérifie si les champs importants sont présents.")
    lines.append("- Cohérence : vérifie les contradictions ou doublons, par exemple une URL répétée.")
    lines.append("- Validité : vérifie si les valeurs respectent un format utilisable, par exemple la date.")

    QUALITY_REPORT_TXT_PATH.write_text("\n".join(lines), encoding="utf-8")


def run_quality_checks() -> None:
    """Fonction principale du rapport de qualité."""
    ensure_directories()

    print("Lecture des données Bronze...")
    articles = read_json_articles(RAW_ARTICLES_PATH)
    raw_df = standardize_columns(articles)

    total_raw = len(raw_df)
    total_clean = 0
    total_rejected = 0

    if SILVER_CSV_PATH.exists():
        total_clean = len(pd.read_csv(SILVER_CSV_PATH))

    if REJECTED_CSV_PATH.exists():
        total_rejected = len(pd.read_csv(REJECTED_CSV_PATH))

    print("Calcul des tests de qualité...")
    report_df = count_test_result(raw_df)

    report_df.to_csv(QUALITY_REPORT_CSV_PATH, index=False, encoding="utf-8-sig")
    write_text_report(report_df, total_raw, total_clean, total_rejected)

    print("\nRapport de qualité créé.")
    print(f"CSV : {QUALITY_REPORT_CSV_PATH}")
    print(f"TXT : {QUALITY_REPORT_TXT_PATH}")


if __name__ == "__main__":
    run_quality_checks()
