# Tests

Ces tests ne sont **pas** embarqués dans les plugins (ils vivent hors de `plugins/`, donc rien
n'est installé chez les recruteurs). Ils épinglent des bugs qui ont tous été **silencieux** — ils
ne provoquaient aucune erreur, juste des données fausses en base ou dans une publication.

```bash
node tests/troncature.test.mjs                      # aucune dépendance
python3 tests/fusion_commentaires.test.py           # aucune dépendance
npm i --no-save jsdom@22 && node tests/attribution_commentaires.test.js
node tests/expansion_clic.test.js                   # jsdom aussi
node tests/queue_et_libelles.test.js                # jsdom aussi
python3 tests/revision_svs.test.py                  # aucune dépendance
python3 tests/maj_candidats_perimetre.test.py      # aucune dépendance
python3 tests/cliniques_corps_commentaire.test.py  # aucune dépendance
python3 tests/temavet_cvtheque.test.py             # aucune dépendance
node tests/temavet_incremental.test.js             # jsdom aussi
node tests/liens_markdown.test.mjs                  # aucune dépendance
python3 tools/manifests.py --check                  # les MANIFEST des compétences distantes sont à jour
python3 tests/compte_rendu_commun.test.py           # aucune dépendance
python3 tests/stubs_distants.test.py                # aucune dépendance
bash tests/images_sh.test.sh                        # aucune dépendance (Git Bash sous Windows)
```

**`images_sh.test.sh`** — le script qui prépare les visuels de `creer-brouillons-facebook`
(0.4.0, 01/11/2026). Trois bugs silencieux à la fois : la 0.3.0 cherchait le Drive par
`/[a-z]/"Drive partagés"`, motif que Git Bash n'énumère pas (rien trouvé sur aucun poste Windows,
repli sur un `python3` absent) ; `file_upload` refuse tout fichier hors du dossier de travail de la
session, d'où la copie dans `.sarecrute-images/` ; un `.jfif` part en `application/octet-stream`,
que Facebook refuse. Le test monte un faux Drive sous un `HOME` temporaire, simule une tâche Cowork
locale, d'avant le passage au cloud du 06/10/2026 (`SARECRUTE_USER_DATA` à la place de
`/mnt/user-data` : Drive connecté rendu tel quel, visuel décodé
écrit dans un dossier connecté hors Drive et jamais dans la sandbox) et vérifie que le script reste
en LF une fois cloné sous Windows (`.gitattributes`).

**`compte_rendu_commun.test.py`** — la doctrine « compte rendu à deux niveaux + mail d'incident »
(`references/compte-rendu.md`) est copiée dans les cinq compétences recruteur, faute de dossier
commun téléchargeable par les stubs. Une copie qui dérive donne une consigne différente selon la
compétence lancée, sans rien de visible. Le test exige cinq copies identiques et la présence des
invariants (adresse d'Alex, préfixe d'objet du mail, les trois blocs, le mot-clé `debug`).

**`stubs_distants.test.py`** — depuis la 0.14.0 recruteur / 0.18.0 admin (11/09/2026) les huit stubs téléchargent
leur corps par `git clone` de `stable` (proxy GitHub dédié de la sandbox Cowork — le seul chemin resté
ouvert quand le proxy de sortie a coupé `raw`, npm et PyPI chez toutes les recruteuses) puis par `raw`
en deuxième essai. Le test exige le même bloc dans les huit stubs, chacun sous son propre nom de
compétence, avec les deux chemins et l'arrêt net sans repli sur une copie locale.

**`tools/manifests.py --check`** — depuis le 02/09/2026 les stubs téléchargent les compétences
fichier par fichier depuis `raw.githubusercontent.com`, guidés par un `MANIFEST` par compétence
(voir README). Un fichier ajouté à `remote-skills/<compétence>/` sans régénérer le manifest n'arrive
jamais chez l'utilisateur, et une version montée dans `PROMPT.md` sans régénération fait échouer
le contrôle de cohérence du stub — dans les deux cas sans rien de visible côté dépôt. Le check
échoue tant que `python3 tools/manifests.py` n'a pas été relancé.

(jsdom 22 et non la dernière : les versions récentes ne se chargent pas en CommonJS sous Node 20.)

## Ce que chacun protège

**`fusion_commentaires.test.py`** — un commentaire fusionnait « entre lui-même » par personne mais
jamais avec le **post** de cette personne : Sabine Marcillaud avait 3 enregistrements pour 1 seule
offre (son annonce + deux relances posées sous des posts de candidates). Le test épingle les quatre
pièges du nouveau régime : la cible de fusion est le **post** et pas le dernier commentaire, un
commentaire **comble** les champs vides de l'annonce sans écraser les siens, la section commentée
reste identifiable (`💬 COMMENTAIRE de X sous le post de Y`), et sa signature ignore ce marqueur —
sinon chaque re-scrape d'un commentaire d'avant le 20/08/2026 empilerait une section en double.

