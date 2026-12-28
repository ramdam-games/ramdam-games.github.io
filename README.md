# Ramdam Games

Le site du studio, une page par jeu et le journal de développement de chacun. Il est en une seule langue, l'anglais.

Le site publié est le dossier `docs/`, généré par `tools/build.py` à partir de `content/`.

- `content/games.json` : textes, images et fiches des jeux. `search_title` et `search_text` sont le titre et le résumé que montrent les moteurs de recherche, les assistants et l'aperçu d'un lien.
- `content/journal/<jeu>.json` : notes de version. Le workflow `Journal` les remplit tout seul toutes les deux heures à partir des commits des dépôts des jeux (`feat` donne une nouveauté, `fix` une correction, `perf`, `style`, `ui` et `ux` une amélioration, le reste compte comme technique, et les lignes sur l'histoire du jeu sont laissées de côté pour ne pas raconter la fin). Une version marquée `"edited": true` a été écrite à la main pour les joueurs et n'est plus touchée. Les autres gardent les phrases des commits et ne paraissent que dans le journal. L'accueil et la page du jeu attendent qu'elles soient réécrites.
- `content/playable/<jeu>.txt` : le numéro de la version jouée dans le navigateur, écrit par le workflow `Journal` à chaque tag et montré sur la page du jeu.
- `content/privacy/<jeu>.html` : politique de confidentialité, publiée à l'adresse `/jeux/<jeu>/privacy.html`. Le jeu, AdMob et les boutiques y renvoient, donc cette adresse ne change plus. C'est la seule page qui garde aussi un texte français, sous l'anglais, pour les joueurs français de l'appli.
- `content/licences/<jeu>.html` : les logiciels et les polices libres du jeu, avec leurs licences, à côté de la politique de confidentialité. Celles de Floriver s'écrivent depuis le dépôt du jeu, avec `godot --headless --path . -s tools/licences.gd -- <ce site>/content/licences/floriver.html`. Cet outil y met encore une phrase en français, à enlever.
- `docs/app-ads.txt` : la ligne qu'AdMob vérifie avant de payer les publicités de Floriver.
- `docs/robots.txt` : les moteurs de recherche, les aperçus de liens et les assistants qui répondent aux gens passent, pour qu'ils puissent conseiller les jeux. Les robots qui ramassent des pages pour entraîner des modèles sont priés de rester dehors. GitHub Pages ne peut que le demander, un vrai refus demande un nom de domaine derrière Cloudflare.
- `docs/sitemap.xml` : la liste des pages, écrite par `tools/build.py`. La page d'un jeu porte aussi une fiche que les moteurs de recherche et les assistants savent lire, avec le vocabulaire de schema.org.
- `docs/jeux/`, `docs/en/`, `docs/bloomstead/` et `docs/bloomstead-privacy/` : les anciennes adresses du site, écrites par `build_moved()` dans `tools/build.py`. Elles renvoient vers les pages de `docs/games/`. Seuls `privacy.html`, `licences.html` et `jouer/` vivent encore dans `docs/jeux/floriver/`.
- `docs/jeux/floriver/jouer/` : la version web de Floriver. Chaque tag du jeu la laisse sur la branche `web` de son dépôt, et le workflow `Journal` la reprend ici telle quelle. La clé `play` de `games.json` affiche le bouton qui y mène.
- `tools/prep_media.py` : copie et compresse les captures depuis les projets des jeux. Celles de Floriver se refont d'abord dans le dépôt du jeu, avec `python tools/render_shots.py site build/site_en --lang en` pour ce que le site montre, puis `python tools/render_shots.py site build/site --lang fr` et `godot --path . tools/site_islands.tscn -- build/site` pour les îles.
- `docs/assets/video/floriver_en.mp4` : la bande-annonce de Floriver, tournée dans le dépôt du jeu avec `python tools/trailer.py tour --shape wide --lang en`, puis réduite en 1280 par 720. Les clés `trailer`, `trailer_poster` et `trailer_credit` de `games.json` l'affichent. Les captures montrées sont dans `docs/assets/img/floriver/en/`. `floriver.mp4` et les captures rangées un dossier plus haut sont les mêmes en français, gardées mais plus montrées.
- `docs/assets/img/fourriere/en/` : les captures de Who Let the Zoo Out, où le jeu est en anglais. Ce sont dix de celles préparées pour sa page Steam (les quatre autres montrent la pêche, les toboggans et les tartes, dont la page ne parle pas). La carte de l'accueil en vient aussi, `accueil.jpg` (Bernard sur la mairie). La fonction `fourriere_steam()` de `tools/prep_media.py` refait le tout, sans lancer le reste.
- `docs/assets/img/fourriere/logo.webp` : l'enseigne de l'écran titre de Who Let the Zoo Out, montrée à la place du titre sur l'accueil et la page du jeu. La fonction `fourriere_logo()` la refait depuis le projet du jeu.
- `tools/og_cards.py` : les images d'aperçu des liens. Il lui faut le serveur local et Edge. Des noms après la commande ne refont que ces images, par exemple `home`.

En local :

```
python tools/sync_journal.py
python tools/build.py
python -m http.server 8765 --directory docs
```
