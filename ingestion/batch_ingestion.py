"""
Ingestion batch pour la partie Personne 1.
Ce script lance automatiquement les scrapers et sauvegarde les articles bruts.
"""

from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime
from pathlib import Path

# Permet d'executer le script depuis la racine du projet.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from scrapers.scraper_bbc import scrape_bbc
from scrapers.scraper_hespress import scrape_hespress
from scrapers.scraper_utils import save_jsonl


def run_batch(limit_per_source: int = 5, output_dir: str = "data_lake/bronze") -> Path:
    """Lance tous les scrapers et sauvegarde le resultat dans un fichier JSONL."""
    print("Debut ingestion batch...")

    all_articles: list[dict] = []

    print("Scraping Hespress...")
    all_articles.extend(scrape_hespress(limit=limit_per_source))

    print("Scraping BBC News...")
    all_articles.extend(scrape_bbc(limit=limit_per_source))

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = PROJECT_ROOT / output_dir / f"articles_batch_{timestamp}.jsonl"
    save_jsonl(all_articles, output_path)

    print(f"Ingestion terminee : {len(all_articles)} articles sauvegardes.")
    print(f"Fichier de sortie : {output_path}")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingestion batch des articles de presse")
    parser.add_argument("--limit", type=int, default=5, help="Nombre d'articles par source")
    parser.add_argument(
        "--output-dir",
        default="data_lake/bronze",
        help="Dossier de sortie des articles bruts",
    )
    parser.add_argument(
        "--loop",
        action="store_true",
        help="Lance le batch en boucle, par exemple toutes les heures",
    )
    parser.add_argument(
        "--interval-minutes",
        type=int,
        default=60,
        help="Intervalle en minutes si --loop est utilise",
    )
    parser.add_argument(
        "--with-kafka",
        action="store_true",
        help="Apres le batch, envoie aussi les articles vers Kafka",
    )
    args = parser.parse_args()

    while True:
        output_file = run_batch(limit_per_source=args.limit, output_dir=args.output_dir)

        if args.with_kafka:
            from ingestion.kafka_producer import send_file_to_kafka

            send_file_to_kafka(output_file)

        if not args.loop:
            break

        print(f"Prochaine execution dans {args.interval_minutes} minutes...")
        time.sleep(args.interval_minutes * 60)


if __name__ == "__main__":
    main()
