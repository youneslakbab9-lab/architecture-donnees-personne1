# Guide complet - Partie Personne 2

## 1. Explication claire du rôle

La Personne 2 travaille entre la collecte des données et la visualisation finale. Elle reçoit les articles bruts fournis par la Personne 1 et les transforme en données propres, contrôlées et exploitables.

Elle est responsable de :

- la création du Data Lake ;
- l'organisation Bronze, Silver, Gold ;
- le nettoyage des articles ;
- les transformations ETL/ELT ;
- la qualité des données ;
- les fichiers analytiques Gold pour la Personne 3 ;
- l'orchestration du pipeline de traitement.

## 2. Liste détaillée des tâches

1. Créer la structure `data_lake/bronze`, `data_lake/silver`, `data_lake/gold`.
2. Recevoir le fichier JSON brut de la Personne 1.
3. Stocker ce fichier sans modification dans Bronze.
4. Développer le script `bronze_to_silver.py`.
5. Supprimer le HTML dans les contenus.
6. Normaliser les textes, les catégories et les dates.
7. Détecter la langue des articles.
8. Supprimer les doublons selon l'URL.
9. Rejeter les articles incomplets.
10. Sauvegarder les articles propres dans Silver.
11. Développer le script `silver_to_gold.py`.
12. Produire les agrégations Gold : articles par jour, source, catégorie, mots-clés et tendances.
13. Développer le script `data_quality.py`.
14. Générer un rapport de qualité.
15. Ajouter une orchestration avec `orchestration/run_pipeline.py`.
16. Fournir une version optionnelle avec Airflow.
17. Documenter l'exécution dans `README.md`.

## 3. Structure de dossier

```text
data_lake/
├── bronze/
├── silver/
└── gold/

transformations/
├── common.py
├── bronze_to_silver.py
├── silver_to_gold.py
└── data_quality.py

orchestration/
└── run_pipeline.py

airflow/dags/
└── personne2_medallion_dag.py
```

## 4. Structure du Data Lake

### Bronze

Contient les données brutes. On ne modifie rien.

### Silver

Contient les données nettoyées, normalisées et validées.

### Gold

Contient les tables analytiques prêtes pour la Personne 3.

## 5. Format des fichiers

### Bronze

Format JSON :

```json
[
  {
    "titre": "Titre",
    "auteur": "Auteur",
    "date_publication": "2026-05-01",
    "categorie": "Economie",
    "contenu": "<p>Texte...</p>",
    "source": "Hespress",
    "url": "https://example.com/article"
  }
]
```

### Silver

Format CSV et JSON :

```text
articles_clean.csv
articles_clean.json
rejected_articles.csv
```

### Gold

Format CSV :

```text
articles_gold.csv
articles_par_jour.csv
articles_par_source.csv
articles_par_categorie.csv
top_mots_cles.csv
tendances_actualite.csv
```

## 6. Exemple de données brutes Bronze

Le fichier `data_lake/bronze/articles_raw.json` contient déjà un exemple que tu peux remplacer par les données de ton collègue.

## 7. Bronze vers Silver

Le script `bronze_to_silver.py` transforme les articles bruts en articles propres.

Commande :

```bash
python transformations/bronze_to_silver.py
```

## 8. Silver vers Gold

Le script `silver_to_gold.py` transforme les articles propres en tables analytiques.

Commande :

```bash
python transformations/silver_to_gold.py
```

## 9. Opérations de nettoyage

Les opérations appliquées sont :

- suppression HTML avec BeautifulSoup ;
- suppression des doublons par URL ;
- normalisation du texte ;
- correction des dates avec pandas ;
- détection de la langue avec langdetect ;
- suppression des articles incomplets.

## 10. Tables Gold créées

- articles par jour ;
- articles par source ;
- articles par catégorie ;
- mots-clés les plus fréquents ;
- tendances d'actualité par jour.

## 11. Tests de qualité

Le script teste :

- article sans titre ;
- date manquante ou invalide ;
- contenu trop court ;
- URL dupliquée ;
- source manquante.

## 12. Rapport de qualité

Le rapport est créé dans :

```text
reports/data_quality_report.csv
reports/data_quality_report.txt
```

## 13. Requirements

Les bibliothèques nécessaires sont dans :

```text
requirements.txt
```

## 14. README

Le fichier `README.md` explique comment installer, lancer les scripts, lancer l'orchestration et corriger les erreurs.

## 15. Commandes étape par étape

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python orchestration/run_pipeline.py
```

Sur Linux/Mac :

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python orchestration/run_pipeline.py
```

## 16. Erreurs possibles

### Fichier JSON introuvable

Vérifier que le fichier existe :

```text
data_lake/bronze/articles_raw.json
```

### Bibliothèque manquante

Exécuter :

```bash
pip install -r requirements.txt
```

### JSON invalide

Vérifier que le fichier contient une liste JSON correcte ou du JSON Lines.

### Airflow ne marche pas

Utiliser la version simple :

```bash
python orchestration/run_pipeline.py
```

## 17. Explication pour l'oral

Voir le fichier `PRESENTATION_ORALE.md`.
