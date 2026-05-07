# Dictionnaire de données - Partie Personne 2

## 1. Fichier Bronze : articles_raw.json

| Champ | Description | Exemple |
|---|---|---|
| titre | Titre brut de l'article | Le Maroc annonce un programme |
| auteur | Auteur ou rédaction | Rédaction |
| date_publication | Date brute fournie par le site | 2026-05-01 10:30:00 |
| categorie | Catégorie brute | Economie |
| contenu | Contenu brut, parfois avec HTML | `<p>Texte...</p>` |
| source | Nom du média | Hespress |
| url | URL de l'article | https://example.com/article |

## 2. Fichier Silver : articles_clean.csv

| Champ | Description |
|---|---|
| article_id | Identifiant simple généré par le script |
| titre | Titre nettoyé |
| auteur | Auteur nettoyé |
| date_publication | Date standardisée au format YYYY-MM-DD HH:MM:SS |
| categorie | Catégorie normalisée |
| contenu | Contenu nettoyé sans HTML |
| source | Source nettoyée |
| url | URL de l'article |
| date_jour | Date au format YYYY-MM-DD |
| langue | Langue détectée, ex: fr, en, ar, unknown |
| longueur_contenu | Nombre de caractères du contenu |

## 3. Fichiers Gold

### articles_gold.csv

Version analytique des articles propres avec colonnes de temps : année, mois, jour.

### articles_par_jour.csv

| Champ | Description |
|---|---|
| date_jour | Date |
| nombre_articles | Nombre d'articles publiés ce jour-là |

### articles_par_source.csv

| Champ | Description |
|---|---|
| source | Média source |
| nombre_articles | Nombre d'articles par média |

### articles_par_categorie.csv

| Champ | Description |
|---|---|
| categorie | Catégorie de l'article |
| nombre_articles | Nombre d'articles par catégorie |

### top_mots_cles.csv

| Champ | Description |
|---|---|
| mot_cle | Mot-clé détecté dans les titres et contenus |
| frequence | Nombre d'apparitions |

### tendances_actualite.csv

| Champ | Description |
|---|---|
| date_jour | Date |
| mot_cle | Mot-clé fréquent ce jour-là |
| frequence | Nombre d'apparitions du mot-clé pendant la journée |
