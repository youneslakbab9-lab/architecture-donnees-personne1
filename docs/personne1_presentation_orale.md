# Petite explication pour la presentation orale - Personne 1

Dans ce projet, mon role est de m'occuper de la collecte et de l'ingestion des articles de presse. J'ai developpe des scrapers Python avec Requests et BeautifulSoup pour recuperer automatiquement des articles depuis des sources marocaines et internationales, comme Hespress et BBC News.

Chaque article est transforme en un objet JSON standard contenant le titre, l'auteur, la date de publication, la categorie, le contenu, la source et l'URL. Ce format commun permet aux autres membres du groupe de traiter les donnees sans se preoccuper de la structure HTML de chaque site.

J'ai aussi prepare deux modes d'ingestion. Le premier est le mode batch : un script lance les scrapers et sauvegarde les articles bruts dans le dossier data_lake/bronze. Le deuxieme est le mode streaming : chaque article peut etre envoye comme evenement JSON vers un topic Kafka. Si Kafka n'est pas disponible, le systeme garde une version simple en sauvegardant localement les evenements JSONL.

Ma partie alimente donc la couche Bronze du Data Lake avec des donnees brutes. Ensuite, la Personne 2 peut nettoyer et transformer ces donnees dans les couches Silver et Gold, puis la Personne 3 peut les utiliser pour l'analyse et les dashboards.
