# Personne 1 - Collecte des donnees et ingestion

Projet : Architecture de donnees - Articles de presse

Cette partie correspond au role **Personne 1** : collecte web, scraping, ingestion batch, ingestion streaming Kafka et preparation des articles bruts au format JSON.

## 1. Objectif

Le but est de recuperer automatiquement des articles de presse depuis plusieurs sites d'actualite, puis de les fournir au reste du pipeline sous un format JSON simple et standard.

Sources incluses :

- Source marocaine : **Hespress**
- Source internationale : **BBC News**

Les articles collectes sont sauvegardes dans :

```text
data_lake/bronze/
```

Ce dossier represente la couche Bronze du Data Lake, c'est-a-dire les donnees brutes.

## 2. Structure du projet

```text
personne1_collecte_ingestion/
  scrapers/
    __init__.py
    scraper_utils.py
    scraper_hespress.py
    scraper_bbc.py
  ingestion/
    __init__.py
    batch_ingestion.py
    kafka_producer.py
  data_lake/
    bronze/
      .gitkeep
  docs/
    personne1_presentation_orale.md
  sample_article.json
  requirements.txt
  README.md
```

## 3. Installation

### Etape 1 : creer un environnement virtuel

```bash
python -m venv .venv
```

### Etape 2 : activer l'environnement

Sur Windows :

```bash
.venv\Scripts\activate
```

Sur Linux / macOS :

```bash
source .venv/bin/activate
```

### Etape 3 : installer les bibliotheques

```bash
pip install -r requirements.txt
```

## 4. Lancer un scraper seul

### Scraper Hespress

```bash
python scrapers/scraper_hespress.py
```

Sortie attendue :

```text
data_lake/bronze/hespress_articles.jsonl
```

### Scraper BBC News

```bash
python scrapers/scraper_bbc.py
```

Sortie attendue :

```text
data_lake/bronze/bbc_articles.jsonl
```

## 5. Lancer l'ingestion batch

Le batch lance tous les scrapers et sauvegarde un fichier JSONL dans la couche Bronze.

```bash
python ingestion/batch_ingestion.py --limit 5
```

Exemple de sortie :

```text
data_lake/bronze/articles_batch_20260506_120000.jsonl
```

## 6. Lancer le batch automatiquement toutes les heures

Version simple sans Airflow :

```bash
python ingestion/batch_ingestion.py --limit 5 --loop --interval-minutes 60
```

Pour un vrai deploiement, l'orchestration peut ensuite etre remplacee par Airflow ou Nifi dans la partie integration du projet.

## 7. Version streaming avec Kafka

Kafka est optionnel dans ce dossier. Si votre groupe a deja un broker Kafka qui tourne sur `localhost:9092`, vous pouvez envoyer les articles avec :

```bash
python ingestion/kafka_producer.py --input data_lake/bronze/articles_batch_YYYYMMDD_HHMMSS.jsonl --topic news_articles --bootstrap-servers localhost:9092
```

Vous pouvez aussi lancer le batch puis envoyer directement vers Kafka :

```bash
python ingestion/batch_ingestion.py --limit 5 --with-kafka
```

Variables d'environnement possibles :

```bash
export KAFKA_BOOTSTRAP_SERVERS=localhost:9092
export KAFKA_TOPIC=news_articles
```

## 8. Version simple sans Kafka

Si Kafka n'est pas installe ou ne fonctionne pas, le producer ne bloque pas le projet. Il sauvegarde les evenements localement dans :

```text
data_lake/bronze/events_without_kafka_YYYYMMDD_HHMMSS.jsonl
```

Cette version locale est suffisante pour continuer le travail avec la Personne 2.

## 9. Format JSON final d'un article

```json
{
  "id": "8f12ab34cd56ef90",
  "title": "Exemple de titre d'article",
  "author": "Nom de l'auteur ou unknown",
  "published_at": "2026-05-06T10:30:00Z",
  "category": "Politique",
  "content": "Contenu complet de l'article collecte depuis la page web. Le texte est nettoye et sans balises HTML.",
  "source": "Hespress",
  "url": "https://www.hespress.com/exemple-article.html",
  "image_url": "https://www.hespress.com/example-image.jpg",
  "language": "ar",
  "scraped_at": "2026-05-06T11:00:00+00:00"
}
```

## 10. Erreurs possibles et corrections

### Erreur : ModuleNotFoundError

Cause : les bibliotheques ne sont pas installees ou l'environnement virtuel n'est pas active.

Correction :

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

Sur Windows :

```bash
.venv\Scripts\activate
pip install -r requirements.txt
```

### Erreur : 403 Forbidden

Cause : le site refuse parfois les requetes automatiques.

Corrections possibles :

- verifier la connexion Internet ;
- attendre quelques minutes ;
- reduire la frequence de scraping ;
- garder un User-Agent dans les requetes ;
- respecter les conditions d'utilisation du site.

### Erreur : aucun article recupere

Cause : le site a change sa structure HTML ou les selecteurs CSS ne correspondent plus.

Corrections possibles :

- ouvrir la page dans le navigateur ;
- inspecter le HTML ;
- modifier les selecteurs dans `scraper_hespress.py` ou `scraper_bbc.py` ;
- verifier que les liens d'articles sont bien detectes dans `get_article_links()`.

### Erreur : contenu trop court

Cause : le scraper a recupere une page qui n'est pas un vrai article, ou le contenu est charge dynamiquement en JavaScript.

Corrections possibles :

- augmenter le nombre de liens testes avec `--limit` ;
- modifier les selecteurs de contenu ;
- ignorer l'article incomplet ;
- utiliser plus tard un outil plus avance comme Selenium si necessaire.

### Erreur : Kafka indisponible

Cause : le broker Kafka n'est pas lance ou l'adresse est incorrecte.

Corrections possibles :

- verifier que Kafka tourne ;
- verifier `localhost:9092` ;
- verifier le topic ;
- utiliser la version simple sans Kafka.

## 11. Ce que la Personne 2 doit recuperer

La Personne 2 doit lire les fichiers JSONL dans :

```text
data_lake/bronze/
```

Chaque ligne du fichier est un article JSON brut. La Personne 2 pourra ensuite faire le nettoyage, la normalisation, la deduplication et les transformations vers Silver et Gold.

## 12. Remarque importante

Le scraping depend de la structure HTML des sites. Si un site change son HTML, il faut seulement adapter les selecteurs CSS dans le scraper correspondant. Le reste du pipeline reste identique car le format JSON final ne change pas.
