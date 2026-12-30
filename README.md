# ILM Sélection

Annuaire statique de ressources islamiques. Cette édition comprend 67 fiches et les données de recherche dans data/resources.json et data/data.js.

## Lancer en local

Cloner le dépôt dans un dossier nommé selection, puis exécuter depuis son dossier parent :

    python -m http.server 8080 --bind 127.0.0.1

Ouvrir http://127.0.0.1:8080/selection/ dans le navigateur. Les chemins de la PWA utilisent /selection/. Certaines ressources graphiques et bibliothèques nécessitent un accès réseau. Les liens canoniques ciblent ilm.re.

## Données

Le site fonctionne avec les fichiers fournis. Le connecteur Notion est facultatif. Voir tools/README_AUTOMATION.md avant un nouvel export. Après toute modification de data/resources.json, lancer python tools/build_pages.py : il régénère data/data.js, les fiches r/ et les collections.

Les conditions de réutilisation des contenus et icônes tiers doivent être vérifiées individuellement. Les licences du projet restent à choisir.
