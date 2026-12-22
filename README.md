# Ramdam Games

Le site du studio : une page par jeu et le journal de développement de chacun.

Le site publié est le dossier `docs/`, généré par `tools/build.py` à partir de `content/`.

- `content/games.json` : textes, images et fiches des jeux.
- `content/journal/<jeu>.json` : notes de version. Le workflow `Journal` les remplit tout seul toutes les deux heures à partir des commits des dépôts des jeux (`feat` donne une nouveauté, `fix` une correction, `perf`, `style`, `ui` et `ux` une amélioration, le reste compte comme technique). Une version marquée `"edited": true` a été réécrite à la main et n'est plus touchée.
- `content/playable/<jeu>.txt` : le numéro de la version jouée dans le navigateur, écrit par le workflow `Journal` à chaque tag et montré sur la page du jeu.
- `content/privacy/<jeu>.html` : politique de confidentialité, publiée à l'adresse `/jeux/<jeu>/privacy.html`. Le jeu, AdMob et les boutiques y renvoient, donc cette adresse ne change plus.
- `docs/app-ads.txt` : la ligne qu'AdMob vérifie avant de payer les publicités de Floriver.
- `docs/bloomstead/` et `docs/bloomstead-privacy/` : les anciennes adresses de Floriver, qui renvoient vers sa page.
- `docs/jeux/floriver/jouer/` : la version web de Floriver. Chaque tag du jeu la laisse sur la branche `web` de son dépôt, et le workflow `Journal` la reprend ici telle quelle. La clé `play` de `games.json` affiche le bouton qui y mène.
- `tools/prep_media.py` : copie et compresse les captures depuis les projets des jeux. Celles de Floriver se refont d'abord dans le dépôt du jeu, avec `python tools/render_shots.py site build/site --lang fr` puis `godot --path . -s tools/site_islands.gd -- build/site`.
- `tools/og_cards.py` : les images d'aperçu des liens. Il lui faut le serveur local et Edge.

En local :

```
python tools/sync_journal.py
python tools/build.py
python -m http.server 8765 --directory docs
```
