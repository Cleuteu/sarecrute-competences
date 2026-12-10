#!/usr/bin/env python3
"""Épingle body() de routines/scripts/cliniques_a_contacter.py (10/12/2026).

Cas réel : le post n°2892 (Clinique vétérinaire Pointe de Saire) est parti dans un lot sans mail
d'intro, son « contenu » vide dans le dossier de la routine. body() coupait le Contenu complet sur
les mots « Post commenté » ; or la ligne que scrape-veto pose en tête de chaque section de
commentaire les cite déjà (« 💬 COMMENTAIRE de X sous le post de Y — ce qui suit « Post commenté »
n'est pas de X. »). La coupe tombait dans cette ligne : le commentaire disparaissait, et avec lui
toutes les sections plus anciennes, dont l'annonce de la clinique. Le 10/12/2026, 354 des 468 posts
« Clinique cherche vétérinaire » qui contiennent un commentaire n'avaient plus un mot de texte
propre : score, mails et téléphones calculés sans lui.

body() coupe désormais section par section sur le délimiteur « ━━━ Post commenté », et retire la
ligne 💬 (écrite par le scrape, elle nomme l'auteur du post commenté : « sous le post de
Vétérinaire mixte 3 ans » valait un bonus « clinique de campagne »).

Le script fait tout au chargement (lecture Airtable), on n'en extrait donc que body() et ses
constantes, par l'AST : aucun appel réseau.

    python3 tests/cliniques_corps_commentaire.test.py
"""
import ast
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, os.pardir, "routines", "scripts", "cliniques_a_contacter.py")

src = open(SCRIPT, encoding="utf-8").read()
tree = ast.parse(src)
garder = {"body", "SECTION_RX", "TIERS", "COMMENT_MARK", "MAIL_RX", "TEL_RX"}
noeuds = [n for n in tree.body
          if (isinstance(n, ast.FunctionDef) and n.name in garder)
          or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in garder for t in n.targets))]
g = {"re": re}
exec(compile(ast.Module(body=noeuds, type_ignores=[]), SCRIPT, "exec"), g)
body, MAIL_RX, TEL_RX = g["body"], g["MAIL_RX"], g["TEL_RX"]

ok = fail = 0


def check(label, got, want):
    global ok, fail
    if got == want:
        ok += 1
        print("  ok    %s" % label)
    else:
        fail += 1
        print("  ÉCHEC %s\n        attendu : %r\n        obtenu  : %r" % (label, want, got))


SEP = "\n\n──────────\n\n"
ENTETE_COM = "💬 COMMENTAIRE de Clinique du Val sous le post de Vétérinaire mixte 3 ans — ce qui suit « Post commenté » n'est pas de Clinique du Val.\n"
COMMENTAIRE = ("[2026-12-07] https://www.facebook.com/groups/1/posts/2/ · We need you\n" + ENTETE_COM +
               "Bonjour ! Nous sommes une clinique canine dans le Cotentin, contactez-nous en MP.\n\n"
               "━━━ Post commenté — Vétérinaire mixte 3 ans (2026-12-06) ━━━\n"
               "Je cherche un CDI en mixte, écrivez-moi à candidate.veto@gmail.com ou au 06 11 22 33 44.")
ANNONCE = ("[2026-11-28] https://www.facebook.com/groups/1/posts/3/ · We need you\n"
           "La Clinique du Val recherche un vétérinaire canin en CDI. Contact : recrutement@cliniqueduval.fr, 02 33 44 55 66.")


print("Commentaire seul")
t = body({"Contenu complet": COMMENTAIRE})
check("le texte du commentaire reste", "Nous sommes une clinique canine" in t, True)
check("le post du tiers part", "Je cherche un CDI" in t, False)
check("la ligne 💬 part (elle nomme le tiers)", "💬" in t or "mixte" in t, False)
check("l'en-tête daté reste", t.startswith("[2026-12-07]"), True)
check("ni mail ni téléphone du tiers", (MAIL_RX.findall(t), TEL_RX.findall(t)), ([], []))

print("Commentaire récent au-dessus de l'annonce de la clinique (cas du n°2892)")
t = body({"Contenu complet": COMMENTAIRE + SEP + ANNONCE})
check("l'annonce plus ancienne reste", "recherche un vétérinaire canin en CDI" in t, True)
check("mail de la clinique lu, pas celui du tiers", MAIL_RX.findall(t), ["recrutement@cliniqueduval.fr"])
check("téléphone de la clinique lu, pas celui du tiers", TEL_RX.findall(t), ["02 33 44 55 66"])
check("les deux dates de section restent (republications)",
      re.findall(r"^\[(\d{4}-\d{2}-\d{2})\]", t, re.M), ["2026-12-07", "2026-11-28"])

print("Annonce au-dessus d'un commentaire puis d'une autre annonce")
t = body({"Contenu complet": ANNONCE + SEP + COMMENTAIRE + SEP + ANNONCE.replace("2026-11-28", "2026-10-01")})
check("trois sections, trois dates", re.findall(r"^\[(\d{4}-\d{2}-\d{2})\]", t, re.M),
      ["2026-11-28", "2026-12-07", "2026-10-01"])
check("le tiers n'apparaît nulle part", "Je cherche un CDI" in t, False)

print("Post sans commentaire")
check("rendu tel quel", body({"Contenu complet": ANNONCE}), ANNONCE)
check("Contenu complet vide", body({}), "")
check("Contenu complet à None", body({"Contenu complet": None}), "")

print("\n%d ok, %d échec(s)" % (ok, fail))
sys.exit(1 if fail else 0)
