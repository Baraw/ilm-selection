# Export facultatif depuis Notion

Définir NOTION_TOKEN et NOTION_DATA_SOURCE_ID dans le processus local, puis lancer python tools/notion_export.py depuis la racine sur une copie de travail. Le script remplace data/resources.json et data/data.js. Contrôler les identifiants des fiches, les icônes et les pages statiques avant toute publication. Lancer ensuite python tools/build_pages.py pour régénérer data.js, les fiches r/ et les collections. Ajouter --check pour contrôler sans écrire. Aucune page n’est supprimée : celles qui n’ont plus de fiche sont signalées.