**`expansion_clic.test.js`** — `b.click()` nu ne déplie pas certains « En voir plus » de
commentaires : ces boutons React de Facebook n'ont aucun handler sur le click DOM, ils écoutent la
séquence pointer. Le 1er septembre 2026, deux commentaires de « We need you » sont restés tronqués
après une quinzaine de cycles `__expandCommentText()` + `__merge()` — `__exportBlocked()` bloquait
l'export **sans moyen de le lever**, et rien ne l'expliquait (le bouton était trouvé, le clic bien
émis). Le test rejoue un bouton qui n'écoute que `pointerdown`, exige que les trois expanders
passent par `__realClick`, vérifie que le click classique marche toujours, et interdit le retour
d'un `b.click()` nu dans la source.

**`queue_et_libelles.test.js`** — deux défauts du scrape du 28/10/2026 (0.16.5). D'abord trois
« En voir plus » de commentaires que `__expandCommentText()` ne cliquait pas : leur `innerText` était
exactement « En voir plus », mais leur `textContent` ne passait pas le test strict, et
`__exportBlocked()` bloquait sans remède. Le test rejoue un bouton au `textContent` pollué de texte
caché et un bouton pris dans un `<a>` sans `href`, exige qu'ils soient cliqués, et qu'un lien qui
navigue, « Voir plus de commentaires » et « Voir plus de réponses » ne le soient jamais. Ensuite
`__tailKnown(3, borne)`, bloqué par un post blacklisté (donc absent de la base) en bas de la queue :
le test épingle la règle « 3 connus parmi les 4 derniers », et vérifie que les republications du jour
ne comptent toujours pas.

**`maj_candidats_perimetre.test.py`** — le périmètre des candidats publiés sur le site (maj-candidats
0.3.0, 20/11/2026). Jusqu'à la 0.2.0, une expression régulière cherchait « a trouvé » autour des dates
des notes : elle a lu « relance pour savoir si elle a trouvé un poste » comme une réponse et retiré du
site une candidate qui cherchait toujours, sans que rien ne le signale hors du compte rendu Telegram.
Règle d'Alex : le texte des notes ne sert qu'à dater le dernier contact (relances sans réponse
écartées), le champ « Statut Recherche » décide. Le test vérifie sur une base simulée qu'une question,
une phrase sur une clinique ou même un « j'ai trouvé » écrit par le candidat ne le sortent pas tant
que son statut reste « En recherche active », et que les relances ne rajeunissent pas le contact.

**`cliniques_corps_commentaire.test.py`** — `body()` de `routines/scripts/cliniques_a_contacter.py`
(10/12/2026). Elle coupait le Contenu complet sur les mots « Post commenté », que la ligne
« 💬 COMMENTAIRE … ce qui suit « Post commenté » n'est pas de X » de scrape-veto cite déjà : le
commentaire et toutes les sections plus anciennes disparaissaient (354 posts clinique sur 468 sans un
mot de texte propre ; le n°2892 parti dans un lot avec un `contenu` vide). Le test extrait `body()` par
l'AST (le script lit Airtable dès le chargement) et vérifie, section par section, que le commentaire et
l'annonce restent, que le post du tiers, ses mails et téléphones et la ligne 💬 partent, et que chaque
date de section reste lisible pour le compte des republications.

**`revision_svs.test.py`** — une annonce SVS modifiée au-delà des 80 premiers caractères, à date
inchangée (5537 Am Sonnenberg, 5521 Herkules le 28/10/2026), était « ignorée (déjà en base) » par
`airtable_push.py`. Le test fait tourner `main()` contre une base simulée : la révision remplace
l'ancienne section au lieu de s'empiler, les scalaires suivent, une annonce inchangée reste ignorée,
une republication à une autre date s'empile comme avant. Côté Facebook rien ne bouge : un post
re-capté plus long reste ignoré, et deux commentaires de la même personne sous le même post, le même
jour (même lien), ne se remplacent pas.

**`temavet_cvtheque.test.py`** — la CV-thèque TÉMAVet (0.17.0), sur une fiche synthétique qui reprend
la structure réelle de la page. Lecture : contact lu même sans nom, numéro répété dédoublonné,
interface (bouton, fenêtre de contact) hors du texte, section vide sans titre. Nom tout en capitales
remis en casse — sinon `auteur_key` est vide et le profil ne fusionne jamais. Zones : région
développée, Corse tranchée par le code postal, DOM, hors vocabulaire jamais forcé. Pratiques : les
activités cochées sont des alternatives. Push : un profil revalidé ou modifié REMPLACE sa version
précédente (toutes dates), `Date du post` avance, les champs jugés restent, le post Facebook de la même
personne n'est pas touché.
Lecture incrémentale (0.17.1) : une fiche connue non rechargée compte « inchangée », une fiche
inconnue absente reste « inaccessible », les disparus se lisent sur la liste et non sur les fiches.

