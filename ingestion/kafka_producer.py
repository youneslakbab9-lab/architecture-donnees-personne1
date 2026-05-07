"""
Kafka Producer pour envoyer chaque article comme evenement streaming.
Version simple : lit un fichier JSONL et publie chaque ligne dans un topic Kafka.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from scrapers.scraper_utils import read_jsonl, save_jsonl

DEFAULT_TOPIC = "news_articles"
DEFAULT_BOOTSTRAP_SERVERS = "localhost:9092"


def create_kafka_producer(bootstrap_servers: str):
    """Cree un KafkaProducer. L'import est ici pour rendre Kafka optionnel."""
    try:
        from kafka import KafkaProducer
    except ImportError as error:
        raise RuntimeError(
            "La bibliotheque kafka-python n'est pas installee. "
            "Installez-la avec : pip install kafka-python"
        ) from error

    return KafkaProducer(
        bootstrap_servers=bootstrap_servers,
        key_serializer=lambda key: key.encode("utf-8"),
        value_serializer=lambda value: json.dumps(value, ensure_ascii=False).encode("utf-8"),
    )


def send_articles_to_kafka(
    articles: list[dict],
    topic: str | None = None,
    bootstrap_servers: str | None = None,
    fallback_dir: str = "data_lake/bronze",
) -> bool:
    """
    Envoie une liste d'articles vers Kafka.
    Si Kafka n'est pas disponible, sauvegarde les articles dans un fichier fallback JSONL.
    """
    topic = topic or os.getenv("KAFKA_TOPIC", DEFAULT_TOPIC)
    bootstrap_servers = bootstrap_servers or os.getenv(
        "KAFKA_BOOTSTRAP_SERVERS", DEFAULT_BOOTSTRAP_SERVERS
    )

    try:
        producer = create_kafka_producer(bootstrap_servers)

        for article in articles:
            key = article.get("id", article.get("url", "unknown"))
            producer.send(topic, key=key, value=article)
            print(f"Article envoye vers Kafka : {article.get('title')}")

        producer.flush()
        producer.close()
        print(f"{len(articles)} articles envoyes vers le topic Kafka '{topic}'.")
        return True

    except Exception as error:
        print(f"Kafka indisponible ou erreur Kafka : {error}")
        print("Version simple sans Kafka : sauvegarde locale des evenements.")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        fallback_path = PROJECT_ROOT / fallback_dir / f"events_without_kafka_{timestamp}.jsonl"
        save_jsonl(articles, fallback_path)
        print(f"Evenements sauvegardes dans : {fallback_path}")
        return False


def send_file_to_kafka(input_file: str | Path) -> bool:
    """Lit un fichier JSONL puis envoie les articles vers Kafka."""
    articles = read_jsonl(input_file)
    return send_articles_to_kafka(articles)


def main() -> None:
    parser = argparse.ArgumentParser(description="Kafka Producer des articles collectes")
    parser.add_argument(
        "--input",
        required=True,
        help="Chemin du fichier JSONL genere par batch_ingestion.py",
    )
    parser.add_argument(
        "--topic",
        default=os.getenv("KAFKA_TOPIC", DEFAULT_TOPIC),
        help="Nom du topic Kafka",
    )
    parser.add_argument(
        "--bootstrap-servers",
        default=os.getenv("KAFKA_BOOTSTRAP_SERVERS", DEFAULT_BOOTSTRAP_SERVERS),
        help="Adresse du broker Kafka, exemple localhost:9092",
    )
    args = parser.parse_args()

    articles = read_jsonl(args.input)
    send_articles_to_kafka(
        articles=articles,
        topic=args.topic,
        bootstrap_servers=args.bootstrap_servers,
    )


if __name__ == "__main__":
    main()
