"""
Orchestration simple de la partie Personne 2.

Ce fichier lance automatiquement les 3 scripts dans le bon ordre :
1) Bronze -> Silver
2) Silver -> Gold
3) Rapport de qualité

Cette version est volontairement simple pour un projet étudiant.
Elle permet d'avoir une orchestration sans installer Apache Airflow.
"""

from __future__ import annotations

import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
LOGS_DIR = ROOT_DIR / "logs"

STEPS = [
    {
        "name": "Bronze vers Silver",
        "script": ROOT_DIR / "transformations" / "bronze_to_silver.py",
    },
    {
        "name": "Silver vers Gold",
        "script": ROOT_DIR / "transformations" / "silver_to_gold.py",
    },
    {
        "name": "Rapport de qualité",
        "script": ROOT_DIR / "transformations" / "data_quality.py",
    },
]


def run_step(step_name: str, script_path: Path, log_file: Path) -> None:
    """Lance une étape et arrête le pipeline en cas d'erreur."""
    print(f"\n=== Étape : {step_name} ===")
    print(f"Script : {script_path}")

    with log_file.open("a", encoding="utf-8") as log:
        log.write(f"\n\n=== Étape : {step_name} ===\n")
        log.write(f"Script : {script_path}\n")

        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(ROOT_DIR),
            text=True,
            capture_output=True,
        )

        log.write("\n--- STDOUT ---\n")
        log.write(result.stdout)
        log.write("\n--- STDERR ---\n")
        log.write(result.stderr)

    if result.stdout:
        print(result.stdout)

    if result.returncode != 0:
        print(result.stderr)
        raise RuntimeError(
            f"Le pipeline s'est arrêté pendant l'étape : {step_name}. Consulte le fichier log : {log_file}"
        )

    print(f"Étape terminée avec succès : {step_name}")


def main() -> None:
    """Lance tout le pipeline Personne 2."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = LOGS_DIR / f"pipeline_personne2_{timestamp}.log"

    print("Démarrage de l'orchestration Personne 2")
    print(f"Dossier projet : {ROOT_DIR}")
    print(f"Fichier log    : {log_file}")

    start_time = datetime.now()

    for step in STEPS:
        run_step(step["name"], step["script"], log_file)

    end_time = datetime.now()
    duration = end_time - start_time

    print("\nPipeline terminé avec succès.")
    print(f"Durée totale : {duration}")
    print(f"Log complet  : {log_file}")


if __name__ == "__main__":
    main()
