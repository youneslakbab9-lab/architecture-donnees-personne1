# Projet Architecture de données - Partie Personne 2

## 1. Rôle de la Personne 2

Dans ce projet, la Personne 2 est responsable de la partie **Data Lake, transformations et qualité des données**.

La Personne 1 fournit les articles bruts au format JSON. La Personne 2 doit ensuite :

- organiser les données dans un Data Lake ;
- construire l'architecture Médaillon : Bronze, Silver, Gold ;
- nettoyer et normaliser les articles ;
- transformer les données avec des scripts ETL/ELT en Python ;
- appliquer des contrôles de qualité ;
- produire les fichiers analytiques Gold pour la Personne 3.

La Personne 3 utilisera les fichiers Gold pour créer le Data Warehouse et les dashboards.

---

## 2. Architecture de la partie Personne 2

```text
Personne 1
  ↓
Articles JSON bruts
  ↓
data_lake/bronze/
  ↓
bronze_to_silver.py
  ↓
data_lake/silver/
  ↓
silver_to_gold.py
  ↓
data_lake/gold/
  ↓
Personne 3 : Data Warehouse + dashboards
```

---

## 3. Structure du projet

```text
personne2_data_lake_orchestration/
│
├── data_lake/
│   ├── bronze/
│   │   └── articles_raw.json
│   ├── silver/
│   │   └── fichiers générés automatiquement
│   └── gold/
│       └── fichiers générés automatiquement
│
├── transformations/
│   ├── common.py
│   ├── bronze_to_silver.py
│   ├── silver_to_gold.py
│   └── data_quality.py
│
├── orchestration/
│   └── run_pipeline.py
│
├── airflow/
│   └── dags/
│       └── personne2_medallion_dag.py
│
├── reports/
│   └── rapports générés automatiquement
│
├── logs/
│   └── logs de l'orchestration
│
├── docs/
│   ├── guide_personne2.md
│   └── data_dictionary.md
│
├── requirements.txt
├── requirements-airflow.txt
├── PRESENTATION_ORALE.md
└── README.md
```

---

## 4. Format du fichier Bronze

La Personne 1 doit fournir un fichier :

```text
data_lake/bronze/articles_raw.json
```

Format attendu :

```json
[
  {
    "titre": "Titre de l'article",
    "auteur": "Nom de l'auteur",
    "date_publication": "2026-05-01 10:30:00",
    "categorie": "Economie",
    "contenu": "<p>Contenu HTML ou texte de l'article...</p>",
    "source": "Hespress",
    "url": "https://example.com/article-1"
  }
]
```

Le script accepte aussi un fichier JSON Lines, c'est-à-dire un article JSON par ligne.

---

## 5. Couche Bronze

La couche Bronze contient les articles bruts, sans modification.

Fichier :

```text
data_lake/bronze/articles_raw.json
```

Objectif : garder l'historique complet et original des données.

---

## 6. Couche Silver

La couche Silver contient les articles nettoyés et normalisés.

Fichiers générés :

```text
data_lake/silver/articles_clean.csv
data_lake/silver/articles_clean.json
data_lake/silver/rejected_articles.csv
```

Nettoyages appliqués :

- suppression des balises HTML ;
- suppression des espaces inutiles ;
- normalisation des catégories ;
- correction et standardisation des dates ;
- détection de la langue ;
- suppression des doublons par URL ;
- rejet des articles incomplets.

---

## 7. Couche Gold

La couche Gold contient les fichiers analytiques prêts pour la Personne 3.

Fichiers générés :

```text
data_lake/gold/articles_gold.csv
data_lake/gold/articles_par_jour.csv
data_lake/gold/articles_par_source.csv
data_lake/gold/articles_par_categorie.csv
data_lake/gold/top_mots_cles.csv
data_lake/gold/tendances_actualite.csv
```

Ces fichiers permettent d'alimenter un Data Warehouse ou un dashboard Power BI, Metabase, Superset, Grafana, etc.

---

## 8. Installation

Depuis la racine du projet :

```bash
python -m venv venv
```

Sur Windows :

```bash
venv\Scripts\activate
```

Sur Linux / Mac :

```bash
source venv/bin/activate
```

Installer les bibliothèques :

```bash
pip install -r requirements.txt
```

---

## 9. Exécution étape par étape

### Étape 1 : transformer Bronze vers Silver

```bash
python transformations/bronze_to_silver.py
```

### Étape 2 : transformer Silver vers Gold

```bash
python transformations/silver_to_gold.py
```

### Étape 3 : générer le rapport de qualité

```bash
python transformations/data_quality.py
```

---

## 10. Orchestration simple sans Airflow

Pour lancer tout le pipeline automatiquement dans le bon ordre :

```bash
python orchestration/run_pipeline.py
```

Ce fichier lance automatiquement :

```text
bronze_to_silver.py
↓
silver_to_gold.py
↓
data_quality.py
```

Un fichier log est créé dans :

```text
logs/
```

Cette version est la plus simple à présenter et à exécuter pour un projet étudiant.

---

## 11. Orchestration optionnelle avec Airflow

Un DAG Airflow est fourni ici :

```text
airflow/dags/personne2_medallion_dag.py
```

Il contient trois tâches :

```text
bronze_to_silver >> silver_to_gold >> data_quality_report
```

Airflow est optionnel, car il est plus lourd à installer. Pour une démonstration simple, utilisez plutôt :

```bash
python orchestration/run_pipeline.py
```

Si vous voulez tester Airflow, installez d'abord :

```bash
pip install -r requirements-airflow.txt
```

Puis configurez la variable d'environnement `PROJECT_DIR` vers la racine du projet.

---

## 12. Rapport de qualité

Le rapport de qualité est généré dans :

```text
reports/data_quality_report.csv
reports/data_quality_report.txt
```

Tests appliqués :

- article sans titre ;
- date manquante ou invalide ;
- contenu trop court ;
- URL dupliquée ;
- source manquante.

Dimensions utilisées :

- complétude ;
- cohérence ;
- validité.

---

## 13. Erreurs possibles et solutions

### Erreur : ModuleNotFoundError

Cause : les bibliothèques ne sont pas installées.

Solution :

```bash
pip install -r requirements.txt
```

### Erreur : FileNotFoundError articles_raw.json

Cause : le fichier Bronze n'est pas au bon endroit.

Solution : placez le fichier ici :

```text
data_lake/bronze/articles_raw.json
```

### Erreur : JSONDecodeError

Cause : le fichier JSON est mal formé.

Solution : vérifiez que le fichier est une liste JSON valide :

```json
[
  {"titre": "..."},
  {"titre": "..."}
]
```

ou un fichier JSON Lines valide.

### Erreur : aucun fichier Gold créé

Cause : le fichier Silver n'existe pas encore.

Solution : lancez d'abord :

```bash
python transformations/bronze_to_silver.py
```

puis :

```bash
python transformations/silver_to_gold.py
```

### Erreur : Airflow ne trouve pas le projet

Cause : la variable `PROJECT_DIR` n'est pas configurée.

Solution : définir `PROJECT_DIR` vers la racine du projet avant de lancer Airflow.

---

## 14. Commandes Git conseillées

Créer une branche pour ta partie :

```bash
git checkout -b personne2-data-lake-orchestration
```

Ajouter les fichiers :

```bash
git add .
```

Faire un commit :

```bash
git commit -m "Ajout partie Personne 2 Data Lake, transformations, qualité et orchestration"
```

Envoyer sur GitHub :

```bash
git push origin personne2-data-lake-orchestration
```
