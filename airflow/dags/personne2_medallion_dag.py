"""
DAG Airflow optionnel pour orchestrer la partie Personne 2.

Important : ce fichier est optionnel.
La version la plus simple reste : python orchestration/run_pipeline.py

Pour utiliser ce DAG avec Airflow :
1) Installer/configurer Airflow.
2) Placer ce fichier dans le dossier dags/ d'Airflow.
3) Définir la variable d'environnement PROJECT_DIR vers la racine du projet.
   Exemple : export PROJECT_DIR=/home/user/personne2_data_lake_orchestration
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_DIR = os.environ.get("PROJECT_DIR", "/opt/airflow/personne2_data_lake_orchestration")
PYTHON_BIN = os.environ.get("PYTHON_BIN", "python")

DEFAULT_ARGS = {
    "owner": "personne2",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="personne2_medallion_pipeline",
    description="Orchestration Bronze -> Silver -> Gold + qualité pour la partie Personne 2",
    default_args=DEFAULT_ARGS,
    start_date=datetime(2026, 1, 1),
    schedule_interval="@hourly",
    catchup=False,
    tags=["architecture-donnees", "medallion", "personne2"],
) as dag:

    bronze_to_silver = BashOperator(
        task_id="bronze_to_silver",
        bash_command=f"cd {PROJECT_DIR} && {PYTHON_BIN} transformations/bronze_to_silver.py",
    )

    silver_to_gold = BashOperator(
        task_id="silver_to_gold",
        bash_command=f"cd {PROJECT_DIR} && {PYTHON_BIN} transformations/silver_to_gold.py",
    )

    data_quality = BashOperator(
        task_id="data_quality_report",
        bash_command=f"cd {PROJECT_DIR} && {PYTHON_BIN} transformations/data_quality.py",
    )

    bronze_to_silver >> silver_to_gold >> data_quality