**`temavet_incremental.test.js`** — la règle d'arrêt du helper TÉMAVet (0.17.1), contre un serveur
simulé : au premier passage tout est lu ; ensuite, le helper s'arrête après trois fiches connues
d'affilée revenues à leur date, lit quand même une fiche inconnue plus bas dans la liste, et repart
de zéro sur un profil connu mis à jour ; la ronde du jour (n° modulo 7) relit une fiche connue au-delà
de l'arrêt. La liste reste lue en entier.

**`troncature.test.mjs`** — `__truncated()` ne regarde que les **posts**. Un commentaire figé sur
« Bonjour,… Voir plus » passait donc l'export sans aucun signal. Le test vérifie que
`__truncatedComments()` le voit, que `__exportBlocked(borne)` bloque dessus, et qu'il ne bloque
**pas** sur un post tronqué hors fenêtre (qui ne sera pas exporté de toute façon).

**`attribution_commentaires.test.js`** — la virtualisation de Facebook est **partielle** : un
commentaire peut rester rendu alors que l'ancre de timestamp de *son* post ne l'est plus.
L'ancienne heuristique remontait alors au plus proche timestamp qui précède, c'est-à-dire celui du
post **voisin** : le même jeu de commentaires se retrouvait recopié sur un post qui ne le portait
pas, fabriquant un faux candidat sous une annonce qui n'était pas la sienne. Le test rejoue ce cas
exact et exige que le commentaire soit **abandonné** (compté dans `__orphanComments`) plutôt que
mal attribué. Il couvre aussi la racine du post, qui pouvait engloutir l'en-tête du voisin et
donner deux posts au même auteur.

Depuis le 23 août 2026 il couvre aussi trois pièges découverts en production :

- **Posts sans `div[role="article"]` ancêtre** (le cas de « WE NEED YOU!!! », dont tout le vivier
  candidat était concerné) : le rattachement doit passer par le containment strict — premier
  ancêtre englobant **exactement une** ancre de post — et **abandonner** dès que l'ancêtre en
  englobe plusieurs, là où l'ancienne heuristique de proximité attribuait au voisin.
- **Timestamps SVG chaînés** `use → svg → use → text` : Facebook a intercalé un maillon, et un
  décodage limité à un seul niveau ne datait plus les posts — donc ne les captait plus du tout.
- **`__purgeStubs`** : un doublon tronqué non dépliable ne doit plus bloquer `__exportBlocked`,
  sans pour autant masquer une vraie troncature.

Plus le texte **intégral** d'un commentaire : `__commentFull` joint tous ses paragraphes, là où la
lecture du seul premier `div[dir="auto"]` amputait silencieusement les candidatures — sans même
déclencher `__truncatedComments`, puisque le fragment retenu ne finit pas par « Voir plus ».

⚠️ Le fixture portait un `href="/x?__cft__=1"` qui ne passe pas `__isTsAnchor` (lequel exige
`?__cft__`, `/posts/` ou `story_fbid=`) : **aucune** ancre n'était captée et le fichier plantait
avant la fin. Corrigé le 23 août 2026 — si ce test se met à échouer en bloc, vérifier d'abord que
le fixture reflète toujours la forme réelle des ancres.

Lancés contre la version d'avant le 10 août 2026, les deux premiers échouent respectivement sur 1
et 6 cas ; contre celle d'avant le 23 août 2026, `attribution_commentaires` échoue sur 7 cas.

**`liens_markdown.test.mjs`** — le convertisseur Markdown → HTML de `creer-brouillons-facebook`
ne prévoyait rien pour `[texte](url)`. Deux annonces sur cinq écrivant l'adresse de contact en
`[sarah.vet@sarecrute.com](mailto:sarah.vet@sarecrute.com)`, le brouillon Facebook affichait les
crochets et le `mailto:` en clair. Rien ne le signalait : le brouillon se crée, le contrôle
`dup`/`img` passe, le gras est là. Le test lit les fonctions **dans le PROMPT.md** (corps distant, `remote-skills/`) et vérifie les
liens `mailto:`/`tel:` et http, le gras dans un libellé de lien, l'échappement du `&` d'une URL
(`link` doit tourner avant `esc`), la **cohérence `mdToHtml` / `mdToText`** — dont dépend le
contrôle de longueur `attendu` vs `obtenu` du run — et la non-régression du gras, des titres, de
l'indentation et des crochets isolés.
