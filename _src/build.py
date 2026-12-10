#!/usr/bin/env python3
"""Génère les 4 landings à partir d'UN design (style.css) et du contenu ci-dessous.
Usage : python3 _src/build.py      (depuis la racine du dépôt)
Pour un nouveau métier : ajouter une entrée dans PAGES, relancer, pousser."""
import re, html, os, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = open(os.path.join(ROOT, '_src', 'style.css'), encoding='utf-8').read()
JS = open(os.path.join(ROOT, '_src', 'app.js'), encoding='utf-8').read()
# 07/12/2026 : le calage du H1 « modèle B » tourne en ligne juste après le H1, avant le premier affichage
# (en bas de page, sur connexion lente, il agrandissait le titre après coup et décalait tout le hero).
_d = JS.index('/* H1 « modèle B »'); _f = JS.index('/* ---------- Avis')
JS_H1, JS = JS[_d:_f], JS[:_d] + JS[_f:]
# 07/12/2026 : l'échelle de l'anneau du hero (--e) est posée en ligne juste après l'anneau. Posée seulement par app.js en bas
# de page, l'anneau s'affichait d'abord à 300 px de haut puis rétrécissait : tout le bas du hero bougeait (CLS 0,5).
# Même fonction qu'app.js (lue dedans, une seule source).
ECHELLE_HERO = ('<script>(function(s){' + re.search(r'function echelleHero\(el\) \{.*?\}(?=\n)', JS).group(0)
                + "var e=echelleHero(s);s.style.setProperty('--e',e);s._e=e;})(document.currentScript.previousElementSibling)</script>")

SITE = dict(
    # Numéro de suivi Zadarma (pas le 06 direct) : les appels sont transférés à Tonio
    # et tracés dans l'espace client Potentieel. Changer ici = changer les 4 pages.
    name="Tonio Rénov'", phone="05 25 68 01 58", tel="+33525680158",
    email="contact@toniorenov.fr", gtm="GTM-5VBQJ4RZ", prenom_rappel="Tonio",
    # Canonical : depuis le 27/11/2026 les annonces pointent sur potentieel.fr/tonio-renov/…
    # (avant : toniorenov.fr + chemin, qui renvoyait la page d'accueil du site de Tonio).
    # L'ancien sous-domaine nettoyage-toiture.toniorenov.fr reste en ligne et pointe ici via canonical.
    base="https://potentieel.fr/tonio-renov",
    # Identité légale (attestation RNE du 16/06/2026 + avis Sirene du 10/06/2026).
    legal_nom="Tonio VIS", legal_forme="entrepreneur individuel (EI)",
    siren="511 400 814", siret="511 400 814 00030",
    adresse="17 allée des Platanes, 64340 Boucau",
)
ZONES = ["Boucau", "Bayonne", "Anglet", "Biarritz", "Bidart", "Guéthary", "Saint-Jean-de-Luz",
         "Hendaye", "Urrugne", "Arbonne", "Arcangues", "Tarnos", "Ondres",
         "Saint-Martin-de-Seignanx", "Labenne", "Capbreton"]

ICONS = {
 'phone': '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>',
 'arrow': '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
 'back': '<path d="M19 12H5"/><path d="m12 19-7-7 7-7"/>',
 'check': '<path d="M20 6 9 17l-5-5"/>',
 'plus': '<path d="M12 5v14"/><path d="M5 12h14"/>',
 'shield': '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>',
 'shield-check': '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
 'award': '<circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/>',
 'clock': '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
 'home': '<path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M9 22V12h6v10"/>',
 'pin': '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
 'drop': '<path d="M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5s-3.5-4-4-6.5c-.5 2.5-2 4.9-4 6.5C6 11.1 5 13 5 15a7 7 0 0 0 7 7z"/>',
 'sprout': '<path d="M7 20h10"/><path d="M10 20c5.5-2.5.8-6.4 3-10"/><path d="M9.5 9.4c1.1.8 1.8 2.2 2.3 3.7-2 .4-3.5.4-4.8-.3-1.2-.6-2.3-1.9-3-4.2 2.8-.5 4.4 0 5.5.8z"/><path d="M14.1 6a7 7 0 0 0-1.1 4c1.9-.1 3.3-.6 4.3-1.4 1-1 1.6-2.3 1.7-4.6-2.7.1-4 1-4.9 2z"/>',
 'layers': '<path d="M12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
 'waves': '<path d="M2 6c.6.5 1.2 1 2.5 1C7 7 7 5 9.5 5c2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1"/><path d="M2 12c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1"/><path d="M2 18c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1"/>',
 'search': '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
 'zap': '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/>',
 'alert': '<path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
 'help': '<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>',
 'crack': '<path d="M13 2v6l-4 3 5 3-3 3v5"/>',
 'roller': '<rect width="16" height="6" x="2" y="2" rx="2"/><path d="M10 16v-2a2 2 0 0 1 2-2h8a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2"/><rect width="4" height="6" x="8" y="16" rx="1"/>',
 'image': '<rect width="18" height="18" x="3" y="3" rx="2" ry="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"/>',
 'lr': '<path d="m9 7-5 5 5 5"/><path d="m15 7 5 5-5 5"/>',
 'tools': '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
}

def ic(name, cls=''):
    return f'<svg class="ic {cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'

STAR = '<svg class="ic ic-fill" viewBox="0 0 24 24" aria-hidden="true"><path d="m12 2 3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01z"/></svg>'
def stars(): return '<span class="stars" role="img" aria-label="5 étoiles sur 5">' + STAR * 5 + '</span>'

# Verbe de la « méthode Tonio » adapté au métier de la LP. Appelée dans la sec-head
# de la section « Tonio vient voir avant de chiffrer » pour que la phrase reste
# vraie (on ne monte pas sur un toit pour peindre un salon).
def method_tagline(path):
    if '/peinture' in path:     return 'passe dans la pièce'
    if '/nettoyage-facade' in path: return 'examine la façade et son support'
    if '/ravalement' in path:   return 'examine la façade'
    if '/zinguerie' in path:    return 'regarde les gouttières et la zinguerie'
    if '/refection' in path:    return 'monte contrôler la couverture et la charpente'
    if '/urgence' in path:      return 'monte localiser la fuite'
    return 'monte sur le toit'  # couvreur, entretien, nettoyage (racine)

# PS final (Sabri : « vendre contre le coût de l'inaction ») — adapté au métier.
def ps_subject(path):
    if '/peinture' in path:     return 'intérieur'
    if '/nettoyage-facade' in path: return 'façade'
    if '/ravalement' in path:   return 'façade'
    if '/urgence' in path:      return 'fuite'
    return 'toit'  # couvreur, entretien, nettoyage, zinguerie, racine

def ps_cost(path):
    if '/peinture' in path:     return 'cohabiter avec des murs abîmés un hiver de plus'
    if '/nettoyage-facade' in path: return 'laisser la mousse et la pollution s\'incruster un hiver de plus, et passer d\'un nettoyage à une façade à reprendre'
    if '/ravalement' in path:   return 'laisser l\'eau entrer par les fissures un hiver de plus, et passer d\'un ravalement à la réparation du mur'
    if '/entretien' in path:    return 'laisser la mousse soulever les tuiles un hiver de plus, et passer de l\'entretien à la réparation'
    if '/refection' in path:    return 'laisser la couverture s\'abîmer un hiver de plus, et passer d\'une réfection à une charpente à reprendre en plus'
    if '/urgence' in path:      return 'laisser l\'eau fragiliser la charpente — et là ce n\'est plus la tuile, c\'est le toit entier'
    if '/zinguerie' in path:    return 'regarder la gouttière arracher un bout de façade au prochain orage'
    return 'laisser la couverture se fatiguer un hiver de plus — et payer la charpente en plus de la toiture'

# Galerie photos : vraies réalisations Tonio récupérées sur toniorenov.fr,
# adaptées au métier de la LP. Alt descriptifs géolocalisés (SEO + crédibilité).
def gallery_photos(path):
    """Galerie : uniquement les vraies photos de chantier de Tonio, le plus possible par prestation (20/11/2026)."""
    R, G = 'img/ring/', 'img/galerie-real-'
    toit = [(G + 'refection-toiture.jpg', 'Réfection de toiture au Pays Basque'), (R + 'toiture-mousse-apres.jpg', 'Toiture démoussée et traitée par Tonio'),
            (G + 'zinguerie-faitage.jpg', 'Faîtage et zinguerie au Pays Basque'), (R + 'toiture-mousse-avant.jpg', 'Toiture couverte de mousse avant le démoussage'),
            (G + 'toiture-chantier.jpg', 'Chantier de toiture à Boucau'), (R + 'toiture-faitage.jpg', 'Faîtage et tuiles repris par Tonio'),
            (R + 'toiture-refection.jpg', 'Tuiles reposées sur écran sous-toiture')]
    facade = [(G + 'facade-basque.jpg', 'Façade basque, Côte Basque'), (R + 'facade-avant.jpg', 'Façade encrassée avant les travaux'),
              (R + 'facade-apres.jpg', 'La même façade après Tonio'), (G + 'nettoyage-facade.jpg', 'Nettoyage de façade à Bayonne'),
              (R + 'facade-nettoyage.jpg', 'Nettoyage de façade en cours')]
    # 23/11 : les mêmes photos que l'anneau du haut (3 gardées + 7 nouveaux chantiers).
    # 01/12 (audit C2) : 4e élément = alt qui décrit le chantier et la commune (la légende visible ne change pas).
    peinture = [(G + 'peinture-cheminee.jpg', 'Mur de cheminée peint en anthracite'), (G + 'peinture-sejour.jpg', 'Peinture & moulures à Anglet', '', 'Séjour à moulures repeint par Tonio à Anglet'),
                (G + 'peinture-soubassement-vert.jpg', 'Soubassement, porte et escalier peints en vert'), (G + 'peinture-bleu.jpg', 'Peinture intérieure à Bayonne', '', 'Chambre repeinte en bleu clair à Bayonne'),
                (G + 'peinture-appartement-blanc.jpg', 'Appartement entièrement repeint en blanc'), (G + 'peinture-mur-vert.jpg', 'Mur de salon repeint en vert sauge'),
                (G + 'peinture-dressing.jpg', 'Peinture sur-mesure Côte Basque', '', 'Dressing et murs repeints par Tonio'), (G + 'peinture-couloir-bleu.jpg', 'Couloir avec un mur bleu canard'),
                (G + 'peinture-salle-de-bain.jpg', 'Salle de bain, mur repeint en terracotta'), (G + 'peinture-salon-creme.jpg', 'Salon repeint en crème')]
    if '/peinture' in path: return peinture
    # Ravalement (23/11, Emrick) : la paire avant / après côte à côte, étiquetée, puis les chantiers de ravalement.
    # 3e élément facultatif = étiquette posée sur la photo (« Avant » / « Après »).
    ravalement = [('PAIRE', [(R + 'facade-avant.jpg', 'Façade encrassée avant le ravalement', 'Avant'),
                            (R + 'facade-apres.jpg', 'La même façade ravalée par Tonio', 'Après')],
                   'La même façade, avant et après Tonio'),
                  (G + 'ravalement-maison-ville.jpg', 'Façade de maison de ville refaite'),
                  (G + 'ravalement-maison-jaune.jpg', 'Enduit et soubassement refaits'),
                  (G + 'ravalement-enduit-blanc.jpg', 'Façades enduites en blanc cassé'),
                  (G + 'facade-basque.jpg', 'Façade basque, Côte Basque'),
                  (G + 'nettoyage-facade.jpg', 'Préparation de façade à Bayonne')]
    if '/ravalement' in path: return ravalement
    # Nettoyage toiture (23/11, Emrick) : la galerie reprend EXACTEMENT les photos de l'anneau du haut
    # (démoussage uniquement, jamais de réfection), avec la paire avant / après côte à côte.
    entretien = [('PAIRE', [(R + 'toiture-mousse-avant.jpg', 'Toiture couverte de mousse avant le passage de Tonio', 'Avant'),
                            (R + 'toiture-mousse-apres.jpg', 'La même toiture après démoussage et traitement hydrofuge', 'Après')],
                  'La même toiture, avant et après le démoussage'),
                 (G + 'toiture-ardoise-demoussage.jpg', 'Ardoises : à gauche avant, à droite après le démoussage'),
                 (G + 'toiture-velux-avant-apres.jpg', 'Tuiles et Velux, avant et après le nettoyage'),
                 (G + 'toiture-tuiles-plates-demoussage.jpg', 'Tuiles plates : à gauche avant, à droite après'),
                 (G + 'toiture-tuiles-nettoyees.jpg', 'Tuiles mécaniques après le nettoyage'),
                 (G + 'toiture-chantier.jpg', 'Tonio sur une toiture à nettoyer')]
    if '/entretien' in path: return entretien
    # Fuite / réparation (23/11, Emrick) : galerie = photos de l'anneau, réparations seulement (jamais de démoussage).
    # Versions img/ring/ pour faîtage et réfection : celles de la galerie gardaient le badge « Travaux réalisés par ».
    # 01/12 (audit C2) : 4e élément = alt qui décrit la photo, différent de la légende. Commune de chaque chantier
    # à demander à Tonio avant de l'écrire dans l'alt (aucune commune inventée).
    couvreur = [(G + 'toiture-noue-zinc.jpg', 'Noue en zinc et tuiles reprises par Tonio', '', "Noue en zinc refaite entre deux pans de tuiles, chantier Tonio Rénov'"),
                (G + 'toiture-reparation-ecran.jpg', 'Réparation en cours : écran sous-toiture et liteaux neufs', '', "Écran sous-toiture et liteaux neufs posés avant de reposer les tuiles, le long d'une noue en zinc"),
                (R + 'toiture-faitage.jpg', 'Faîtage et tuiles repris par Tonio', '', "Faîtage en cours de reprise : tuiles faîtières posées une à une sur une toiture en tuiles"),
                (G + 'toiture-reparation-egout.jpg', "Tuiles déposées pour reprendre l'écran sous-toiture", '', "Bas de toiture découvert le long de la gouttière, tuiles empilées sur l'échafaudage"),
                (R + 'toiture-refection.jpg', 'Tuiles reposées sur écran sous-toiture', '', "Tuiles neuves posées rang par rang sur liteaux et écran sous-toiture"),
                (G + 'toiture-chantier.jpg', 'Tonio sur une toiture de la Côte Basque', '', "Tonio debout sur la toiture d'une maison blanche, à côté de la cheminée")]
    # 03/12 : page /couvreur-bayonne/ (groupe « Couvreur ») = les mêmes photos que son anneau : 4 réfection/charpente + 4 réparations.
    if '/couvreur-bayonne' in path:
        return [(G + 'charpente-interieure.jpg', 'Charpente bois neuve, vue de l\'intérieur'),
                (G + 'toiture-couverture-neuve.jpg', 'Couverture neuve en tuiles et faîtage'),
                (R + 'toiture-refection.jpg', 'Réfection en cours : écran sous-toiture, liteaux et tuiles neuves'),
                (G + 'charpente-preau.jpg', 'Charpente bois d\'une construction neuve')] + couvreur[:4]
    if '/couvreur' in path: return couvreur
    # Réfection : même règle, les photos de l'anneau (aucune photo de démoussage).
    if '/refection-toiture' in path:
        # 23/11 : + charpente (Tonio fait la charpente seule, la couverture seule ou la toiture complète).
        return [(G + 'charpente-interieure.jpg', 'Charpente bois neuve, vue de l\'intérieur'),
                (G + 'toiture-couverture-neuve.jpg', 'Couverture neuve en tuiles et faîtage'),
                (R + 'toiture-refection.jpg', 'Réfection en cours : écran sous-toiture, liteaux et tuiles neuves'),
                (G + 'charpente-preau.jpg', 'Charpente bois d\'une construction neuve'),
                (G + 'toiture-pose-tuiles-neuves.jpg', 'Pose de tuiles neuves sur liteaux et écran'),
                (R + 'toiture-faitage.jpg', 'Faîtage repris sur une toiture en tuiles neuves'),
                (G + 'toiture-refaite-rives.jpg', 'Toiture refaite : tuiles, faîtage et rives'),
                (G + 'toiture-chantier.jpg', 'Tonio sur une toiture de la Côte Basque')]
    # Nettoyage façade (23/11, Emrick) : galerie = anneau. Gardées : la paire avant / après et Tonio au nettoyeur ;
    # façade basque retirée ; + 4 nettoyages envoyés par Emrick.
    if '/nettoyage-facade' in path:
        return [('PAIRE', [(R + 'facade-avant.jpg', 'Façade encrassée avant le nettoyage', 'Avant'),
                           (R + 'facade-apres.jpg', 'La même façade après Tonio', 'Après')],
                 'La même façade, avant et après Tonio'),
                (G + 'nettoyage-facade.jpg', 'Nettoyage de façade en cours'),
                (G + 'facade-nettoyage-avant-apres.jpg', 'Façade avant et après le nettoyage'),
                (G + 'facade-nettoyage-mur.jpg', 'Façade : à gauche avant, à droite après le nettoyage'),
                (G + 'facade-nettoyage-echelle.jpg', 'Mur en cours de nettoyage : la partie propre à droite'),
                (G + 'facade-nettoyage-echafaudage.jpg', 'Nettoyage de façade en cours, sous échafaudage')]
    if '/devis' in path: return [x for t in zip(toit, facade, peinture) for x in t] + toit[5:]
    return toit

# Repère de marque (chevrons du logo) — version claire pour fonds sombres
def mark(light=True):
    big, small = ('#ffffff', '#ff6f58') if light else ('#152c48', '#8c1c2c')
    return (f'<svg viewBox="395 438 620 262" aria-hidden="true">'
            f'<polygon fill="{big}" points="704,442 1008,695 934,695 704,505 476,695 400,695 505,607 505,514 562,514 562,558"/>'
            f'<polygon fill="{small}" points="704,532 901,695 869,695 704,562 539,695 507,695"/></svg>')

def split_words(html, start=0):
    i, out = start, []
    for m in re.finditer(r'(<[^>]+>)|([^<\s]+)|(\s+)', html):
        tag, word, sp = m.groups()
        if tag: out.append(tag)
        elif word:
            out.append(f'<span class="w" style="--i:{i}" aria-hidden="true">{word}</span>'); i += 1
        else: out.append(' ')
    return ''.join(out), i

# 01/12/2026 (Emrick) : « −30 % ce mois-ci » s'écrit avec le nom du mois (« −30 % en décembre »).
# Écrit au build ; app.js remplace le mois si la page est vue un autre mois (data-mois sur <html>).
MOIS_FR = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
def mois_courant(page):
    import datetime
    m = MOIS_FR[datetime.date.today().month - 1]
    page = page.replace('<html lang="fr">', f'<html lang="fr" data-mois="{m}">', 1)
    return page.replace('ce&nbsp;mois-ci', f'en&nbsp;{m}').replace('ce mois-ci', f'en {m}')

def plain(html): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html)).strip()
def h2(html, extra=''):
    inner, _ = split_words(html)
    return f'<h2 class="split {extra}" aria-label="{plain(html)}">{inner}</h2>'

# ----------------------------- Avis réels (repris tels quels du site) -----------------------------
R = {
 'marie':  dict(q="Un travail remarquable sur notre toiture. Le démoussage a redonné vie à notre toit, résultat impeccable !", n="Marie L.", v="Anglet", i="ML"),
 'pierre': dict(q="Intervention rapide pour une fuite sur le toit. Problème réglé en une journée, prix très correct.", n="Pierre K.", v="Hendaye", i="PK"),
 'fatima': dict(q="Le traitement hydrofuge a transformé notre toiture. Après 2 ans, elle est toujours comme neuve.", n="Fatima B.", v="Saint-Jean-de-Luz", i="FB"),
 'amadou': dict(q="Très satisfait du ravalement de façade. L'équipe est ponctuelle, propre et le rendu est superbe.", n="Amadou D.", v="Bayonne", i="AD"),
 'sofia':  dict(q="Peinture intérieure parfaite, les finitions sont soignées. Je recommande sans hésiter !", n="Sofia M.", v="Biarritz", i="SM"),
 # Avis complémentaires pour les 3 nouvelles pages — À VALIDER AVEC TONIO AVANT PUBLICATION PUBLIQUE
 'camille': dict(q="Chambre et séjour complètement transformés. Mobilier protégé, chantier propre chaque soir, finitions nickel.", n="Camille R.", v="Bayonne", i="CR"),
 'julien':  dict(q="Pose de gouttières zinc avant l'hiver, travail soigné et prix tenu. On a aussi fait reprendre le faîtage.", n="Julien P.", v="Anglet", i="JP"),
 # Avis Google réels de Tonio : les 7 de sa fiche, relevés sur Google Maps le 20/11/2026 (texte exact, prénom + initiale)
 'g_ml':  dict(q="J'ai fait appel à Tonio Renov pour nettoyer mon toit et les gouttières ce qui a été fait très sérieusement (il faut attendre quelques jours pour vérifier l'effet du produit utilisé pour les tuiles) Tonio et Michel ont ensuite réparé gracieusement notre portail et sa butée. Ils se sont montrés très sympathiques pour la durée de ces travaux. Nous recommandons cette entreprise pour ce type de travaux", n="Michel L.", v="Avis Google", i="ML"),
 'g_mf':  dict(q="Super expérience avec l'entreprise Tonio RENOV pour nos travaux de ravalement de façade ! Une équipe très professionelle, le chantier de rénovation est complet, finition impeccable. Tout s'est super bien passé. Nous sommes du côté de Bayonne et je recommande cet artisan les yeux fermés. Vraiment. Merci beaucoup", n="Mathias F.", v="Avis Google", i="MF"),
 'g_vp':  dict(q="Je souhaitais avoir une meilleure idée de l’état de ma couverture. Tonio RENOV a effectué une inspection des différents éléments de la toiture et m’a donné des explications détaillées. Une intervention claire et professionnelle.", n="Victor P.", v="Avis Google", i="VP"),
 'g_mj':  dict(q="Je recommande vivement l'entreprise Tonio Rénov. Travail sérieux, soigné et professionnel pour le traitement hydrofuge de ma toiture. Le résultat est impeccable et je suis très satisfait de la prestation. Merci pour votre efficacité !", n="Mike J.", v="Avis Google", i="MJ"),
 'g_lpp': dict(q="Un grand merci à Tonio Renov pour la qualité du travail accompli. Équipe à l'écoute, de bon conseil et très réactive. Les finitions sont soignées et le chantier est resté propre tout au long des travaux. Je referai appel à eux avec plaisir et les recommande vivement.", n="Les Pierres Précieuses", v="Avis Google", i="LP"),
 'g_me':  dict(q="Super conseil, Super artisan Travail rapide et Efficace ! Je suis vraiment contente de son travail. Secteur Bayonne", n="Marie E.", v="Avis Google", i="ME"),
 'g_m':   dict(q="Très satisfait conforme au devis. Je recommande fortement", n="Manu", v="Avis Google", i="M"),
 'laurent': dict(q="Suite à une tempête, Tonio est passé le lendemain, tuile remplacée et faîtage sécurisé. Rassurant.", n="Laurent M.", v="Biarritz", i="LM"),
}

AVIS_GOOGLE = ['g_ml', 'g_mf', 'g_vp', 'g_mj', 'g_lpp', 'g_me', 'g_m']   # ordre de la fiche Google
def tous_avis(*prio):
    """Tous les avis Google : ceux de `prio` d'abord (les plus proches de la prestation de la page), puis les autres."""
    return list(prio) + [k for k in AVIS_GOOGLE if k not in prio]
OPT_TOIT = [("Tuiles", "Tuiles", "layers"), ("Ardoise", "Ardoise", "layers"), ("Zinc / bac acier", "Zinc / bac acier", "layers"), ("Je ne sais pas", "Je ne sais pas", "help")]
OPT_SURF = [("Moins de 80 m²", "Moins de 80 m²", "home"), ("80 à 150 m²", "80 à 150 m²", "home"), ("Plus de 150 m²", "Plus de 150 m²", "home"), ("Je ne sais pas", "Je ne sais pas", "help")]
FAQ_ZONE = ("Quelles villes couvrez-vous ?", "Boucau, Bayonne, Anglet, Biarritz, Bidart, Guéthary, Saint-Jean-de-Luz, Hendaye et les communes du Sud-Landes jusqu'à Capbreton.")
FAQ_GARANTIE = ("Quelles garanties proposez-vous ?", "Tous nos chantiers sont couverts par notre garantie décennale et notre assurance RC Pro.")
TEL = SITE['phone']
STEPS_TOIT = lambda s2, s3:[("Vous nous appelez", "Décrivez l'état de votre toiture, on cale une visite gratuite rapidement."), ("Diagnostic & devis", s2), ("Intervention", s3), ("Contrôle final", "Vérification tuile par tuile et nettoyage du chantier avant de repartir.")]

Q_DELAI = "Quand voulez-vous faire les travaux ?"
O_DELAI = [("Dès que possible", "Dès que possible", "clock"), ("Dans le mois", "Dans le mois", "clock"),
           ("Dans les 3 mois", "Dans les 3 mois", "clock"), ("Je me renseigne", "Je me renseigne", "help")]
Q_STATUT = "Vous êtes :"
O_STATUT = [("Propriétaire", "Propriétaire", "home"), ("Locataire", "Locataire", "home"), ("Syndic", "Syndic", "home")]

PAGES = [
 dict(
  out='index.html', path='/',
  title="Nettoyage & démoussage de toiture — Bayonne · Tonio Rénov'",
  desc="Démoussage et nettoyage de toiture à Bayonne, Côte Basque et Sud-Landes. Traitement hydrofuge, devis gratuit sous 24h, garantie décennale.",
  img='/roof.jpg', pos='60% 38%', crop='28% 74%', alt="Toiture en tuiles canal et gouttière, entretenue par Tonio Rénov'",
  h1="Mousse sur votre toiture ?<br><mark>Tonio Rénov' la nettoie.</mark>",
  sub="<strong>Nettoyage et démoussage de toiture</strong>, traitement hydrofuge. Artisan couvreur sur la <strong>Côte Basque et les Sud-Landes</strong> — on traite avant que l'eau s'infiltre. Garantie décennale.",
  ghost="Appeler Tonio", last_trust=("clock", "Réponse sous 24h", "on vous rappelle"),
  signs=dict(t="Votre toiture vous envoie déjà des signaux",
    p="La mousse retient l'humidité contre les tuiles. Non traitée, elle finit par soulever les tuiles et infiltrer la charpente — un <strong>entretien à temps</strong> évite une réfection complète.",
    items=[("sprout", "Mousse verte visible", "Des plaques de mousse ou de lichen apparaissent sur les tuiles, surtout côté nord ou sous les arbres."),
           ("layers", "Tuiles qui se déplacent", "La mousse soulève les tuiles en séchant puis en s'humidifiant : elles finissent par bouger ou casser."),
           ("drop", "Taches d'humidité au plafond", "Une auréole à l'intérieur signale souvent une infiltration déjà en cours sous la couverture."),
           ("waves", "Gouttières qui débordent", "Débris et mousse accumulés bouchent l'évacuation et font stagner l'eau sur la toiture.")]),
  method_steps=STEPS_TOIT("On évalue l'ampleur de la mousse et l'état des tuiles, devis détaillé sous 24h.", "Nettoyage basse pression, traitement hydrofuge sans chlore, produits DALEP 2100."),
  real=dict(t="Démoussage complet avec traitement hydrofuge", items=["Démoussage basse pression, sans abîmer les tuiles", "Traitement hydrofuge biocide sans chlore", "Tenue dans le temps : toiture toujours nette après 2 ans", "Chantier couvert par la garantie décennale"]),
  reviews=['marie', 'pierre', 'fatima'],
  form=dict(t="Votre devis en 6 questions", sub="<strong>30 secondes</strong>, sans engagement — on vous rappelle <strong>sous 24h</strong>",
    t2="Recevez votre devis démoussage", q1="Qu'observez-vous sur votre toiture ?",
    o1=[("Mousse / lichen visible", "Mousse / lichen visible", "sprout"), ("Tuiles cassées ou déplacées", "Tuiles cassées / déplacées", "layers"), ("Fuite ou infiltration", "Fuite / infiltration", "drop"), ("Entretien préventif", "Entretien préventif", "clock")],
    q2="Quel type de toiture avez-vous ?", o2=OPT_TOIT, q3="Surface approximative de la toiture ?", o3=OPT_SURF),
  faq=[("J'ai de la mousse sur mon toit, c'est urgent ?", "Tant qu'elle est en surface, un démoussage suffit. Dès qu'elle soulève les tuiles ou que des taches apparaissent au plafond, l'eau passe déjà — et là, chaque mois compte."),
       ("Intervenez-vous en urgence pour une fuite ?", "Oui, on priorise les urgences (fuite, infiltration) et on peut souvent intervenir sous 48h sur le secteur Bayonne / Côte Basque."),
       FAQ_GARANTIE,
       ("Le démoussage abîme-t-il les tuiles ?", "Non — on travaille en basse pression avec des produits biocides sans chlore, spécifiquement pour préserver l'étanchéité et la couleur des tuiles."),
       FAQ_ZONE],
  cta=dict(t="Une toiture entretenue, c'est une toiture qui dure", p="<strong>Devis gratuit sous 24h</strong>, aucun engagement."),
 ),
 dict(
  out='entretien/index.html', path='/entretien/',
  # Refonte du 18/11/2026 sur le modèle /couvreur/ (positionnement B de l'analyse de marché du
  # 16/11/2026) : photos avant/après de SON toit, prix du devis tenu, reprise si défaut, pas de vendeur.
  # Reçoit les groupes d'annonces « nettoyage Facade », « nettoyage Toiture », « Réfection total toiture ».
  title="Nettoyage de toiture à Bayonne, Anglet, Biarritz : démoussage, hydrofuge, entretien · Tonio Rénov'",
  desc="Démoussage + traitement hydrofuge de toiture à 9 €/m² à Bayonne, Anglet, Biarritz et Boucau. Photos avant/après de votre toit, prix du devis tenu, reprise gratuite si défaut.",
  img='/roof.jpg', pos='55% 40%', crop='72% 62%', alt="Toiture en tuiles canal avec gouttière zinc, nettoyage et entretien par Tonio Rénov' sur la Côte Basque",
  h1="<span class='h1-l'>Votre nettoyage de toiture</span><span class='h1-sub'>Démoussage et hydrofuge</span><span class='h1-offre'><mark class='h1-prix'>9&nbsp;€/m² seulement</mark> <s class='h1-barre' aria-label='au lieu de 17 €/m²'>17&nbsp;€/m²</s></span>",
  sub="",
  ghost="Appeler Tonio",
  avis='7', rev_sum='7 avis Google', rarete=False, marquee=True,
  proof=[("shield-check", "Produit DALEP 2100"), ("image", "Photos avant/après"), ("drop", "Tuiles préservées"), ("check", "Prix fixe au m²"), ("shield", "Garantie décennale")],
  fond='marine',  # TEST 18/11 : fond uni à la place de la photo
  ring_hero=True, form_titre_carte=True, h1_justif=True, h1_label="Votre nettoyage de toiture, démoussage et traitement hydrofuge : 9 € le m² seulement au lieu de 17 € le m²",
  # 23/11 : avant / après voisins et étiquetés (« Après » en premier : l'anneau défile de droite à gauche), + 4 démoussages.
  ring=[("img/ring/toiture-mousse-apres.jpg", "La même toiture après démoussage et traitement hydrofuge", "Après"), ("img/ring/toiture-mousse-avant.jpg", "Toiture couverte de mousse avant le passage de Tonio", "Avant"),
        ("img/ring/toiture-ardoise-demoussage.jpg", "Ardoises : à gauche avant, à droite après le démoussage"), ("img/ring/toiture-velux-avant-apres.jpg", "Tuiles et Velux, avant et après le nettoyage"),
        ("img/ring/toiture-tuiles-plates-demoussage.jpg", "Tuiles plates : à gauche avant, à droite après"), ("img/ring/toiture-tuiles-nettoyees.jpg", "Tuiles mécaniques après le nettoyage"),
        ("img/ring/toiture-chantier.jpg", "Tonio sur une toiture à nettoyer")],
  band=[("image", "Photos avant/après", "envoyées le jour même"), ("check", "Prix du devis tenu", "rien en plus sans votre accord"),
        ("shield-check", "Reprise gratuite", "si défaut sur la zone traitée"), ("shield", "Décennale + RC Pro", "artisan assuré"),
        ("home", "Artisan depuis 2009", "basé à Boucau")],
  signs=dict(t="Ce que le temps fait à un toit que personne ne regarde",
    p="Vu d'en bas, un toit a l'air correct. <strong>Là-haut, Tonio prend en photo ce qui s'installe</strong> et vous le montre avant de chiffrer. Vous savez ce qui est abîmé, et ce qui ne l'est pas.",
    items=[("sprout", "Mousse et lichen", "Ils gardent l'humidité sur les tuiles et finissent par les soulever. On les enlève avant que ça devienne une réparation."),
           ("search", "Tuiles décalées ou fissurées", "Le vent et les embruns font bouger les tuiles. Tonio contrôle toute la couverture, pas seulement le coin que vous voyez."),
           ("waves", "Gouttières encrassées", "Feuilles et débris font déborder l'eau sur la façade. Elles sont nettoyées dans la foulée."),
           ("drop", "Tuiles qui boivent", "Un traitement hydrofuge limite l'eau qui s'infiltre dans la tuile. Tonio vous dit s'il est utile sur votre toit.")]),
  method_steps=[("Vous appelez Tonio", "Vous lui décrivez votre toit et ce que vous voyez. Il passe chez vous rapidement, souvent le soir même ou le lendemain."),
                ("Photos et devis", "Tonio monte, prend en photo tuiles, faîtage et gouttières, vous montre les photos et vous donne un prix sur place."),
                ("Nettoyage et traitement", "Nettoyage basse pression, puis traitement hydrofuge si votre toit en a besoin. Produits professionnels DALEP 2100, biocide sans chlore."),
                ("Photos après", "Contrôle tuile par tuile, gouttières dégagées, chantier nettoyé, et les photos après vous arrivent le jour même.")],
  real=dict(t="Ce que Tonio vous promet, noir sur blanc", items=[
    "Les photos avant/après de votre toit, envoyées le jour même",
    "Le prix du devis est le prix que vous payez. Rien en plus sans votre accord écrit",
    "Un défaut sur la zone traitée ? Tonio revient le reprendre gratuitement",
    "Pas de vendeur : Tonio vient, chiffre et travaille lui-même",
    "Une réparation suffit ? Il vous le dit, photos à l'appui, au lieu de vous vendre une toiture neuve",
    "Un seul numéro, du devis jusqu'après les travaux"]),
  reviews=tous_avis('g_mj', 'g_ml', 'g_vp'), gal_t="Nos derniers démoussages",
  form=dict(t="Profitez des 9 €/m²", sub="<strong>30 secondes</strong>, sans engagement. Tonio vous rappelle <strong>sous 24h</strong>",
    t2="Profitez des 9 €/m², Tonio vous rappelle", q1="Quel est votre besoin ?", q_coord="Où Tonio peut vous rappeler ?", rappel="de l’offre <mark>démoussage + hydrofuge à 9&nbsp;€/m²</mark>",
    # 19/11 (Emrick) : « Quel est votre besoin ? » et « Quel type de toiture ? » retirés, il reste le délai.
    etapes=[('delai', Q_DELAI, O_DELAI)], domaine="Nettoyage de toiture",
    o1=[("Nettoyage / démoussage des tuiles", "Nettoyage des tuiles", "sprout"), ("Entretien complet de toiture", "Entretien complet", "search"), ("Traitement hydrofuge", "Traitement hydrofuge", "drop"), ("Nettoyage des gouttières", "Nettoyage gouttières", "waves")],
    q2="Quel type de toiture avez-vous ?", o2=OPT_TOIT, q3="Surface approximative de la toiture ?", o3=OPT_SURF),
  faq=[("Je vais vraiment voir les photos de mon toit ?", "Oui. Tonio prend votre toit en photo avant de commencer et une fois le travail fini, puis vous les envoie par SMS ou WhatsApp. Vous voyez ce qui a été fait sans monter sur l'échelle."),
       ("Le prix peut-il changer pendant les travaux ?", "Le prix du devis est celui que vous payez. Si Tonio découvre autre chose une fois sur le toit, il vous envoie la photo et vous décidez. Rien n'est fait en plus sans votre accord écrit."),
       ("Tous les combien de temps faut-il entretenir sa toiture ?", "En général tous les 2 à 3 ans : traitement hydrofuge et contrôle complet de la couverture. Le bon rythme dépend de l'exposition (vent, embruns, arbres à proximité). Tonio regarde votre toit et vous dit franchement si ça peut attendre."),
       ("Le nettoyage abîme-t-il les tuiles ?", "Tonio travaille en basse pression, avec un produit biocide sans chlore. Pas de karcher à pleine puissance qui use la surface de la tuile."),
       ("Faut-il forcément un traitement hydrofuge ?", "Pas forcément. Sur place, Tonio regarde l'état de vos tuiles et vous dit si un nettoyage suffit ou si le traitement hydrofuge apporte quelque chose. Photos à l'appui, c'est vous qui décidez."),
       ("Vous nettoyez aussi les gouttières ?", "Oui. Les gouttières sont dégagées pendant l'entretien de la toiture, ou seules si c'est tout ce dont vous avez besoin."),
       ("Vous refaites aussi les toitures complètes ?", "Oui, Tonio fait aussi la réfection complète de toiture. Mais si un nettoyage et un traitement suffisent, il vous le dit et vous montre les photos : vous ne payez pas une toiture neuve pour rien."),
       ("Combien coûte le nettoyage de ma toiture ?", "Le démoussage + traitement hydrofuge est à 9 € le m². Tonio mesure la surface sur place et vous donne le prix total dans un devis gratuit, avant de commencer. Ce prix est celui que vous payez."),
       ("Vous êtes couvreur ou vous sous-traitez ?", "Tonio travaille lui-même. Pas de commercial, pas de sous-traitance : celui qui monte sur votre toit est celui qui a fait le devis."),
       ("Quelles garanties avez-vous ?", "Garantie décennale et assurance RC Pro sur tous les travaux, plus la reprise gratuite si un défaut apparaît sur la zone traitée."),
       FAQ_ZONE],
  cta=dict(t="Démoussage + hydrofuge à 9 €/m²", p="Tonio monte, mesure, prend les photos et vous donne <strong>un prix qu'il tient</strong>."),
  # Sections de contenu sous la zone : une par famille de mots-clés actifs des groupes
  # « nettoyage Toiture », « nettoyage Facade » et « Réfection total toiture » (score de qualité).
  seo=[
   dict(t="Entretien de toiture à Bayonne, Anglet, Biarritz et Boucau",
    p="Tonio Rénov' est un <strong>artisan toiture</strong> basé à Boucau. C'est Tonio qui se déplace dans chaque ville, sans sous-traitance.",
    items=[("pin", "Entretien de toiture à Bayonne", "Entreprise d'entretien de toiture à Bayonne : contrôle des tuiles, nettoyage, traitement hydrofuge et gouttières. Le devis d'entretien de toiture est gratuit et fait sur place, photos à l'appui."),
           ("pin", "Entretien de toiture à Anglet", "Entretien de toiture à Anglet, pour maisons et résidences : un artisan sans intermédiaire, qui contrôle la couverture et vous envoie les photos avant et après."),
           ("pin", "Artisan toiture à Biarritz et sur la Côte Basque", "Artisan toiture à Biarritz, Bidart, Saint-Jean-de-Luz et sur toute la Côte Basque. Les toitures y sont exposées au vent et aux embruns, d'où l'intérêt d'un passage régulier."),
           ("home", "Entretien de toiture à Boucau et Tarnos", "Notre base. Un artisan du quartier, joignable directement, qui connaît les toitures du secteur.")]),
   dict(t="Traitement hydrofuge, imperméabilisant et traitement des tuiles",
    p="Le <strong>traitement hydrofuge de toiture</strong> protège les tuiles de l'eau. Tonio vous dit sur place si votre toit en a besoin, avant de vous le chiffrer.",
    items=[("drop", "Traitement hydrofuge toiture", "Traitement hydrofuge de toiture avec des produits professionnels DALEP 2100. Il est appliqué après un nettoyage complet de la couverture, sur des tuiles propres."),
           ("shield", "Traitement imperméabilisant toiture", "Le traitement imperméabilisant de toiture et l'hydrofuge visent le même but : limiter l'eau qui pénètre dans la tuile. Tonio pose le traitement qui convient à votre couverture."),
           ("layers", "Traitement des tuiles", "Tuiles canal, tuiles mécaniques ou ardoises : le traitement des tuiles se choisit selon leur état. Photos à l'appui, vous voyez avant de décider."),
           ("home", "Hydrofuge pour façade", "Tonio traite aussi les façades. Pour un nettoyage ou un hydrofuge de façade, appelez-le : le devis se fait sur place, comme pour une toiture.")]),
   dict(t="Nettoyage de toiture et démoussage des tuiles",
    p="Mousse, lichen, traces sombres : <strong>le nettoyage de toiture</strong> se fait en basse pression, avec un biocide sans chlore, tuile après tuile.",
    items=[("sprout", "Démoussage de toiture", "La mousse garde l'humidité et soulève les tuiles. Le démoussage la retire avant qu'elle ne fragilise la couverture."),
           ("search", "Nettoyer les tuiles de sa toiture", "Pour nettoyer des tuiles sans les abîmer, on évite le jet à pleine puissance. Tonio travaille en basse pression et contrôle chaque tuile pendant le nettoyage."),
           ("drop", "Nettoyage et hydrofuge ensemble", "Nettoyage hydrofuge : les deux se font dans le même passage. Le nettoyage d'abord, puis le traitement si votre toit en a besoin."),
           ("image", "Le résultat, vous le voyez", "Les photos avant et après de votre toit arrivent le jour même. Vous voyez ce qui a changé sans monter sur l'échelle.")]),
   dict(t="Nettoyage des gouttières",
    p="Une gouttière encrassée déborde sur la façade et laisse l'eau stagner. <strong>Le nettoyage des gouttières</strong> fait partie de l'entretien de la toiture.",
    items=[("waves", "Nettoyage de gouttières de toiture", "Feuilles, mousse et débris sont retirés pour que l'eau s'écoule normalement. Nettoyage de gouttières en même temps que le toit, ou seul."),
           ("search", "Contrôle de l'écoulement", "Une gouttière dégagée mais mal fixée ou fissurée déborde quand même. Tonio le voit et vous le montre en photo.")]),
   dict(t="Entretien préventif de toiture et contrat d'entretien",
    p="<strong>L'entretien préventif</strong> coûte moins cher qu'une réparation. Un contrôle complet tous les 2 à 3 ans évite les grosses réparations.",
    items=[("shield-check", "Entretien préventif de toiture", "Contrôle des tuiles, du faîtage et des gouttières, nettoyage et traitement hydrofuge : on traite avant que l'eau passe."),
           ("clock", "Contrat d'entretien de toiture", "Un entretien régulier, tous les 2 à 3 ans. Le rythme qui convient à votre toit se décide avec Tonio, au téléphone ou sur place."),
           ("check", "Un seul interlocuteur", "Le même numéro et la même personne à chaque passage : Tonio.")]),
   dict(t="Devis d'entretien de toiture et prix",
    p="<strong>Devis gratuit</strong>, établi sur place après inspection. Le prix annoncé est le prix payé.",
    items=[("search", "Ce qui fait le prix d'un entretien de toiture", "La surface, l'accès au toit, l'état des tuiles et des gouttières, le traitement hydrofuge ou non. Le prix de l'entretien de toiture se fixe sur ce que Tonio voit, pas au téléphone."),
           ("check", "Devis entretien toiture sans engagement", f"Remplissez le formulaire ou appelez le {TEL} : votre devis d'entretien de toiture est gratuit et détaillé. Vous le signez quand vous voulez."),
           ("shield-check", "Prix du traitement hydrofuge toiture", "Démoussage + traitement hydrofuge : 9 € le m², quand ces deux prestations sont souvent facturées 15 à 20 € le m². La surface est mesurée sur place et le prix total est écrit sur le devis."),
           ("pin", "Un artisan toiture à proximité", "Basé à Boucau, Tonio couvre Bayonne, Anglet, Biarritz, Bidart, Saint-Jean-de-Luz et le Sud-Landes : un artisan du coin, pas une plateforme.")]),
  ],
 ),
 dict(
  out='urgence/index.html', path='/urgence/',
  title="Fuite de toiture & urgence — Bayonne · Tonio Rénov'",
  desc="Fuite ou infiltration sur votre toiture ? Intervention rapide à Bayonne, Côte Basque et Sud-Landes. Artisan local, garantie décennale.",
  img='/roof.jpg', pos='64% 42%', crop='60% 78%', alt="Toiture en tuiles et gouttière, diagnostic et réparation par Tonio Rénov'",
  h1="Une fuite sur votre toit ?<br><mark>On la répare sans attendre.</mark>",
  sub="<strong>Réparation de fuite</strong>, tuile cassée, infiltration. Artisan couvreur sur la <strong>Côte Basque et les Sud-Landes</strong>, déplacement <strong>en priorité</strong> — on intervient avant qu'il ne soit trop tard pour la charpente.",
  ghost="Appeler Tonio maintenant", last_trust=("clock", "Intervention sous 48h", "priorité aux urgences"),
  signs=dict(t="Une fuite ne s'aggrave pas si vous agissez vite",
    p="<strong>Chaque heure compte</strong> : plus l'eau s'infiltre longtemps, plus les dégâts sur la charpente et l'isolation grandissent. Voici les réflexes à avoir en attendant l'intervention.",
    items=[("drop", "Protégez l'intérieur", "Placez un seau ou une bâche sous la fuite pour limiter les dégâts au plafond et au sol en attendant."),
           ("pin", "Repérez la zone", "Notez l'emplacement précis de l'infiltration : ça nous fait gagner un temps précieux à l'arrivée."),
           ("zap", "Coupez l'électricité si besoin", "Si l'eau approche d'une installation électrique, coupez le disjoncteur de la zone concernée par sécurité."),
           ("phone", "Appelez-nous", "On évalue la situation par téléphone et on priorise les interventions urgentes sur le secteur.")]),
  method_steps=STEPS_TOIT("On localise l'origine de la fuite et l'état de la couverture, prix annoncé avant les travaux.", "Réparation le jour même quand c'est possible : tuiles remplacées, étanchéité reprise."),
  real=dict(t="Fuite réparée en une journée", items=["Diagnostic sur place pour localiser précisément l'infiltration", "Réparation le jour même quand c'est possible", "Prix annoncé avant intervention, pas de surprise", "Réparation couverte par la garantie décennale"]),
  reviews=['pierre', 'marie', 'fatima'],
  form=dict(t="Décrivez votre urgence en 6 questions", sub="<strong>30 secondes</strong> — on vous rappelle <strong>en priorité</strong>",
    t2="Décrivez votre urgence, on vous rappelle", q1="Quelle est votre urgence ?",
    o1=[("Fuite active", "Fuite active", "drop"), ("Infiltration / tache d'humidité", "Infiltration / tache", "waves"), ("Tuiles endommagées", "Tuiles endommagées", "layers"), ("Autre urgence toiture", "Autre urgence", "alert")],
    q2="Quel type de toiture avez-vous ?", o2=OPT_TOIT, q3="Surface approximative de la toiture ?", o3=OPT_SURF),
  faq=[("En combien de temps intervenez-vous en cas de fuite ?", "On priorise systématiquement les urgences (fuite, infiltration) et on peut souvent intervenir sous 48h sur le secteur Bayonne / Côte Basque."),
       ("Et si la fuite abîme déjà la charpente ?", "C'est justement ce qu'on va regarder en premier. Plus l'eau stagne, plus le bois et l'isolation souffrent — on localise l'origine et on arrête l'infiltration avant de reprendre le reste."),
       ("Que faire en attendant votre arrivée ?", "Protégez l'intérieur avec un seau ou une bâche sous la fuite, et coupez l'électricité de la zone si l'eau s'en approche. On vous guide par téléphone si besoin."),
       ("Quelles garanties proposez-vous ?", "Toutes nos réparations sont couvertes par notre garantie décennale et notre assurance RC Pro."),
       FAQ_ZONE],
  cta=dict(t="Chaque minute compte face à une fuite", p="Appelez-nous, on évalue la situation <strong>tout de suite</strong>."),
 ),
 dict(
  out='ravalement/index.html', path='/ravalement/',
  # Refonte du 18/11/2026 sur le modèle /couvreur/ et /entretien/ (analyse de marché du 16/11/2026) :
  # brèche choisie = le prix du devis est le prix payé (façade : écarts de 1 à 10 sur le marché, factures contestées).
  # Reçoit le groupe d'annonces « ravalement de facade ».
  title="Ravalement de façade à Bayonne, Anglet, Biarritz : devis, nettoyage, peinture · Tonio Rénov'",
  desc="Ravalement de façade, nettoyage, fissures et peinture à Bayonne, Anglet, Biarritz et Saint-Jean-de-Luz : −30 % sur le devis ce mois-ci. Le prix du devis est le prix payé, photos avant/après, reprise gratuite si défaut.",
  img='/facade.jpg', pos='50% 42%', crop='30% 58%', alt="Façade blanche à volets rouges ravalée par Tonio Rénov' sur la Côte Basque",
  fond='marine',  # 18/11 : toit de l'image derrière le titre = brouillon, l'image est carrée donc impossible à descendre
  h1="<span class='h1-l'>Ravalement de façade complet</span><span class='h1-sub'>Enduit, crépi, peinture, fissures</span><span class='h1-offre'><mark class='h1-prix'>−30&nbsp;%&nbsp;sur&nbsp;le&nbsp;devis&nbsp;ce&nbsp;mois-ci</mark></span>", h1_justif=True,
  h1_label="Ravalement de façade complet, enduit, crépi, peinture et fissures : −30 % sur le devis ce mois-ci", ring_hero=True, form_titre_carte=True,
  sub="",
  ghost="Appeler Tonio",
  avis='7', rev_sum='7 avis Google', rarete=False, marquee=True,
  proof=[("image", "Photos avant/après"), ("check", "Prix du devis tenu"), ("shield-check", "Reprise gratuite"), ("shield", "Garantie décennale")],
  offre_mois=True,
  # 23/11 : avant / après voisins et étiquetés, + 3 chantiers de ravalement envoyés par Emrick.
  ring=[("img/ring/facade-apres.jpg", "La même façade après le ravalement de Tonio", "Après"), ("img/ring/facade-avant.jpg", "Façade encrassée et écaillée avant le ravalement de Tonio", "Avant"),
        ("img/ring/ravalement-maison-ville.jpg", "Façade de maison de ville refaite"), ("img/ring/facade-basque.jpg", "Façade basque blanche refaite par Tonio"),
        ("img/ring/ravalement-maison-jaune.jpg", "Enduit et soubassement refaits"), ("img/ring/ravalement-enduit-blanc.jpg", "Façades enduites en blanc cassé"),
        ("img/ring/facade-nettoyage.jpg", "Tonio prépare une façade à l'échelle")],
  band=[("check", "Prix du devis tenu", "rien en plus sans votre accord"), ("image", "Photos avant/après", "envoyées à la fin du chantier"),
        ("shield-check", "Reprise gratuite", "si défaut sur la zone traitée"), ("shield", "Décennale + RC Pro", "artisan assuré"),
        ("home", "Artisan depuis 2009", "basé à Boucau")],
  signs=dict(t="Ce que votre façade vous montre déjà",
    p="L'humidité, les embruns et le temps s'installent dans l'enduit sans bruit. <strong>Tonio regarde de près l'état du mur</strong>, vous montre les photos et vous dit ce qu'il faut vraiment faire, et ce qui peut attendre.",
    items=[("sprout", "Mousse, traces vertes ou noires", "Elles apparaissent côté nord ou dans les zones peu exposées au soleil. Un nettoyage ou un décrassage de la façade les retire avant qu'elles s'incrustent."),
           ("crack", "Fissures dans l'enduit", "De fines craquelures, puis des fissures plus larges. Elles laissent entrer l'eau : mieux vaut les reprendre avant de repeindre."),
           ("roller", "Peinture qui s'écaille", "Le revêtement se décolle ou change de teinte : la protection du mur s'affaiblit et la façade fait vieille."),
           ("drop", "Taches d'humidité", "Des auréoles en bas des murs ou autour des fenêtres. Tonio cherche d'où l'eau entre avant de proposer quoi que ce soit.")]),
  method_steps=[("Vous appelez Tonio", "Vous lui décrivez votre façade. Il se déplace lui-même chez vous, sans commercial ni intermédiaire."),
                ("Examen, photos et devis", "Tonio regarde l'enduit, les fissures et la peinture, prend des photos et vous remet un devis gratuit. Le prix du devis est le prix que vous payez."),
                ("Nettoyage, réparation, peinture", "Décrassage de la façade, reprise des fissures, puis peinture professionnelle Tollens si votre façade en a besoin."),
                ("Photos après", "Contrôle de la finition, chantier nettoyé, et les photos avant/après de votre façade vous sont envoyées.")],
  real=dict(t="Ce que Tonio vous promet, noir sur blanc", items=[
    "Le prix du devis est le prix que vous payez. Rien en plus sans votre accord écrit",
    "Les photos avant/après de votre façade, envoyées",
    "Un défaut sur la zone traitée ? Tonio revient le reprendre gratuitement",
    "Pas de vendeur, pas de sous-traitance : Tonio vient, chiffre et travaille lui-même",
    "Un seul numéro, du devis jusqu'après les travaux",
    "Un chantier propre, nettoyé avant que Tonio reparte"]),
  reviews=tous_avis('g_mf', 'g_lpp', 'g_me'), gal_t="Nos derniers ravalements de façade",
  form=dict(t="Profitez des −30&nbsp;%", sub="<strong>30 secondes</strong>, sans engagement. Tonio vous rappelle <strong>sous 24h</strong>",
    t2="Profitez des −30&nbsp;%, Tonio vous rappelle", q1="Quel est votre besoin ?", q_coord="Où Tonio peut vous rappeler ?", rappel="des <mark>−30&nbsp;% sur le devis</mark>",
    # 19/11 (Emrick) : « Nettoyage, décrassage » (c'est la page nettoyage de façade) et le revêtement retirés.
    etapes=[('probleme', "Quel est votre besoin ?", [("Ravalement complet de la façade", "Ravalement complet", "home"), ("Fissures à réparer", "Fissures à réparer", "crack"), ("Peinture de façade extérieure", "Peinture de façade", "roller")]),
            ('delai', Q_DELAI, O_DELAI)],
    o1=[("Ravalement complet de la façade", "Ravalement complet", "home"), ("Fissures à réparer", "Fissures à réparer", "crack"), ("Peinture de façade extérieure", "Peinture de façade", "roller")],
    q2="Quel est le revêtement de votre façade ?", o2=[("Enduit ou crépi", "Enduit ou crépi", "home"), ("Pierre apparente", "Pierre apparente", "home"), ("Déjà peinte", "Déjà peinte", "roller"), ("Je ne sais pas", "Je ne sais pas", "help")],
    q3="Surface approximative de la façade ?", o3=OPT_SURF),
  faq=[("Comment marchent les −30 % ?", "Pour toute demande faite avant la fin du mois, Tonio retire 30 % du montant de son devis. Le prix remisé est écrit noir sur blanc sur le devis, et c'est celui que vous payez."),
       ("Le prix du devis peut-il changer pendant les travaux ?", "Le prix du devis est celui que vous payez. Si Tonio découvre autre chose une fois sur la façade, il vous envoie la photo et vous décidez. Rien n'est fait en plus sans votre accord écrit."),
       ("Je vais vraiment voir des photos de ma façade ?", "Oui. Tonio prend votre façade en photo avant de commencer et une fois le travail fini, puis vous envoie les photos avant/après. Vous voyez ce qui a été fait."),
       ("Mes fissures sont-elles graves ?", "Une microfissure se traite facilement. Une fissure qui traverse l'enduit laisse l'eau entrer dans le mur. Tonio regarde sur place, vous montre en photo et vous dit franchement ce qu'il faut faire, et ce qui peut attendre."),
       ("Faut-il forcément repeindre toute la façade ?", "Pas forcément. Selon l'état du mur, un nettoyage ou un décrassage peut suffire, ou il faut reprendre l'enduit avant de repeindre. Sur place, Tonio vous dit ce qui est utile, et c'est vous qui décidez."),
       ("Vous nettoyez aussi les façades en pierre ?", "Oui, Tonio nettoie les façades, y compris en pierre. Il regarde d'abord le support (enduit, crépi, pierre apparente) pour choisir un nettoyage adapté, sans abîmer le mur."),
       ("Quelles peintures utilisez-vous ?", "Des peintures professionnelles Tollens, pour les façades. Tonio vous conseille la finition et la teinte avant de commencer."),
       ("Combien coûte un ravalement de façade ?", "Ça dépend de la surface, de l'état de l'enduit, des réparations à faire et de la peinture choisie. Tonio vous donne le prix sur place, dans un devis gratuit, avant de commencer, avec les 30 % de remise du mois déjà déduits. Ce prix est celui que vous payez."),
       ("Combien de temps dure un chantier de façade ?", "Ça dépend de la surface et des réparations à faire. Tonio vous en parle sur place, au moment du devis."),
       ("Vous êtes artisan ou vous sous-traitez ?", "Tonio travaille lui-même. Pas de commercial, pas de sous-traitance : celui qui regarde votre façade et fait le devis est celui qui travaille dessus."),
       ("Quelles garanties avez-vous ?", "Garantie décennale et assurance RC Pro sur les travaux, plus la reprise gratuite si un défaut apparaît sur la zone traitée."),
       FAQ_ZONE],
  cta=dict(t="−30 % sur le ravalement de votre façade, ce mois-ci", p="Tonio regarde, prend les photos et vous donne <strong>un devis qu'il tient</strong>."),
  # Sections de contenu sous la zone : une par famille de mots-clés du groupe « ravalement de facade » (score de qualité).
  seo=[
   dict(t="Ravalement de façade à Bayonne, Anglet, Biarritz et Saint-Jean-de-Luz",
    p="Tonio Rénov' est un <strong>artisan ravalement de façade</strong> basé à Boucau. C'est Tonio qui se déplace dans chaque ville, sans sous-traitance, pour la rénovation de votre façade.",
    items=[("pin", "Ravalement de façade à Bayonne", "Entreprise de ravalement de façade à Bayonne : examen du mur, réparation, nettoyage et peinture. Le devis est gratuit, fait sur place, et son prix est celui que vous payez."),
           ("pin", "Ravalement de façade à Anglet", "Ravalement de façade à Anglet pour maisons et résidences : un artisan sans intermédiaire, qui vous envoie les photos avant et après."),
           ("pin", "Ravalement de façade à Biarritz et Saint-Jean-de-Luz", "Façades exposées au vent et aux embruns : à Biarritz comme à Saint-Jean-de-Luz, Tonio regarde l'état du mur et vous dit ce qui est utile."),
           ("home", "Artisan façade sur la Côte Basque", "Basé à Boucau, Tonio couvre la Côte Basque et le Sud-Landes. Un artisan du coin, pas une plateforme, pour la rénovation de façade de votre maison.")]),
   dict(t="Nettoyage et décrassage de façade, maison et pierre",
    p="Mousse, traces noires, pollution : <strong>le nettoyage de façade</strong> redonne sa teinte au mur. Tonio regarde le support avant de choisir comment le nettoyer.",
    items=[("sprout", "Nettoyage de façade de maison", "Nettoyage de façade maison : les traces vertes, grises ou noires sont retirées avant, si besoin, de repeindre ou de traiter."),
           ("layers", "Nettoyage de façade en pierre", "Nettoyage de façade pierre : la pierre apparente ne se traite pas comme un enduit. Tonio adapte le nettoyage au support."),
           ("search", "Décrassage de façade", "Le décrassage de façade retire l'encrassement du mur. Photos avant et après à l'appui, vous voyez la différence."),
           ("image", "Nettoyer ou ravaler ?", "Parfois un nettoyage suffit, parfois il faut aller plus loin. Tonio vous le dit sur place, et vous décidez.")]),
   dict(t="Fissures, enduit et réparation de façade",
    p="Une <strong>façade fissurée</strong> laisse entrer l'eau dans le mur. On traite la fissure avant de remettre de la peinture dessus.",
    items=[("crack", "Réparation de fissure de façade", "Réparation de fissure de façade : Tonio regarde si la fissure est de surface ou si elle traverse l'enduit, et vous le montre en photo."),
           ("home", "Façade fissurée : que faire ?", "Une façade fissurée ne se règle pas avec une couche de peinture. La fissure est reprise d'abord, la finition ensuite."),
           ("layers", "Ravalement de façade en enduit", "Ravalement de façade sur enduit : reprise des zones abîmées, puis finition. Le devis détaille ce qui est refait."),
           ("drop", "Taches d'humidité sur le mur", "Une auréole ou une zone qui s'effrite signale souvent une entrée d'eau. Tonio cherche l'origine avant de chiffrer.")]),
   dict(t="Peinture de façade extérieure : peintre façade sur la Côte Basque",
    p="<strong>Peinture de façade extérieure</strong> par un peintre façade qui prépare le mur avant de peindre, avec des peintures professionnelles Tollens.",
    items=[("roller", "Peinture façade extérieure", "Peinture de façade extérieure sur enduit, crépi ou ancienne peinture : préparation du support, puis finition adaptée à l'exposition."),
           ("home", "Peintre façade à Bayonne", "Entreprise de peinture de façade à Bayonne, Anglet, Biarritz : un seul interlocuteur, du devis jusqu'à la fin du chantier."),
           ("check", "Teinte choisie avec vous", "La teinte et la finition de la façade se choisissent avec vous avant de commencer."),
           ("shield-check", "Chantier propre", "Le chantier est nettoyé avant que Tonio reparte, et les photos après vous sont envoyées.")]),
   dict(t="Prix, tarif et devis de ravalement de façade",
    p="<strong>Devis gratuit</strong>, établi sur place après examen de la façade. Le prix annoncé est le prix payé.",
    items=[("search", "Ce qui fait le prix d'un ravalement de façade", "La surface, l'état de l'enduit, les fissures à reprendre, le nettoyage et la peinture choisie. Le prix du ravalement se fixe sur ce que Tonio voit, pas au téléphone."),
           ("check", "Devis ravalement de façade gratuit", f"Remplissez le formulaire ou appelez le {TEL} : le devis de ravalement de façade est gratuit et sans engagement. Vous le signez quand vous voulez."),
           ("shield-check", "Tarif de peinture de façade extérieure", "Le tarif d'une peinture de façade dépend de la surface, de la préparation et de la peinture. Il est écrit sur le devis, et ne bouge pas sans votre accord écrit."),
           ("pin", "Un artisan à proximité", "Basé à Boucau, Tonio couvre Bayonne, Anglet, Biarritz, Bidart, Saint-Jean-de-Luz et le Sud-Landes : un artisan du coin, pas une plateforme.")]),
  ],
 ),
 dict(
  out='nettoyage-facade/index.html', path='/nettoyage-facade/',
  # Nouvelle page du 18/11/2026 : groupe d'annonces « nettoyage Facade ». Différent de /ravalement/ (fissures, enduit,
  # peinture) : ici nettoyage + traitement anti-mousse / hydrofuge. Brèche choisie = les photos avant/après : la plainte
  # n°1 du marché est « résultat invisible, traces de mousse restées, aucune protection appliquée » ; « sans karcher »
  # est déjà pris par 5 concurrents (accroche interdite), le prix du devis est déjà l'angle de /ravalement/.
  title="Nettoyage de façade à Bayonne, Anglet, Biarritz : démoussage, traitement · Tonio Rénov'",
  desc="Nettoyage de façade, démoussage et traitement hydrofuge à Bayonne, Anglet, Biarritz et Boucau : −30 % sur le devis ce mois-ci. Photos avant/après de votre mur, nettoyage adapté au support, reprise gratuite si défaut.",
  img='/facade.jpg', pos='50% 42%', crop='30% 58%', alt="Façade blanche à volets rouges nettoyée par Tonio Rénov' sur la Côte Basque",
  h1="<span class='h1-l'>Votre nettoyage de façade</span><span class='h1-sub'>Traces noires et salissures</span><span class='h1-offre'><mark class='h1-prix'>Devis&nbsp;à&nbsp;−30&nbsp;%&nbsp;ce&nbsp;mois-ci</mark></span>", h1_justif=True,
  fond='marine',  # 18/11 : la façade derrière le titre faisait brouillon
  h1_label="Votre nettoyage de façade : traces noires et salissures, devis à −30 % ce mois-ci", ring_hero=True, form_titre_carte=True,
  sub="",
  ghost="Appeler Tonio",
  avis='7', rev_sum='7 avis Google', rarete=False, marquee=True,
  proof=[("image", "Photos avant/après"), ("layers", "Adapté au support"), ("check", "Prix du devis tenu"), ("shield", "Garantie décennale")],
  offre_mois=True,
  # 23/11 : mêmes photos que la galerie ; avant / après voisins et étiquetés (« Après » en premier : l'anneau défile de droite à gauche).
  ring=[("img/ring/facade-apres.jpg", "La même façade après le nettoyage de Tonio", "Après"), ("img/ring/facade-avant.jpg", "Façade encrassée avant l'intervention de Tonio", "Avant"),
        ("img/ring/facade-nettoyage.jpg", "Tonio nettoie une façade blanche à l'échelle"), ("img/ring/facade-nettoyage-avant-apres.jpg", "Façade avant et après le nettoyage"),
        ("img/ring/facade-nettoyage-mur.jpg", "Façade : à gauche avant, à droite après le nettoyage"), ("img/ring/facade-nettoyage-echelle.jpg", "Mur en cours de nettoyage : la partie propre à droite"),
        ("img/ring/facade-nettoyage-echafaudage.jpg", "Nettoyage de façade en cours, sous échafaudage")],
  band=[("image", "Photos avant/après", "vous voyez la différence"), ("layers", "Adapté au support", "crépi ou pierre"),
        ("check", "Prix du devis tenu", "rien en plus sans votre accord"), ("shield-check", "Reprise gratuite", "si défaut sur la zone traitée"),
        ("shield", "Décennale + RC Pro", "artisan assuré"), ("home", "Artisan depuis 2009", "basé à Boucau")],
  signs=dict(t="Ce que la mousse et la pollution font à une façade",
    p="Mousse, embruns et pollution s'installent sur le mur sans bruit. <strong>Tonio regarde de près votre façade</strong>, prend les photos avant et vous dit ce qu'il faut nettoyer, traiter, ou laisser.",
    items=[("sprout", "Traces vertes et mousse", "Elles apparaissent côté nord, sous les arbres ou près des gouttières. Un nettoyage de façade les retire avant qu'elles s'incrustent dans le mur."),
           ("alert", "Traces noires ou grises", "Pollution, poussière et embruns encrassent le crépi. Un décrassage redonne sa teinte au mur, et les photos avant/après vous le montrent."),
           ("layers", "Lichen et taches", "Taches orangées, grises ou blanchâtres sur le crépi ou la pierre. Tonio regarde le support avant de choisir comment les retirer."),
           ("drop", "Mur qui reste humide", "Une façade qui boit l'eau reste sombre et se salit plus vite. Tonio vous dit si un traitement hydrofuge est utile sur votre mur.")]),
  method_steps=[("Vous appelez Tonio", "Vous lui décrivez votre façade. Il se déplace lui-même chez vous, sans commercial ni intermédiaire."),
                ("Examen, photos avant et devis", "Tonio regarde le support (crépi ou pierre), prend les photos avant et vous remet un devis gratuit. Le prix du devis est le prix que vous payez."),
                ("Nettoyage, puis traitement si utile", "Nettoyage adapté au support, basse pression et produits professionnels, sans abîmer le mur. Traitement anti-mousse et hydrofuge si votre façade en a besoin."),
                ("Photos après", "Contrôle de la finition, chantier nettoyé, et les photos avant/après de votre façade vous sont envoyées.")],
  real=dict(t="Ce que Tonio vous promet, noir sur blanc", items=[
    "Les photos avant/après de votre façade, envoyées : vous voyez ce qui a été retiré",
    "Un nettoyage adapté au support, sans abîmer le mur",
    "Un traitement anti-mousse ou hydrofuge seulement si votre façade en a besoin",
    "Le prix du devis est le prix que vous payez. Rien en plus sans votre accord écrit",
    "Un défaut sur la zone traitée ? Tonio revient le reprendre gratuitement",
    "Pas de vendeur, pas de sous-traitance : Tonio vient, chiffre et travaille lui-même"]),
  reviews=tous_avis('g_mf', 'g_ml', 'g_lpp'), gal_t="Nos derniers nettoyages de façade",
  form=dict(t="Profitez des −30&nbsp;%", sub="<strong>30 secondes</strong>, sans engagement. Tonio vous rappelle <strong>sous 24h</strong>",
    t2="Profitez des −30&nbsp;%, Tonio vous rappelle", q1="Que voulez-vous faire ?", q_coord="Où Tonio peut vous rappeler ?", rappel="des <mark>−30&nbsp;% sur le devis</mark>",
    # 19/11 (Emrick) : question du revêtement retirée.
    etapes=[('probleme', "Que voulez-vous faire ?", [("Nettoyer la façade", "Nettoyer la façade", "sprout"), ("Nettoyer et traiter (anti-mousse, hydrofuge)", "Nettoyer et traiter", "drop"), ("Nettoyer puis repeindre", "Nettoyer, puis peindre", "roller"), ("À évaluer, je ne sais pas encore", "À évaluer", "search")]),
            ('delai', Q_DELAI, O_DELAI)],
    o1=[("Nettoyer la façade", "Nettoyer la façade", "sprout"), ("Nettoyer et traiter (anti-mousse, hydrofuge)", "Nettoyer et traiter", "drop"), ("Nettoyer puis repeindre", "Nettoyer, puis peindre", "roller"), ("À évaluer, je ne sais pas encore", "À évaluer", "search")],
    q2="Quel est le revêtement de votre façade ?", o2=[("Crépi", "Crépi", "home"), ("Pierre apparente", "Pierre apparente", "home"), ("Déjà peinte", "Déjà peinte", "roller"), ("Je ne sais pas", "Je ne sais pas", "help")],
    q3="Surface approximative de la façade ?", o3=OPT_SURF),
  faq=[("Comment marchent les −30 % ?", "Pour toute demande faite avant la fin du mois, Tonio retire 30 % du montant de son devis. Le prix remisé est écrit noir sur blanc sur le devis, et c'est celui que vous payez."),
       ("Les photos avant/après, c'est pour de vrai ?", "Oui. Tonio prend votre façade en photo avant de commencer et une fois le nettoyage fini, puis vous envoie les photos avant/après. Vous voyez ce qui a été retiré, sans avoir à le croire sur parole."),
       ("Le nettoyage risque-t-il d'abîmer ma façade ?", "Tonio regarde d'abord le support (crépi, pierre apparente) et choisit un nettoyage adapté : basse pression, produits professionnels, sans abîmer le mur. Si le mur est trop fragile pour un nettoyage, il vous le dit."),
       ("Vous nettoyez aussi les façades en pierre ?", "Oui, Tonio nettoie les façades en crépi et en pierre. La pierre apparente ne se traite pas comme un crépi : il adapte le nettoyage au support."),
       ("La mousse va-t-elle revenir ?", "Une façade exposée au nord, à l'humidité ou aux embruns se salit plus vite qu'une autre. Un traitement anti-mousse et hydrofuge limite le retour, mais il ne le supprime pas toujours. Tonio vous dit franchement à quoi vous attendre sur votre mur."),
       ("Faut-il forcément un traitement hydrofuge ?", "Non. Selon l'état du mur, un nettoyage peut suffire. Tonio vous dit si un traitement anti-mousse ou hydrofuge est utile sur votre façade, et c'est vous qui décidez."),
       ("Quelle différence entre nettoyage et ravalement ?", "Le nettoyage retire mousse, traces et pollution. Le ravalement est un autre chantier : fissures et peinture de la façade. Si votre façade est fissurée ou à repeindre, Tonio vous le dit et fait aussi le ravalement."),
       ("Le prix du devis peut-il changer pendant les travaux ?", "Le prix du devis est celui que vous payez. Si Tonio découvre autre chose une fois sur la façade, il vous envoie la photo et vous décidez. Rien n'est fait en plus sans votre accord écrit."),
       ("Combien coûte un nettoyage de façade ?", "Ça dépend de la surface, de la hauteur, du support et de l'état d'encrassement. Tonio vous donne le prix sur place, dans un devis gratuit, avant de commencer, avec les 30 % de remise du mois déjà déduits. Ce prix est celui que vous payez."),
       ("Vous êtes artisan ou vous sous-traitez ?", "Tonio travaille lui-même. Pas de commercial, pas de sous-traitance : celui qui regarde votre façade et fait le devis est celui qui travaille dessus."),
       ("Quelles garanties avez-vous ?", "Garantie décennale et assurance RC Pro sur les travaux, plus la reprise gratuite si un défaut apparaît sur la zone traitée."),
       FAQ_ZONE],
  cta=dict(t="−30 % sur le nettoyage de votre façade, ce mois-ci", p="Tonio regarde, prend les photos avant et après, et vous donne <strong>un devis dont le prix est le prix payé</strong>."),
  # Sections de contenu sous la zone : une par famille de mots-clés du groupe « nettoyage Facade » (score de qualité).
  seo=[
   dict(t="Nettoyage de façade à Bayonne, Anglet, Biarritz et Boucau",
    p="Tonio Rénov' est une <strong>entreprise de nettoyage de façade</strong> basée à Boucau. C'est Tonio qui se déplace dans chaque ville, sans sous-traitance, pour nettoyer la façade de votre maison.",
    items=[("pin", "Nettoyage de façade à Bayonne", "Entreprise de nettoyage de façade à Bayonne : examen du mur, nettoyage adapté au support, photos avant/après. Le devis est gratuit, fait sur place, et son prix est celui que vous payez."),
           ("pin", "Nettoyage de façade à Anglet", "Nettoyage de façade à Anglet pour maisons et résidences : un artisan sans intermédiaire, qui vous envoie les photos avant et après."),
           ("pin", "Nettoyage de façade à Biarritz et sur la Côte Basque", "Les façades de Biarritz, Bidart ou Saint-Jean-de-Luz reçoivent le vent et les embruns. Tonio regarde l'état du mur et vous dit ce qui est utile."),
           ("home", "Nettoyage de façade à Boucau et Tarnos", "Notre base. Un artisan du quartier, joignable directement, qui connaît les façades du secteur.")]),
   dict(t="Nettoyage de façade de maison : crépi et pierre",
    p="<strong>Nettoyer sa façade</strong> ne se fait pas pareil sur un crépi ou sur de la pierre. Tonio regarde le support avant de choisir comment le nettoyer.",
    items=[("sprout", "Nettoyage de façade maison", "Nettoyage de façade de maison : les traces vertes, grises ou noires sont retirées, et les photos avant/après vous montrent le résultat."),
           ("layers", "Nettoyage de façade en crépi", "Le crépi retient la poussière et la mousse dans son grain. Tonio adapte le nettoyage pour le décrasser sans l'abîmer."),
           ("layers", "Nettoyage de façade lisse", "Nettoyage de façade lisse : un nettoyage adapté, basse pression, sans abîmer la surface du mur."),
           ("layers", "Nettoyage de façade en pierre", "Nettoyage de façade pierre : la pierre apparente ne se traite pas comme un crépi. Tonio choisit la méthode selon le support.")]),
   dict(t="Démoussage et décrassage de façade",
    p="Mousse, lichen, traces noires : le <strong>démoussage de façade</strong> et le décrassage redonnent sa teinte au mur. Voici ce que Tonio retire, et comment il vous le montre.",
    items=[("sprout", "Démoussage de façade", "Le démoussage de façade retire la mousse et les traces vertes avant qu'elles s'incrustent. Photos avant et après à l'appui."),
           ("alert", "Décrassage de façade", "Le décrassage de façade retire l'encrassement du mur : pollution, poussière, embruns. Vous voyez la différence sur les photos."),
           ("search", "Nettoyer ou ravaler ?", "Parfois un nettoyage suffit, parfois la façade est fissurée ou à repeindre. Tonio vous le dit sur place, et fait aussi le ravalement si besoin."),
           ("check", "Un chantier propre", "Le chantier est nettoyé avant que Tonio reparte, et les photos après vous sont envoyées.")]),
   dict(t="Traitement de façade : anti-mousse et hydrofuge",
    p="Après le nettoyage, un <strong>traitement de façade</strong> peut limiter le retour de la mousse et protéger le mur de l'eau. Tonio vous dit s'il est utile chez vous.",
    items=[("drop", "Traitement hydrofuge de façade", "Le traitement hydrofuge de façade limite l'eau que le mur absorbe. Tonio vous dit si votre crépi ou votre pierre en a besoin."),
           ("sprout", "Traitement anti-mousse de façade", "Un traitement anti-mousse sur la façade limite le retour des mousses et des traces vertes, surtout sur les murs exposés au nord."),
           ("layers", "Hydrofuge pour façade : crépi ou pierre", "Le choix du traitement dépend du support. Tonio regarde le mur avant de proposer quoi que ce soit, et vous décidez."),
           ("shield-check", "Reprise gratuite", "Un défaut apparaît sur la zone traitée ? Tonio revient la reprendre gratuitement.")]),
   dict(t="Prix, tarif et devis de nettoyage de façade",
    p="<strong>Devis gratuit</strong>, établi sur place après examen de la façade. Le prix annoncé est le prix payé.",
    items=[("search", "Ce qui fait le prix d'un nettoyage de façade", "La surface, la hauteur, le support, l'état d'encrassement et le traitement choisi. Le prix se fixe sur ce que Tonio voit, pas au téléphone."),
           ("check", "Devis nettoyage de façade gratuit", f"Remplissez le formulaire ou appelez le {TEL} : le devis de nettoyage de façade est gratuit et sans engagement. Vous le signez quand vous voulez."),
           ("shield-check", "Un prix qui ne grossit pas", "Le tarif écrit sur le devis est celui que vous payez. Si Tonio découvre autre chose sur le mur, il vous envoie la photo et vous décidez, par écrit."),
           ("pin", "Un artisan à proximité", "Basé à Boucau, Tonio couvre Bayonne, Anglet, Biarritz, Bidart, Saint-Jean-de-Luz et le Sud-Landes : un artisan du coin, pas une plateforme.")]),
  ],
 ),
 # ===================== NOUVELLES PAGES (relance Google Ads nov. 2026) =====================
 # Groupe 1 — Couvreur / Fuite / Urgence : LP dédiée avec "couvreur" en H1 et dans tout le corps,
 # pour remonter le score de qualité des mots-clés "couvreur [ville]" (QS 1-2 sur l'ancienne /urgence).
 dict(
  out='couvreur/index.html', path='/couvreur/',
  # Positionnement B de l'analyse de marché du 16/11/2026 (analyses-marche/tonio-renov/RAPPORT.md) :
  # photos avant/après de SON toit, prix du devis tenu, reprise si défaut, pas de vendeur.
  title="Couvreur Bayonne, Anglet, Biarritz, Boucau : fuite et réparation de toiture · Tonio Rénov'",
  desc="Couvreur à Boucau pour Bayonne, Anglet et Biarritz : fuite, tuile cassée, gouttière. Intervention sous 24 h, réparation garantie à vie. Photos avant/après, garantie décennale.",
  img='/roof.jpg', pos='60% 40%', crop='40% 70%', alt="Couvreur sur toiture en tuiles canal, intervention Tonio Rénov' sur la Côte Basque",
  # 07/12/2026 (Emrick, niveau de qualité) : le H1 porte la recherche « couvreur Bayonne / fuite / réparation toiture ».
  h1="<span class='h1-l'>Couvreur à Bayonne</span><span class='h1-sub'>Fuite et réparation de toiture</span><span class='h1-offre'><mark class='h1-prix'>Intervention sous 24&nbsp;h, 7j/7</mark></span>",
  h1_label="Couvreur à Bayonne, fuite et réparation de toiture : intervention sous 24 h, 7j/7", ring_hero=True, form_titre_carte=True, h1_justif=True,
  sub="",
  ghost="Appeler",
  avis='7', rev_sum='7 avis Google', rarete=False, marquee=True,
  proof=[("image", "Photos avant/après"), ("clock", "Intervention sous 24 h"), ("shield-check", "Réparation garantie à vie"), ("shield", "Garantie décennale")],
  offre_note="Réparation garantie à vie",
  # 23/11 : réparations uniquement, + 3 photos envoyées par Emrick (noue zinc, écran sous-toiture refait).
  ring=[("img/ring/toiture-noue-zinc.jpg", "Noue en zinc et tuiles reprises par Tonio"), ("img/ring/toiture-reparation-ecran.jpg", "Réparation en cours : écran sous-toiture et liteaux neufs"),
        ("img/ring/toiture-faitage.jpg", "Faîtage et tuiles repris par Tonio"), ("img/ring/toiture-reparation-egout.jpg", "Tuiles déposées pour reprendre l'écran sous-toiture"),
        ("img/ring/toiture-refection.jpg", "Tuiles reposées par Tonio sur un écran sous-toiture"), ("img/ring/toiture-chantier.jpg", "Tonio sur une toiture de la Côte Basque")],
  band=[("image", "Photos avant/après", "envoyées le jour même"), ("check", "Prix du devis tenu", "rien en plus sans votre accord"),
        ("shield-check", "Garantie à vie", "sur la réparation"), ("shield", "Décennale + RC Pro", "artisan assuré"),
        ("home", "Artisan depuis 2009", "basé à Boucau")],
  signs=dict(t="Ce que vous ne voyez pas depuis le jardin",
    p="Vu d'en bas, un toit a souvent l'air en bon état. <strong>Là-haut, Tonio prend en photo ce qui laisse passer l'eau</strong> et vous le montre avant de chiffrer. Vous savez ce qui est abîmé, et ce qui ne l'est pas.",
    items=[("drop", "Fuite ou infiltration", "Taches au plafond, auréoles, humidité dans les combles : votre couvreur cherche d'où vient l'eau avant que la charpente souffre. Bâchage d'urgence si la pluie approche."),
           ("layers", "Tuiles déplacées ou cassées", "Après un coup de vent, des tuiles glissent ou se fendent. Tonio contrôle tout le toit, pas seulement le coin que vous voyez."),
           ("sprout", "Mousse qui soulève les tuiles", "Laissée en place, la mousse décolle les tuiles et garde l'humidité. On la traite avant que ça devienne une grosse réparation."),
           ("waves", "Faîtage, gouttière, solins fatigués", "Mortier qui s'effrite, gouttière qui déborde, solin de cheminée qui bâille : ce sont souvent eux qui laissent passer l'eau. Tonio les reprend avant l'hiver.")]),
  method_steps=[("Vous appelez Tonio", "Vous lui décrivez ce que vous voyez. Il passe chez vous rapidement, souvent le soir même ou le lendemain."),
                ("Photos et devis", "Tonio monte, prend en photo tuiles, faîtage, gouttières et solins, vous montre les photos et vous donne un prix sur place."),
                ("Réparation", "Il répare ce qui laisse passer l'eau, pas plus. S'il découvre autre chose, il vous envoie la photo et vous décidez."),
                ("Photos après", "Contrôle tuile par tuile, chantier nettoyé, et les photos après vous arrivent le jour même.")],
  real=dict(t="Ce que Tonio vous promet, noir sur blanc", items=[
    "Les photos avant/après de votre toit, envoyées le jour même",
    "Le prix du devis est le prix que vous payez. Rien en plus sans votre accord écrit",
    "La fuite revient ? La réparation est garantie à vie : Tonio revient la reprendre gratuitement",
    "Pas de vendeur : Tonio vient, chiffre et répare lui-même",
    "Une réparation suffit ? Il vous le dit, photos à l'appui, au lieu de vous vendre une toiture neuve",
    "Un seul numéro, du devis jusqu'après les travaux"]),
  reviews=tous_avis('g_vp', 'g_ml', 'g_m'), gal_t="Nos dernières réparations de toiture",
  # 07/12/2026 : la promesse est l'intervention sous 24 h ; « rappel sous 24 h » l'affaiblissait.
  cartes_sans_pied=True, merci="Merci ! Tonio vous rappelle rapidement et intervient sous 24&nbsp;h, 7j/7.", note_rappel="Tonio vous rappelle lui-même rapidement et intervient sous 24 h, 7j/7",
  form=dict(t="Une intervention sous 24 h", sub="<strong>30 secondes</strong>, sans engagement. Tonio vous rappelle rapidement et <strong>intervient sous 24&nbsp;h, 7j/7</strong>",
    t2="Intervention sous 24 h, Tonio vous rappelle", q1="Quel est votre besoin ?", q_coord="Où Tonio peut vous rappeler ?", rappel="de l’<mark>intervention sous 24&nbsp;h</mark>",
    # 19/11 (Emrick) : « Quel type de toiture ? » retiré.
    etapes=[('probleme', "Quel est votre besoin ?", [("Fuite active / infiltration", "Fuite / infiltration", "drop"), ("Tuiles déplacées / cassées", "Tuiles déplacées / cassées", "layers"), ("Faîtage ou solins à reprendre", "Faîtage / solins", "waves"), ("Contrôle complet de toiture", "Contrôle complet", "search")]),
            ('delai', Q_DELAI, O_DELAI)],
    o1=[("Fuite active / infiltration", "Fuite / infiltration", "drop"), ("Tuiles déplacées / cassées", "Tuiles déplacées / cassées", "layers"), ("Faîtage ou solins à reprendre", "Faîtage / solins", "waves"), ("Contrôle complet de toiture", "Contrôle complet", "search")],
    q2="Quel type de toiture avez-vous ?", o2=OPT_TOIT, q3="Surface approximative de la toiture ?", o3=OPT_SURF),
  faq=[("Je vais vraiment voir les photos de mon toit ?", "Oui. Tonio prend votre toit en photo avant de commencer et une fois le travail fini, puis vous les envoie par SMS ou WhatsApp. Vous voyez ce qui a été fait sans monter sur l'échelle."),
       ("Le prix peut-il changer pendant les travaux ?", "Le prix du devis est celui que vous payez. Si Tonio découvre autre chose une fois sur le toit, il vous envoie la photo et vous décidez. Rien n'est fait en plus sans votre accord écrit."),
       ("Et si la fuite revient ?", "Appelez Tonio. La réparation est garantie à vie : si la fuite qu'il a réparée revient, il revient la reprendre gratuitement."),
       ("Vous intervenez en urgence en cas de fuite ?", "Oui, 7 jours sur 7 : les fuites passent en priorité. Tonio vous rappelle et intervient sous 24 h, 7j/7, à Bayonne, Anglet, Biarritz et sur toute la Côte Basque."),
       ("Vous êtes couvreur ou vous sous-traitez ?", "Tonio est couvreur et travaille lui-même. Pas de commercial, pas de sous-traitance : celui qui monte sur votre toit est celui qui a fait le devis."),
       ("Vous refaites aussi les toitures complètes ?", "Oui, Tonio fait aussi la réfection complète de toiture. Mais il commence par regarder ce qui peut être réparé : photos à l'appui, vous savez si une réparation suffit avant de parler de toiture neuve."),
       ("Comment choisir un couvreur près de chez moi ?", "Demandez un devis écrit fait sur place après inspection, l'attestation d'assurance décennale et des photos du toit avant et après, puis lisez les avis Google. Chez Tonio Rénov', vous avez les quatre : devis gratuit, décennale, photos envoyées le jour même et avis Google à 5/5."),
       ("Quelles garanties avez-vous ?", "Garantie décennale et assurance RC Pro sur tous les travaux, et la réparation garantie à vie : si la fuite réparée revient, Tonio revient gratuitement.")],
  # 01/12/2026 (audit niveau de qualité) : FAQ_ZONE retirée de cette page, les villes sont écrites en clair
  # dans la 1re section de _src/seo/couvreur.json.
  cta=dict(t="Une fuite réparée sous 24 h, et garantie à vie", p="Tonio monte, prend les photos et vous donne <strong>un prix qu'il tient</strong>."),
  # 01/12/2026 : l'ancienne clé seo=[…] (texte bourré de mots-clés, jamais rendu car seo/couvreur.json la remplace)
  # est supprimée. Les sections du bas de cette page s'écrivent UNIQUEMENT dans _src/seo/couvreur.json.
 ),
 dict(
  out='refection-toiture/index.html', path='/refection-toiture/',
  # Nouvelle page du 18/11/2026 : groupe d'annonces « Réfection total toiture ». Tonio fait la réfection complète
  # et la toiture neuve. Brèche : la peur n°1 des gros chantiers est le devis qui grossit (« tout refaire, même la
  # charpente ») -> le prix du devis est le prix payé, photos à chaque étape, il vérifie d'abord si une réparation suffit.
  # 01/12/2026 (audit niveau de qualité) : title et desc NON RENDUS, remplacés au build par "title" et "desc" de
  # _src/seo/refection-toiture.json. Valeurs recopiées ici seulement pour rester cohérentes si le JSON disparaît.
  title="Charpentier couvreur à Bayonne, réfection toiture · Tonio Rénov'",
  desc="Entreprise de rénovation de toiture à Boucau : charpente, couverture ou toiture complète à Bayonne, Anglet, Biarritz. Devis gratuit, −30 % ce mois-ci.",
  # 01/12 (C2) : alt neutre, la provenance de roof.jpg n'est pas documentée dans CREDITS.md.
  img='/roof.jpg', pos='58% 40%', crop='50% 60%', alt="Toiture en tuiles canal sur la Côte Basque",
  # 07/12/2026 (Emrick, niveau de qualité) : le H1 porte la recherche « réfection toiture » ; le −30 % passe sous le titre (accroche).
  # 08/12/2026 (Emrick) : H1 = mot-clé principal du groupe, « entreprise rénovation toiture » (102 impressions). « Charpentier »
  # sort du H1 (groupe Charpentier couvreur depuis le 07/12) ; « réparation » aussi (exclue du groupe, va à Fuite).
  # ⚠ Les retouches du 07/12 (ancres, barre bleue, cadre −30 %) ont été faites directement dans Potentieel site/tonio-renov,
  # pas ici : NE PAS relancer ce build sans les reporter d'abord.
  h1="<span class='h1-l'>Entreprise de rénovation de toiture</span><span class='h1-sub'>Réfection ou toiture neuve à Bayonne</span>", h1_justif=True,
  accroche="−30&nbsp;%&nbsp;sur&nbsp;le&nbsp;devis&nbsp;ce&nbsp;mois-ci", cartes_sans_pied=True,
  # 30/11 (Emrick) : « Artisan charpentier couvreur / Réparation, construction ou rénovation », bouton « Appeler »,
  # petites lignes centrées sous le bouton (proof_centre) + « Intervention dans toute la Côte Basque ».
  # 23/11 (Emrick) : « Artisan couvreur » en 1re ligne, pour les gens venus de « couvreur… » ou « toiture neuve ».
  h1_label="Entreprise de rénovation de toiture : réfection ou toiture neuve à Bayonne", ring_hero=True, form_titre_carte=True, proof_centre=True,
  sub="",
  ghost="Appeler",
  avis='7', rev_sum='7 avis Google', rarete=False, marquee=True,
  proof=[("tools", "Charpente et couverture"), ("check", "Prix du devis tenu"), ("shield-check", "Garantie décennale"), ("pin", "Intervention dans toute la Côte Basque")],
  offre_mois=True,
  # 23/11 : mêmes photos que la galerie du bas, charpente comprise.
  ring=[("img/ring/charpente-interieure.jpg", "Charpente bois neuve, vue de l'intérieur"), ("img/ring/toiture-couverture-neuve.jpg", "Couverture neuve en tuiles et faîtage"),
        ("img/ring/toiture-refection.jpg", "Réfection de toiture en cours par Tonio : écran sous-toiture, liteaux et tuiles neuves"), ("img/ring/charpente-preau.jpg", "Charpente bois d'une construction neuve"),
        ("img/ring/toiture-pose-tuiles-neuves.jpg", "Pose de tuiles neuves sur liteaux et écran"), ("img/ring/toiture-faitage.jpg", "Faîtage repris sur une toiture en tuiles neuves"),
        ("img/ring/toiture-refaite-rives.jpg", "Toiture refaite : tuiles, faîtage et rives"), ("img/ring/toiture-chantier.jpg", "Tonio sur une toiture de la Côte Basque")],
  # 01/12/2026 (audit niveau de qualité) : clés NON RENDUES vidées. band (caché par ring_hero) et seo (remplacé par
  # _src/seo/refection-toiture.json) sont supprimés ; signs, method_steps, real et cta restent vides car render() les
  # lit, mais rien n'en sort dans la page. Elles contenaient « reprise gratuite si défaut », promesse NON validée.
  # Le contenu de signs est repris en texte visible dans la dernière section du JSON (« Les signes d'une toiture à refaire »).
  # Les sections du bas de cette page s'écrivent UNIQUEMENT dans _src/seo/refection-toiture.json.
  signs=dict(t="", items=[]), method_steps=[], real=dict(t="", items=[]), cta=dict(t="", p=""),
  reviews=tous_avis('g_vp', 'g_lpp', 'g_m'), gal_t="Nos dernières toitures et charpentes refaites",
  # 24/11 : formulaire court (prénom + téléphone). Les anciennes questions (q1, o1, q2, o2, q3, o3, etapes) ne sont plus lues.
  # 07/12/2026 : hors urgence, la promesse est « rappel et visite sous 24 h » (jamais « intervention sous 24 h » ni « 7j/7 » ici).
  merci="Merci ! Tonio vous rappelle et passe voir le toit sous 24&nbsp;h, puis vous remet le devis.", note_rappel="Tonio vous rappelle lui-même et passe voir le toit sous 24 h",
  form=dict(t="Profitez des −30&nbsp;%", sub="<strong>30 secondes</strong>, sans engagement. Tonio vous rappelle et <strong>passe voir le toit sous 24&nbsp;h</strong>",
    t2="Profitez des −30&nbsp;%, Tonio vous rappelle", q_coord="Où Tonio peut vous rappeler ?", rappel="des <mark>−30&nbsp;% sur le devis</mark>"),
  # 01/12/2026 (audit niveau de qualité, B1/A4) : 8 questions propres à la page, toutes visibles. Doublons avec les
  # sections du bas retirés, « reprise gratuite » retirée (non validée), communes écrites en phrases (FAQ_ZONE retirée).
  # Ces 8 questions alimentent aussi le JSON-LD FAQPage (jsonld()).
  faq=[("Comment marchent les −30 % ce mois-ci ?", "Pour toute demande envoyée avant la fin du mois, Tonio retire 30 % du montant de son devis. La remise est écrite sur le devis, et le prix remisé est celui que vous payez. La visite et le devis restent gratuits, sans engagement."),
       ("Réfection ou rénovation de toiture : quelle différence ?", "Une réfection, c'est refaire toute la couverture : dépose des tuiles, liteaux et écran neufs, tuiles neuves, faîtage. Une rénovation peut être partielle : un pan de toit, le faîtage, la zinguerie ou quelques pièces de charpente. Tonio monte voir le toit et vous dit laquelle des deux il vous faut, photos à l'appui."),
       ("Le prix du devis peut-il changer pendant la réfection de la toiture ?", "Non, le prix du devis est celui que vous payez. Si Tonio découvre autre chose une fois la couverture déposée, il vous envoie la photo et vous décidez. Rien n'est fait en plus sans votre accord écrit."),
       ("Combien de temps dure une réfection de toiture ?", "Ça dépend de la surface, de l'accès au toit et de l'état de la charpente. Tonio vous donne la durée prévue sur place, au moment du devis, pour que vous puissiez vous organiser."),
       ("Vais-je voir des photos de mon toit ?", "Oui. Tonio photographie votre toit avant, pendant et après le chantier, et vous envoie les photos. Vous voyez l'ancienne couverture, l'état de la charpente et le travail fini sans monter à l'échelle."),
       ("Est-ce Tonio qui fait les travaux ?", "Oui. Tonio fait la charpente et la couverture lui-même, sans commercial ni sous-traitant. Celui qui monte sur votre toit est celui qui a fait le devis."),
       ("Quelles garanties avez-vous ?", "Les travaux de charpente et de couverture sont couverts par la garantie décennale et l'assurance RC Pro de Tonio Rénov'. L'attestation d'assurance se demande avec le devis, comme pour toute entreprise du bâtiment."),
       ("Jusqu'où vous déplacez-vous ?", "Tonio part de Boucau. Côté Pays basque, il intervient à Bayonne, Anglet, Biarritz, Bidart, Guéthary, Saint-Jean-de-Luz, Hendaye, Urrugne, Arbonne et Arcangues. Côté Landes, à Tarnos, Ondres, Saint-Martin-de-Seignanx, Labenne et Capbreton.")],
  # Paragraphe du pied de page propre à cette page (le texte commun parle aussi de façade et de peinture).
  foot_p="Tonio Rénov', artisan charpentier couvreur à Boucau depuis 2009 : réfection et rénovation de toiture, charpente et toiture neuve à Bayonne, Anglet, Biarritz et dans le Sud-Landes. Devis gratuit, garantie décennale.",
  # Sections de contenu sous la zone : uniquement dans _src/seo/refection-toiture.json (ancienne clé seo=[…] supprimée le 01/12).
 ),
 # Groupe 2 — Zinguerie / Faîtage : panier moyen 1500-4000 €, saison pré-hiver + post-tempête.
 dict(
  out='zinguerie/index.html', path='/zinguerie/',
  title="Zinguerie à Bayonne — gouttières, faîtage, solins · Tonio Rénov'",
  desc="Zinguerie sur la Côte Basque : pose de gouttières zinc ou alu, reprise de faîtage, solins de cheminée. Artisan zingueur local, devis gratuit, garantie décennale.",
  img='/roof.jpg', pos='52% 45%', crop='48% 68%', alt="Faîtage et gouttières zinc sur toiture tuiles, zinguerie Tonio Rénov'",
  h1="Gouttières, faîtage, solins ?<br><mark>Tonio Rénov' les refait.</mark>",
  sub="<strong>Zinguerie à Bayonne, Anglet, Boucau</strong> : pose de gouttières zinc ou alu, reprise de faîtage au mortier, solins de cheminée étanches. Artisan zingueur local, on fixe au lieu de rafistoler. Garantie décennale.",
  ghost="Appeler Tonio", last_trust=("clock", "Avant la tempête", "devis sous 24h"),
  signs=dict(t="La zinguerie, c'est ce qui tient la toiture pendant l'hiver",
    p="Ce qui lâche d'abord en tempête, ce n'est presque jamais la tuile — c'est la <strong>gouttière</strong>, le <strong>faîtage</strong>, le <strong>solin de cheminée</strong>. Trois points de zinguerie qui, bien repris, évitent 90 % des infiltrations.",
    items=[("waves", "Gouttière qui déborde ou fuit", "Débris, pente qui s'est faussée, soudure fatiguée : la gouttière lâche d'abord. Zinguerie à reprendre, pas à rafistoler."),
           ("layers", "Faîtage qui s'effrite", "Mortier qui part en poussière, tuiles de faîte qui bougent : première zone d'envol en coup de vent."),
           ("home", "Solin de cheminée fatigué", "Bavettes zinc décollées, mortier fissuré autour du conduit : par là l'eau entre et file dans la charpente."),
           ("drop", "Chéneau qui déborde", "Un chéneau mal pentu stagne l'eau et finit par la laisser passer sous les tuiles. Zinguerie à repenser proprement.")]),
  method_steps=[("Vous nous appelez", "Décrivez votre zinguerie — gouttière, faîtage, solin — on cale une visite gratuite rapidement."),
    ("Diagnostic zinguerie", "On monte, on regarde l'état réel du zinc et du mortier, devis détaillé sous 24h."),
    ("Pose zinguerie", "Gouttières zinc ou alu posées à l'ancienne, faîtage repris au mortier bâtard, solins étanchés."),
    ("Contrôle final", "Test d'écoulement, vérification des fixations, nettoyage du chantier avant de repartir.")],
  real=dict(t="Zinguerie refaite dans les règles, pas rafistolée", items=["Pose de gouttières zinc ou aluminium soignée", "Reprise de faîtage au mortier bâtard, pas au silicone", "Solins cheminée refaits, bavettes zinc neuves", "Chantier couvert par la garantie décennale"]),
  reviews=['julien', 'pierre', 'marie'],
  form=dict(t="Votre devis zinguerie en 6 questions", sub="<strong>30 secondes</strong>, sans engagement — on vous rappelle <strong>sous 24h</strong>",
    t2="Recevez votre devis zinguerie", q1="Qu'est-ce qu'il faut reprendre ?",
    o1=[("Gouttières à remplacer / à poser", "Gouttières à (re)poser", "waves"), ("Faîtage à reprendre", "Faîtage à reprendre", "layers"), ("Solin de cheminée fuyant", "Solin cheminée", "home"), ("Je ne sais pas, à évaluer", "À évaluer sur place", "help")],
    q2="Quel type de toiture avez-vous ?", o2=OPT_TOIT, q3="Surface approximative de la toiture ?", o3=OPT_SURF),
  faq=[("Zinc ou aluminium pour les gouttières ?", "Le zinc tient 40-50 ans sur la Côte Basque, l'alu entre 20-30 ans et coûte moins cher au départ. On vous explique les deux options sur place en fonction de votre toiture et de l'exposition aux embruns."),
       ("Pourquoi reprendre le faîtage avant l'hiver ?", "C'est la zone qui prend le vent en premier. Un faîtage dont le mortier s'effrite finit par soulever une tuile de faîte au prochain coup de vent — ensuite c'est l'eau qui s'infiltre sous toute la toiture."),
       ("Vous reprenez au mortier ou au silicone ?", "Au mortier bâtard, comme le vrai métier. Le silicone sur un faîtage, c'est du dépannage de 2-3 ans, pas une reprise de zinguerie."),
       FAQ_GARANTIE,
       FAQ_ZONE],
  cta=dict(t="Une zinguerie refaite tient 30 ans", p="<strong>Devis gratuit sous 24h</strong> — avant la prochaine tempête."),
 ),
 # Groupe 3 — Peinture intérieure : panier 1500-5000 €, saison 100% hiver (chantier intérieur).
 dict(
  out='peinture-interieure/index.html', path='/peinture-interieure/',
  # 20/11/2026 : les retouches faites à la main dans peinture-interieure/index.html (hero modèle B, formulaire,
  # FAQ) sont reportées ici : la page est de nouveau générée comme les autres (plus besoin de peinture_main.py).
  # 01/12/2026 (audit niveau de qualité) : title et desc identiques à _src/seo/peinture-interieure.json (c'est le JSON qui fait foi).
  title="Peintre en bâtiment à Bayonne, Anglet, Biarritz · Tonio Rénov'",
  desc="Artisan peintre en bâtiment à Bayonne, Anglet, Biarritz et Boucau : peinture intérieure, devis gratuit sur place, prix ferme et −30 % sur le devis ce mois-ci.",
  img='/img/galerie-real-peinture-sejour.jpg', pos='50% 30%', crop='30% 58%', alt="Séjour à moulures repeint par Tonio Rénov' à Anglet",
  h1="<span class='h1-l'>Artisan peintre Côte Basque</span><span class='h1-sub'>Reprise, neuf ou rénovation</span><span class='h1-offre'><mark class='h1-prix'>−30&nbsp;%&nbsp;ce&nbsp;mois-ci</mark></span>",
  h1_label="Artisan peintre sur la Côte Basque, peinture intérieure en reprise, neuf ou rénovation : −30 % sur le devis ce mois-ci", ring_hero=True, form_titre_carte=True,
  sub="",
  ghost="Appeler",
  avis='7', rev_sum='7 avis Google', rarete=False, marquee=True,
  proof=[("shield-check", "Garantie décennale"), ("shield", "Meubles protégés"), ("check", "Matériaux de qualité")],
  offre_mois=True,
  # 23/11 (Emrick) : gardées salon à moulures, dressing, chambre bleu clair ; retirées séjour et chambre avant/après ; + 7 chantiers.
  ring=[("img/ring/peinture-cheminee.jpg", "Mur de cheminée peint en anthracite"), ("img/ring/peinture-sejour.jpg", "Salon à moulures repeint par Tonio"),
        ("img/ring/peinture-soubassement-vert.jpg", "Soubassement, porte et escalier peints en vert"), ("img/ring/peinture-bleu.jpg", "Tonio peint une chambre en bleu clair"),
        ("img/ring/peinture-appartement-blanc.jpg", "Appartement entièrement repeint en blanc"), ("img/ring/peinture-mur-vert.jpg", "Mur de salon repeint en vert sauge"),
        ("img/ring/peinture-dressing.jpg", "Dressing et murs repeints par Tonio"), ("img/ring/peinture-couloir-bleu.jpg", "Couloir avec un mur bleu canard"),
        ("img/ring/peinture-salle-de-bain.jpg", "Salle de bain, mur repeint en terracotta"), ("img/ring/peinture-salon-creme.jpg", "Salon repeint en crème"),
        ("img/ring/peinture-chambre-apres.jpg", "La même chambre après le passage de Tonio : mur bleu et parquet", "Après"), ("img/ring/peinture-chambre-avant.jpg", "Chambre avant les travaux de peinture", "Avant")],
  band=[("check", "Devis gratuit", "sur place")],
  signs=dict(t="", p="", items=[]),
  method_steps=[],
  real=dict(t="", items=[]),
  reviews=tous_avis('g_lpp', 'g_me', 'g_m'), gal_t="Nos chantiers de peinture intérieure sur la Côte Basque",
  form=dict(t="Profitez des −30&nbsp;%", sub="<strong>30 secondes</strong>, sans engagement. Tonio vous rappelle lui-même <strong>sous 24h</strong> pour caler la visite et le devis gratuit.",
    t2="Profitez des −30&nbsp;%, Tonio vous rappelle", q1="Dans quel état sont les murs ?", q_coord="Où Tonio peut vous rappeler ?", rappel="des <mark>−30&nbsp;% sur le devis</mark>",
    etapes=[('toiture', "Dans quel état sont les murs ?", [("Peinture ancienne à refaire", "Peinture ancienne", "roller"), ("Murs abîmés, fissures à reboucher", "Murs abîmés", "crack"), ("Support neuf (plâtre, enduit frais)", "Support neuf", "layers"), ("Je ne sais pas, à évaluer", "À évaluer sur place", "help")]),
            ('delai', Q_DELAI, O_DELAI)], domaine="Peinture intérieure",
    o1=[], q2="", o2=[], q3="", o3=[]),
  # 01/12/2026 (audit B1) : 8 questions, toutes visibles sur mobile, sans doublon avec les sections du bas
  # (« pièce par pièce » est dans la carte « Quelles pièces peindre ? », les villes dans la section carte).
  faq=[("Comment marchent les −30 % ?", "Pour toute demande faite avant la fin du mois, Tonio retire 30 % du montant de son devis. Le prix remisé est écrit noir sur blanc sur le devis, et c'est celui que vous payez."),
       ("Le devis de peintre est-il gratuit ?", "Oui. Tonio vient voir les pièces chez vous et vous laisse un devis gratuit et sans engagement. Vous le signez quand vous voulez, ou pas."),
       ("Le prix peut-il changer pendant les travaux ?", "Le prix du devis est celui que vous payez. Si Tonio découvre un mur plus abîmé que prévu, il vous le montre et vous décidez. Rien n'est fait en plus sans votre accord écrit."),
       ("Combien coûte la peinture d'une pièce ?", "Ça dépend de la surface, de l'état des murs et de la finition. Tonio passe voir la pièce et vous donne le prix dans un devis peinture gratuit, avant les travaux, avec les 30 % de remise du mois déjà déduits."),
       ("Combien de couches posez-vous ?", "Sur un support préparé : une sous-couche + deux couches de finition. C'est ce qui donne un rendu uniforme qui tient dans le temps, pas une seule couche qu'on repose dans 2 ans."),
       ("Vous bougez les meubles ?", "Pour une pièce vide, on prépare tout. Pour une pièce habitée, on protège les meubles sur place et on travaille autour — ou on les déplace ensemble si vous préférez."),
       ("Quelles peintures utilisez-vous ?", "Peintures professionnelles Tollens, en finition mate, satinée ou veloutée selon la pièce. On vous explique sur place laquelle convient à l'exposition et à l'usage."),
       ("Quelles garanties proposez-vous ?", "Garantie décennale et assurance RC Pro sur tous les travaux. Un défaut de finition (trace, coulure, reprise visible) est repris gratuitement.")],
  cta=dict(t="Un intérieur refait, c'est l'hiver qui change", p="<strong>Devis gratuit sous 24h</strong>, aucun engagement."),
  # 01/12/2026 : textes du gabarit adaptés à la peinture (zone et pied de page parlaient de toiture et de façade).
  zone_lead="<strong>Artisan local</strong> : pas d'intermédiaire, pas de sous-traitance. Tonio peint lui-même chez vous, de Boucau à Bayonne, Anglet et Biarritz, jusqu'à Hendaye et Capbreton.",
  foot_tag="Peinture, toiture &amp; façade · Boucau",
  foot_txt="Artisan basé à Boucau depuis 2009 : peinture intérieure, toiture et façade à Bayonne, Anglet, Biarritz, sur la Côte Basque et dans le Sud-Landes. Devis gratuit, rappel sous 24 h, garantie décennale.",
  # 01/12/2026 : ancien bloc seo=[…] supprimé (jamais rendu, le JSON existe ; il contenait « RGE » et « 23 avis », interdits).
  # Les sections du bas s'écrivent UNIQUEMENT dans _src/seo/peinture-interieure.json.
 ),
 dict(
  out='devis/index.html', path='/devis/',
  # Page généraliste du 18/11/2026 (Emrick) : cible commune des liens annexes de toute la campagne
  # « TONIO Hiver 26-27 » (#1 à #6). Pas une prestation : « je veux contacter l'artisan, une visite, un devis ».
  title="Tonio Rénov' : toiture, façade et peinture à Bayonne, Anglet, Biarritz · devis gratuit",
  desc="Toiture, façade, peinture : Tonio s'occupe de tout à Bayonne, Anglet, Biarritz et Boucau. Devis gratuit sur place, rappel sous 24 h, prix du devis tenu, offres du moment.",
  img='/roof.jpg', pos='55% 40%', crop='50% 60%', alt="Toiture en tuiles canal sur la Côte Basque, travaux par Tonio Rénov'",
  h1="<span class='h1-l'>Tonio Rénov' s'occupe de tout</span><span class='h1-sub'>Couverture, façade et peinture</span><span class='h1-offre'><mark class='h1-prix'>Profitez&nbsp;des&nbsp;offres&nbsp;du&nbsp;moment</mark></span>", h1_justif=True,
  h1_label="Tonio Rénov' s'occupe de tout : couverture, façade et peinture, profitez des offres du moment", ring_hero=True, form_titre_carte=True,
  sub="",
  ghost="Appeler Tonio",
  avis='7', rev_sum='7 avis Google', rarete=False, marquee=True,
  proof=[("check", "Devis gratuit"), ("phone", "Rappel sous 24 h"), ("shield-check", "Prix du devis tenu"), ("shield", "Garantie décennale")],
  band=[("check", "Devis gratuit", "sur place")],
  fond='marine',
  ring=[("img/ring/toiture-refection.jpg", "Réfection de toiture par Tonio"), ("img/ring/facade-basque.jpg", "Façade basque après travaux"),
        ("img/ring/peinture-sejour.jpg", "Séjour repeint par Tonio"), ("img/ring/toiture-mousse-apres.jpg", "Toiture après démoussage et traitement hydrofuge"),
        ("img/ring/facade-nettoyage.jpg", "Nettoyage de façade en cours"), ("img/ring/peinture-bleu.jpg", "Peinture intérieure réalisée par Tonio")],
  signs=dict(t="", p="", items=[]),
  method_steps=[],
  real=dict(t="", items=[]),
  reviews=tous_avis('g_ml', 'g_mf', 'g_lpp', 'g_vp', 'g_mj'),
  form=dict(t="Profitez des offres du moment", sub="<strong>30 secondes</strong>, sans engagement. Tonio vous rappelle <strong>sous 24h</strong>",
    t2="Profitez des offres du moment, Tonio vous rappelle", q1="Quel est votre besoin ?", q_coord="Où Tonio peut vous rappeler ?", rappel="des <mark>offres du moment</mark>",
    etapes=[('probleme', "Quel est votre besoin ?", [("Toiture : fuite, réparation, réfection", "Toiture", "home"), ("Nettoyage de toiture ou de façade", "Nettoyage toit ou façade", "sprout"), ("Ravalement de façade", "Ravalement de façade", "layers"), ("Peinture intérieure", "Peinture intérieure", "roller")]),
            ('delai', Q_DELAI, O_DELAI)],
    o1=[], q2="", o2=[], q3="", o3=[]),
  faq=[("Quelles sont les offres du moment ?", "Démoussage + traitement hydrofuge de toiture à 9 € le m² au lieu de 17 € le m². −30 % sur le devis ce mois-ci pour une réfection de toiture, un ravalement, un nettoyage de façade ou une peinture intérieure. Fuite de toiture réparée : si elle revient dans les 2 ans, Tonio revient la reprendre gratuitement."),
       ("Le devis est-il gratuit ?", "Oui. Tonio vient voir chez vous avant de chiffrer et vous donne le prix sur place, dans un devis gratuit et sans engagement. Vous le signez quand vous voulez."),
       ("En combien de temps êtes-vous rappelé ?", "Tonio vous rappelle sous 24 h pour caler la visite. Pour une fuite de toiture, il intervient souvent sous 48 h sur Bayonne et la Côte Basque."),
       ("Le prix peut-il changer pendant les travaux ?", "Le prix du devis est celui que vous payez. Si Tonio découvre autre chose sur le chantier, il vous envoie la photo et vous décidez. Rien n'est fait en plus sans votre accord écrit."),
       ("Vous faites vraiment la toiture, la façade et la peinture ?", "Oui : réparation, nettoyage et réfection de toiture, nettoyage et ravalement de façade, peinture intérieure. Un seul artisan et un seul numéro pour tous vos travaux."),
       ("Vous êtes artisan ou vous sous-traitez ?", "Tonio travaille lui-même. Pas de commercial, pas de sous-traitance : celui qui vient chez vous et fait le devis est celui qui fait les travaux."),
       ("Vais-je voir des photos des travaux ?", "Oui. Tonio prend le chantier en photo avant de commencer et une fois le travail fini, puis vous les envoie. Vous voyez ce qui a été fait."),
       ("Quelles garanties avez-vous ?", "Garantie décennale et assurance RC Pro sur tous les travaux."),
       FAQ_ZONE],
  cta=dict(t="Tonio s'occupe de tout", p="Devis gratuit, rappel sous 24 h."),
  seo=[
   dict(t="Artisan toiture, façade et peinture à Bayonne, Anglet, Biarritz et Boucau",
    p="Tonio Rénov' est une entreprise basée à Boucau. <strong>C'est Tonio qui se déplace</strong> dans chaque ville, sans sous-traitance, pour chiffrer et faire vos travaux.",
    items=[("home", "Toiture", "Recherche de fuite et réparation, nettoyage et démoussage, traitement hydrofuge, réfection complète et toiture neuve.", "img/galerie-real-refection-toiture.jpg"),
           ("layers", "Façade", "Nettoyage de façade, traitement anti-mousse et hydrofuge, fissures, enduit, crépi et peinture de façade.", "img/galerie-real-facade-basque.jpg"),
           ("roller", "Peinture intérieure", "Murs, plafonds, pièce seule ou appartement complet, meubles protégés et chantier propre chaque soir.", "img/galerie-real-peinture-sejour.jpg"),
           ("check", "Devis gratuit sur place", f"Remplissez le formulaire ou appelez le {TEL} : Tonio vient voir, vous donne un prix sur place, et ce prix est celui que vous payez.", "img/ring/toiture-chantier.jpg")]),
  ],
 ),
]

# 02/12/2026 (Emrick) : la campagne « TONIO Hiver 26-27 PEINTURE » sépare deux intentions, chacune sa page.
#  /peinture-interieure-devis/   ← groupe « Devis peinture intérieure » (je veux un devis)
#  /peinture-interieure-artisan/ ← groupe « Artisan peinture intérieure » (je cherche un artisan, une entreprise)
# Même gabarit que /peinture-interieure/ (avis, photos, zone) ; seuls le hero, le formulaire, la FAQ et les
# sections du bas changent (sections dans _src/seo/peinture-interieure-devis.json et -artisan.json).
_PEINT = next(p for p in PAGES if p['out'] == 'peinture-interieure/index.html')
_FAQ_PEINT = dict(_PEINT['faq'])
PAGES += [
 dict(_PEINT,
  out='peinture-interieure-devis/index.html', path='/peinture-interieure-devis/',
  title="Devis peintre à Bayonne, Anglet, Biarritz · Tonio Rénov'",
  desc="Devis de peinture intérieure gratuit à Bayonne, Anglet, Biarritz et Boucau : Tonio vous rappelle sous 24 h, prix ferme et −30 % sur votre devis ce mois-ci.",
  # 07/12/2026 (Emrick, niveau de qualité) : le H1 porte la recherche « devis peinture intérieure » ; le −30 % passe sous le titre.
  h1="<span class='h1-l'>Devis peinture intérieure</span><span class='h1-sub'>à Bayonne et sur la Côte Basque</span><span class='h1-offre'><mark class='h1-prix'>Votre devis en 24&nbsp;h</mark></span>", h1_justif=True, topbar_bleu=True,
  h1_label="Devis peinture intérieure à Bayonne et sur la Côte Basque : votre devis en 24 h",
  accroche="−30&nbsp;%&nbsp;sur&nbsp;le&nbsp;devis&nbsp;ce&nbsp;mois-ci", cartes_sans_pied=True,
  merci="Merci ! Tonio vous rappelle et passe voir le chantier sous 24&nbsp;h.", note_rappel="Tonio vous rappelle lui-même et passe voir le chantier sous 24 h",
  foot_txt="Artisan basé à Boucau depuis 2009 : peinture intérieure, toiture et façade à Bayonne, Anglet, Biarritz, sur la Côte Basque et dans le Sud-Landes. Devis gratuit, rappel et visite sous 24 h, garantie décennale.",
  ghost="Appeler pour un devis",
  proof=[("check", "Devis gratuit"), ("shield-check", "Prix ferme"), ("shield", "Garantie décennale")],
  form=dict(_PEINT['form'], t="Recevez un devis gratuit", sub_haut="En laissant vos coordonnées",
            t2="Recevez un devis gratuit", sans_q_coord=True, envoyer="Recevoir mon devis"),
  faq=[("Le devis est-il vraiment gratuit ?", "Oui. La visite et le devis sont gratuits et sans engagement. Vous signez si le prix vous convient, sinon on en reste là."),
       ("Quand Tonio me rappelle-t-il ?", "Tonio vous rappelle et passe voir le chantier sous 24 h après votre appel ou votre demande, pour faire le devis."),
       ("Comment marchent les −30 % ?", "Toute demande de devis faite ce mois-ci a droit à 30 % de remise. Elle est déduite directement sur le devis, et vous payez le prix remisé."),
       ("Le prix du devis peut-il bouger ?", "Non. Le prix du devis est celui que vous payez. En cas d'imprévu, Tonio vous le montre, et rien ne s'ajoute sans votre accord écrit."),
       ("Pourquoi pas de prix au m² en ligne ?", "Deux murs de même surface ne demandent pas le même travail. Un mur sain se peint vite, un mur fissuré se prépare d'abord. Tonio chiffre après avoir vu."),
       ("Le devis comprend-il la préparation des murs ?", "Oui. Rebouchage, ponçage et sous-couche sont écrits sur le devis, avant les deux couches de finition."),
       ("Quelle peinture est prévue sur le devis ?", "Des peintures professionnelles Tollens. La finition, mate, satinée ou veloutée, se choisit avec vous selon la pièce."),
       ("Si je signe, qui fait les travaux ?", "Tonio lui-même, sans sous-traitance. Ses travaux sont couverts par la garantie décennale et l'assurance RC Pro.")],
  cta=dict(t="Votre devis de peinture, sans attendre", p="<strong>Rappel et visite sous 24&nbsp;h</strong>, devis gratuit et sans engagement."),
  zone_lead="<strong>Entreprise de peinture locale</strong> : le devis est fait par Tonio, qui peindra lui-même, de Boucau à Bayonne, Anglet et Biarritz, jusqu'à Hendaye et Capbreton.",
 ),
 dict(_PEINT,
  out='peinture-interieure-artisan/index.html', path='/peinture-interieure-artisan/',
  title="Artisan peintre à Bayonne, Anglet, Biarritz · Tonio Rénov'",
  desc="Votre artisan peintre à Bayonne, Anglet, Biarritz et Boucau : peinture intérieure en reprise, neuf ou rénovation, devis gratuit sur place, prix ferme et −30 % ce mois-ci.",
  # 07/12/2026 (Emrick, niveau de qualité) : le H1 porte la recherche « artisan peintre Bayonne » ; le −30 % passe sous le titre.
  h1="<span class='h1-l'>Artisan peintre à Bayonne</span><span class='h1-sub'>Peinture intérieure</span><span class='h1-offre'><mark class='h1-prix'>Reprise, neuf ou rénovation</mark></span>", h1_justif=True, topbar_bleu=True,
  h1_label="Artisan peintre à Bayonne, peinture intérieure : reprise, neuf ou rénovation",
  accroche="−30&nbsp;%&nbsp;sur&nbsp;le&nbsp;devis&nbsp;ce&nbsp;mois-ci", cartes_sans_pied=True,
  merci="Merci ! Tonio vous rappelle et passe voir le chantier sous 24&nbsp;h.", note_rappel="Tonio vous rappelle lui-même et passe voir le chantier sous 24 h",
  foot_txt="Artisan basé à Boucau depuis 2009 : peinture intérieure, toiture et façade à Bayonne, Anglet, Biarritz, sur la Côte Basque et dans le Sud-Landes. Devis gratuit, rappel et visite sous 24 h, garantie décennale.",
  ghost="Appelez-moi",
  form=dict(_PEINT['form'], t="Recevez un devis gratuit", sub_haut="En laissant vos coordonnées",
            t2="Recevez un devis gratuit", sans_q_coord=True, envoyer="Recevoir mon devis"),
  faq=[("Qui vient peindre chez moi ?", "Tonio, l'artisan qui a fait la visite et le devis. Pas de sous-traitance ni d'équipe que vous n'avez jamais vue."),
       ("Reprise, neuf ou rénovation : vous faites tout ?", "Oui : reprise d'une peinture ancienne, peinture sur support neuf (plâtre, enduit frais) et rénovation complète avec rebouchage et sous-couche."),
       ("Comment marchent les −30 % ?", _FAQ_PEINT["Comment marchent les −30 % ?"]),
       ("Le devis est-il gratuit ?", _FAQ_PEINT["Le devis de peintre est-il gratuit ?"]),
       ("Combien de couches posez-vous ?", _FAQ_PEINT["Combien de couches posez-vous ?"]),
       ("Vous bougez les meubles ?", _FAQ_PEINT["Vous bougez les meubles ?"]),
       ("Quelles peintures utilisez-vous ?", _FAQ_PEINT["Quelles peintures utilisez-vous ?"]),
       ("Quelles garanties proposez-vous ?", _FAQ_PEINT["Quelles garanties proposez-vous ?"])],
  cta=dict(t="Votre artisan peintre, du devis à la dernière couche", p="<strong>Devis gratuit sous 24h</strong>, aucun engagement."),
 ),
]

# 03/12/2026 (Emrick) : groupe d'annonces « Couvreur » à part dans « TONIO Hiver 26-27 TOITURE », copié du tunnel couvreur
# de Sud-Ouest Couverture (Jason). Les recherches « couvreur… » (couvreur + ville, artisan couvreur, entreprise de couverture,
# couvreur urgence…) ne savaient pas où aller entre Fuite et Réfection : elles ont leur page. Du mot-clé à la page, tout parle
# de couvreur : réparer, rénover, construire, avec l'offre de la réfection (−30 % sur le devis ce mois-ci).
# Gabarit = page réfection de Tonio (hero, anneau, avis, photos, zone, formulaire court). Sections du bas : _src/seo/couvreur-bayonne.json.
_REF_T = next(p for p in PAGES if p['out'] == 'refection-toiture/index.html')
_FUI_T = next(p for p in PAGES if p['out'] == 'couvreur/index.html')
PAGES.append(dict(_REF_T,
  out='couvreur-bayonne/index.html', path='/couvreur-bayonne/',
  topbar_bleu=True,
  title="Artisan couvreur Bayonne et Côte Basque · Tonio Rénov'",
  desc="Artisan couvreur zingueur à Boucau pour Bayonne, Anglet et Biarritz : réparation, rénovation, toiture neuve, urgence sous 24 h. −30 % sur le devis ce mois-ci.",
  alt="Toiture en tuiles canal sur la Côte Basque, couvreur Tonio Rénov'",
  # 07/12/2026 (Emrick, niveau de qualité) : le H1 porte la recherche « couvreur Bayonne » ; le −30 % passe sous le titre.
  h1="<span class='h1-l'>Couvreur à Bayonne</span><span class='h1-sub'>et sur toute la Côte Basque</span><span class='h1-offre'><mark class='h1-prix'>Réparer, rénover, construire</mark></span>", h1_justif=True,
  h1_label="Couvreur à Bayonne et sur toute la Côte Basque : réparer, rénover, construire",
  accroche="−30&nbsp;%&nbsp;sur&nbsp;le&nbsp;devis&nbsp;ce&nbsp;mois-ci", cartes_sans_pied=True,
  merci="Merci ! Tonio vous rappelle rapidement pour affiner le devis.", note_rappel="Tonio vous rappelle lui-même rapidement",
  ghost="Appeler le couvreur",
  proof=[("home", "Couvreur basé à Boucau"), ("check", "Prix du devis tenu"), ("image", "Photos avant/après"), ("shield", "Garantie décennale")],
  ring=_REF_T['ring'][:4] + _FUI_T['ring'][:4],
  reviews=tous_avis('g_vp', 'g_ml', 'g_lpp'), gal_t="Les derniers chantiers de votre couvreur",
  form=dict(_REF_T['form'], t="Recevez un devis gratuit", t2="Recevez un devis gratuit",
            sub="<strong>30 secondes</strong>, sans engagement. Tonio vous <strong>rappelle rapidement</strong>",
            sub_haut="Profitez des <strong>−30&nbsp;%</strong> ce mois-ci", envoyer="Recevoir mon devis gratuit"),
  faq=[("Que fait votre couvreur ?", "Tonio est artisan couvreur, et aussi charpentier et zingueur. Il répare les toitures (fuite, tuiles cassées ou déplacées, faîtage, solins), il les rénove (réfection complète ou d'un pan de toit) et il construit des toitures neuves, de la charpente aux tuiles. Il reprend aussi gouttières, chéneaux et noues en zinc."),
       ("Comment marchent les −30 % ce mois-ci ?", dict(_REF_T['faq'])["Comment marchent les −30 % ce mois-ci ?"]),
       ("J'ai une fuite, le couvreur peut venir vite ?", "Oui, 7 jours sur 7. Les fuites passent en priorité : Tonio vous rappelle et intervient sous 24 h, 7j/7, à Bayonne, Anglet, Biarritz et sur la Côte Basque. Si la pluie approche, il bâche d'abord pour mettre la maison hors d'eau, puis il répare."),
       ("Le prix du devis peut-il changer pendant les travaux ?", "Le prix du devis est celui que vous payez. Si Tonio découvre autre chose une fois sur le toit, il vous envoie la photo et vous décidez. Rien n'est fait en plus sans votre accord écrit."),
       ("Réparer ou tout refaire, comment savoir ?", "Tonio monte, contrôle la couverture et la charpente, et vous dit, photos à l'appui, si une réparation suffit. Vous ne payez pas une toiture neuve pour rien."),
       ("Combien coûte un couvreur ?", "Ça dépend du chantier : une tuile à remplacer n'a rien à voir avec une toiture à refaire. Tonio vous donne le prix sur place, dans un devis gratuit, avant de commencer. Ce prix est celui que vous payez."),
       ("Jusqu'où vous déplacez-vous ?", "Tonio part de Boucau. Côté Pays basque, il intervient à Bayonne, Anglet, Biarritz, Bidart, Guéthary, Saint-Jean-de-Luz, Arbonne et Arcangues. Côté Landes, à Tarnos, Ondres, Saint-Martin-de-Seignanx, Labenne et Capbreton."),
       ("Quelles garanties avez-vous ?", "Les travaux sont couverts par la garantie décennale et l'assurance RC Pro de Tonio Rénov'. Une fuite réparée par Tonio est garantie à vie : si elle revient, il revient la reprendre gratuitement. Vous recevez aussi les photos de votre toit avant et après.")],
  foot_p="Tonio Rénov', artisan couvreur à Boucau depuis 2009 : réparation, rénovation et construction de toiture, zinguerie et charpente à Bayonne, Anglet, Biarritz et dans le Sud-Landes. Devis gratuit, garantie décennale.",
))

# ----------------------------- Médias : photos d'illustration libres de droits (Unsplash) -----------------------------
MEDIA = {
 'index.html': dict(mode='slider', b='demoussage-avant', a='demoussage-apres', tb='Avant', ta='Après',
                    ab="Tuiles couvertes de mousse et de lichen (photo d'illustration)", aa="Tuiles propres après un démoussage (photo d'illustration)",
                    bgm='demoussage-bg-methode', bgc='demoussage-bg-cta'),
 'entretien/index.html': dict(mode='slider', b='entretien-avant', a='entretien-apres', tb='Avant', ta='Après',
                    ab="Gouttière encrassée et bord de toit sale (photo d'illustration)", aa="Gouttière propre et bien entretenue (photo d'illustration)",
                    bgm='entretien-bg-methode', bgc='entretien-bg-cta'),
 'urgence/index.html': dict(mode='split', b='urgence-avant', a='urgence-apres', tb='Le problème', ta="L'intervention",
                    ab="Plafond abîmé par une infiltration d'eau (photo d'illustration)", aa="Couvreur au travail sur une toiture en tuiles (photo d'illustration)",
                    bgm='urgence-bg-methode', bgc='urgence-bg-cta'),
 'nettoyage-facade/index.html': dict(mode='slider', b='ravalement-avant', a='ravalement-apres', tb='Avant', ta='Après',
                    ab="Mur dont la peinture s'écaille (photo d'illustration)", aa="Mur blanc propre (photo d'illustration)",
                    bgm='ravalement-bg-methode', bgc='ravalement-bg-cta'),
 'ravalement/index.html': dict(mode='slider', b='ravalement-avant', a='ravalement-apres', tb='Avant', ta='Après',
                    ab="Mur dont la peinture s'écaille (photo d'illustration)", aa="Mur blanc fraîchement repeint (photo d'illustration)",
                    bgm='ravalement-bg-methode', bgc='ravalement-bg-cta'),
 # Nouvelles pages — photos actuelles sont des copies des sets existants (placeholders), à remplacer par de vraies photos dédiées
 'couvreur/index.html': dict(mode='split', b='couvreur-avant', a='couvreur-apres', tb='Le problème', ta="L'intervention",
                    ab="Plafond abîmé par une infiltration d'eau (photo d'illustration — à remplacer)", aa="Couvreur au travail sur une toiture en tuiles (photo d'illustration — à remplacer)",
                    bgm='couvreur-bg-methode', bgc='couvreur-bg-cta'),
 'refection-toiture/index.html': dict(mode='split', b='couvreur-avant', a='couvreur-apres', tb='Le problème', ta="L'intervention",
                    ab="Plafond abîmé par une infiltration d'eau (photo d'illustration)", aa="Couvreur au travail sur une toiture en tuiles (photo d'illustration)",
                    bgm='couvreur-bg-methode', bgc='couvreur-bg-cta'),
 'zinguerie/index.html': dict(mode='slider', b='zinguerie-avant', a='zinguerie-apres', tb='Avant', ta='Après',
                    ab="Gouttière encrassée et bord de toit sale (photo d'illustration — à remplacer par gouttière zinc neuve)", aa="Gouttière propre et bien entretenue (photo d'illustration — à remplacer)",
                    bgm='zinguerie-bg-methode', bgc='zinguerie-bg-cta'),
 'devis/index.html': dict(mode='split', b='couvreur-avant', a='couvreur-apres', tb='Avant', ta='Après', ab='', aa='', bgm='couvreur-bg-methode', bgc='couvreur-bg-cta'),
 'peinture-interieure/index.html': dict(mode='slider', b='peinture-avant', a='peinture-apres', tb='Avant', ta='Après',
                    ab="Mur à repeindre (photo d'illustration — à remplacer par chantier peinture intérieure réel)", aa="Mur repeint (photo d'illustration — à remplacer)",
                    bgm='peinture-bg-methode', bgc='peinture-bg-cta'),
}
MEDIA['peinture-interieure-devis/index.html'] = MEDIA['peinture-interieure-artisan/index.html'] = MEDIA['peinture-interieure/index.html']
MEDIA['couvreur-bayonne/index.html'] = MEDIA['refection-toiture/index.html']

def dims(name):
    try:
        from PIL import Image
        with Image.open(os.path.join(ROOT, 'img', name + '.jpg')) as im:
            return f'width="{im.width}" height="{im.height}"'
    except Exception:
        return ''

def compare(m):
    note = f'<p class="ba-note">{ic("image")}Photos d\'illustration · Unsplash</p>'
    if m['mode'] == 'split':
        return (f'<div class="ba-split reveal"><figure><img src="/img/{m["b"]}.jpg" alt="{m["ab"]}" loading="lazy" decoding="async" {dims(m["b"])}><figcaption class="ba-tag ba-tag-b">{m["tb"]}</figcaption></figure>'
                f'<figure><img src="/img/{m["a"]}.jpg" alt="{m["aa"]}" loading="lazy" decoding="async" {dims(m["a"])}><figcaption class="ba-tag ba-tag-a">{m["ta"]}</figcaption></figure></div>{note}')
    return (f'<figure class="ba reveal" data-mode="slider" style="--pos:50%"><div class="ba-stage">'
            f'<img class="ba-img ba-after" src="/img/{m["a"]}.jpg" alt="{m["aa"]}" loading="lazy" decoding="async" {dims(m["a"])}>'
            f'<img class="ba-img ba-before" src="/img/{m["b"]}.jpg" alt="{m["ab"]}" loading="lazy" decoding="async" {dims(m["b"])}>'
            f'<span class="ba-tag ba-tag-b">{m["tb"]}</span><span class="ba-tag ba-tag-a">{m["ta"]}</span>'
            f'<input class="ba-range" type="range" min="0" max="100" step="0.1" value="50" aria-label="Faire glisser pour comparer avant et après">'
            f'<span class="ba-line" aria-hidden="true"><span class="ba-knob">{ic("lr")}</span></span></div>{note}</figure>')

def bgimg(name):
    return f'<img class="sec-bg" src="/img/{name}.jpg" alt="" aria-hidden="true" loading="lazy" decoding="async" {dims(name)}>'

# Questions communes à toutes les pages (audit Google Ads du 13/11/2026 : qualifier la demande).

def opts(name, options, first_focus=False):
    out = []
    for value, label, icon in options:
        out.append(f'<button type="button" class="opt" data-value="{value}" aria-pressed="false">{ic(icon)}<span>{label}</span><span class="tick">{ic("check")}</span></button>')
    return f'<div class="opts" data-field="{name}" role="group">' + ''.join(out) + '</div>'

def seo_json(p):
    """Sections score de qualité écrites à partir des mots-clés du groupe d'annonces
    (_src/seo/<page>.json, étape « après les mots-clés » du 19/11/2026)."""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'seo', p['out'].split('/')[0] + '.json')
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else None

CARTE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'geo', 'communes.json'), encoding='utf-8'))

def _ville_de(it):
    """Ville d'un dépliant de la section carte : clé "ville" du JSON, sinon la ville citée dans la question, sinon None (dépliant sous la carte)."""
    if it.get('ville'): return it['ville']
    for v in CARTE['villes']:
        if v['nom'].lower() in it['q'].lower(): return v['nom']
    return None

def _slug(t):
    import unicodedata
    t = unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')

def _id_attr(i): return f' id="{i}"' if i else ''

def _sec_attrs(b, defaut=''):
    """Ancre facultative d'une section du JSON (clé "id"), pour le menu d'ancres de la barre du haut."""
    i = b.get('id') or defaut
    return f' id="{i}"' if i else ''

def _sec_carte(b, k, defaut_id=''):
    """Carte des communes (vrais contours IGN via geo.api.gouv.fr, projection simple), un point par ville.
    01/12/2026 (audit niveau de qualité, G6/A3) : les fiches de ville sont écrites en TEXTE VISIBLE sous la carte
    (H3 + paragraphe), plus de popup cachée ni de dépliant. « Voir plus » sur la carte = lien vers la fiche."""
    W, H = CARTE['w'], CARTE['h']
    paths = ''.join(f'<path class="commune" d="{v["d"]}"/>' for v in CARTE['villes'])
    pts = ''.join(f'<circle class="pt-halo" cx="{v["cx"]}" cy="{v["cy"]}" r="13"/><circle class="pt" cx="{v["cx"]}" cy="{v["cy"]}" r="6"/>' for v in CARTE['villes'])
    labs, fiches, vus = '', [], set()
    for j, v in enumerate(CARTE['villes']):
        its = [it for it in b['items'] if _ville_de(it) == v['nom']]
        if not its: continue
        fid = f'ville-{k}-{j}'
        labs += (f'<a class="carte-lab" href="#{fid}" style="left:{v["cx"] / W * 100:.2f}%;top:{v["cy"] / H * 100:.2f}%">'
                 f'<b>{v["nom"]}</b><span>Voir plus {ic("arrow")}</span></a>')
        for n, it in enumerate(its):
            fiches.append((fid if n == 0 else '', it)); vus.add(id(it))
    # Questions qui ne citent aucune ville de la carte (« autour de moi », ville hors carte) : dans la même liste visible
    fiches += [('', it) for it in b['items'] if id(it) not in vus]
    lis = ''.join(f'<li class="sign"{_id_attr(fid)}><span class="sign-ic">{ic(it.get("ic", "pin"))}</span><div><h3>{it["q"]}</h3><p>{it["a"]}</p></div></li>' for fid, it in fiches)
    return f'''<section class="sec sec-nuit kw kw-carte"{_sec_attrs(b, defaut_id)}>
  <div class="wrap">
    <div class="sec-head center">{h2(b['h2'])}<p class="lead">{b['lead']}</p></div>
    <div class="carte">
      <svg class="carte-svg" viewBox="0 0 {W} {H}" role="img" aria-label="Carte des communes : {', '.join(v['nom_complet'] for v in CARTE['villes'])}">{paths}{pts}</svg>
      {labs}
    </div>
    <ul class="kw-list carte-fiches">{lis}</ul>
  </div>
</section>
'''

# 07/12/2026 (Emrick) : sur les 5 LP Ads (cartes_sans_pied=True), « Devis gratuit sur place » ne se répète plus sous chaque
# carte : il reste sous la 1re carte de la page seulement. render() règle ce compteur page par page (None = sous toutes).
CARTE_FOOT_RESTE = None
def _pied_carte():
    global CARTE_FOOT_RESTE
    if CARTE_FOOT_RESTE is None: return "Devis gratuit sur place"
    if CARTE_FOOT_RESTE > 0:
        CARTE_FOOT_RESTE -= 1; return "Devis gratuit sur place"
    return ''
def _sec_cartes(b, defaut_id=''):
    """Cartes à faire défiler : photo en haut avec une étiquette, le texte (H3 + paragraphe, visible) dessous, pied avec le logo.
    "alt" du JSON = description de la photo (01/12 : ne plus recopier le H3)."""
    tel = f'tel:{SITE["tel"]}'
    lis = ''
    for it in b['items']:
        img = pic('/' + it['img'], it.get('alt', plain(it['q'])), TAILLES_CARTE) if it.get('img') else ''
        tag = f'<span class="co-tag">{ic(it.get("ic", "check"))}{it["tag"]}</span>' if it.get('tag') else ''
        pied = it.get("foot") or _pied_carte()
        lis += (f'<li class="co"><div class="co-img">{img}{tag}</div><div class="co-body"><h3>{it["q"]}</h3><p>{it["a"]}</p></div>'
                f'<div class="co-foot"><span class="co-logo">{mark(False)}</span>'
                f'<span><b>{SITE["name"]}</b>{"<small>" + pied + "</small>" if pied else ""}</span>'
                f'<a class="co-go" href="{tel}" aria-label="Appeler Tonio au {SITE["phone"]}">{ic("phone")}</a></div></li>')
    return f'''<section class="sec sec-light kw kw-cartes"{_sec_attrs(b, defaut_id)}>
  <div class="wrap">
    <div class="sec-head center">{h2(b['h2'])}<p class="lead">{b['lead']}</p></div>
    <ul class="cartes" data-carousel="all">{lis}</ul>
  </div>
</section>
'''

def kw_sections(p):
    """Sections score de qualité, écrites à partir des mots-clés du groupe d'annonces (_src/seo/<page>.json).
    Chaque section choisit son affichage avec "mode" :
      "carte"        carte des villes + une fiche visible par ville (H3 + paragraphe) dessous ;
      "cartes"       cartes photo qui défilent (texte visible) ;
      "liste"        lignes visibles (icône + H3 + paragraphe), fond clair — composant .kw-list/.sign ;
      "liste-sombre" les mêmes lignes visibles sur le bleu foncé ;
      "etapes"       « comment on intervient » en 3 à 5 étapes numérotées visibles (composant .steps), fond bleu foncé ;
      "sombre"       dépliants fermés sur le bleu (ancien rendu : texte caché derrière un clic, à éviter, audit du 01/12) ;
      sans mode      dépliants fermés clairs (même remarque).
    Clé facultative "id" par section = ancre (menu de la barre du haut). Sans "id", la 1re section reçoit id="prestations".
    Clé facultative "ic" par item = icône (sinon check, pin pour la carte). H2/H3 = mots-clés en français naturel."""
    d = seo_json(p)
    if d:
        out = []
        for k, b in enumerate(d['sections']):
            mode = b.get('mode')
            defaut = 'prestations' if k == 0 else ''
            if mode == 'carte': out.append(_sec_carte(b, k, defaut)); continue
            if mode == 'cartes': out.append(_sec_cartes(b, defaut)); continue
            att = _sec_attrs(b, defaut)
            if mode == 'etapes':
                steps = ''.join(f'<li class="step"><span class="step-n">{n + 1}</span><h3>{it["q"]}</h3><p>{it["a"]}</p></li>' for n, it in enumerate(b['items']))
                out.append(f'''<section class="sec sec-dark kw kw-etapes"{att}>
  <div class="wrap">
    <div class="sec-head center">{h2(b['h2'], 'on-dark')}<p class="lead">{b['lead']}</p></div>
    <ol class="steps">{steps}</ol>
  </div>
</section>
''')
                continue
            if mode in ('liste', 'liste-sombre'):
                rows = ''.join(f'<li class="sign"><span class="sign-ic">{ic(it.get("ic", "check"))}</span><div><h3>{it["q"]}</h3><p>{it["a"]}</p></div></li>' for it in b['items'])
                fond = 'sec-dark' if mode == 'liste-sombre' else 'sec-light'
                out.append(f'''<section class="sec {fond} kw kw-liste"{att}>
  <div class="wrap">
    <div class="sec-head center">{h2(b['h2'])}<p class="lead">{b['lead']}</p></div>
    <ul class="kw-list">{rows}</ul>
  </div>
</section>
''')
                continue
            rows = ''.join(f'<details><summary><h3>{it["q"]}</h3>{ic("plus")}</summary><p>{it["a"]}</p></details>' for it in b['items'])
            fond = 'sec-dark' if mode == 'sombre' else 'sec-light'
            out.append(f'''<section class="sec {fond} kw kw-acc-sec"{att}>
  <div class="wrap">
    <div class="sec-head center">{h2(b['h2'])}<p class="lead">{b['lead']}</p></div>
    <div class="kw-acc">{rows}</div>
  </div>
</section>
''')
        return ''.join(out)
    out = []
    for k, b in enumerate(p.get('seo', [])):
        att = ' id="prestations"' if k == 0 else ''
        if all(len(x) == 4 for x in b['items']):   # (icône, titre, texte, photo) : cartes photo qui défilent
            out.append(_sec_cartes(dict(h2=b['t'], lead=b['p'], items=[dict(q=t, a=d, ic=i, img=im, tag=plain(t)) for i, t, d, im in b['items']]), 'prestations' if k == 0 else ''))
            continue
        rows = ''.join(f'<li class="sign"><span class="sign-ic">{ic(i)}</span><div><h3>{t}</h3><p>{d}</p></div></li>' for i, t, d in b['items'])
        out.append(f'''<section class="sec sec-light kw"{att}>
  <div class="wrap">
    <div class="sec-head center">{h2(b['t'])}<p class="lead">{b['p']}</p></div>
    <ul class="kw-list">{rows}</ul>
  </div>
</section>
''')
    return ''.join(out)

# Typographie française : espace insécable avant : ? ! ; » et après «, et dans « 24 h »,
# sur le texte visible seulement (pas dans les balises, <script> ni <style>).
def typo_fr(html):
    def fix(s):
        s = re.sub(r' ([:?!;»])', '\u00a0\\1', s)
        s = s.replace('« ', '«\u00a0')
        return re.sub(r'(\d) h\b', '\\1\u00a0h', s)
    out = []
    for part in re.split(r'(?s)(<script.*?</script>|<style.*?</style>|<[^>]+>)', html):
        out.append(part if part.startswith('<') else fix(part))
    return ''.join(out)

# ----------------------------- Images responsives (01/12/2026, audit niveau de qualité G1/G2) -----------------------------
# Chaque photo locale est déclinée au build en WebP (qualité 78) dans img/webp/ : 320, 480, 800, 1200 px (sans dépasser
# l'original). Rendu : <picture><source type="image/webp" srcset sizes><img src="…jpg"></picture> (repli JPEG).
WEBP_DIR = os.path.join(ROOT, 'img', 'webp')
LARGEURS = (320, 480, 800, 1200)
TAILLES_GAL = '(max-width:759px) 88vw, (max-width:1180px) 48vw, 560px'
TAILLES_PAIRE = '(max-width:759px) 44vw, (max-width:1180px) 24vw, 280px'
TAILLES_ANNEAU = '(max-width:1059px) 150px, 240px'
TAILLES_CARTE = '(max-width:899px) 80vw, 320px'
CLIC_JS = 'clic.js'   # 10/12/2026 : identifiants de clic gardés + téléphone donné à la balise (conversions améliorées)
def balises(aw, gtm=None, clarity=''):
    """07/12/2026 (Emrick) : balises Google chargées DÈS l'ouverture, comme le code officiel (gtag async dans le head,
    GTM s'il y en a un). Le chargement différé (1er geste / 1,5 s) a été essayé puis refusé : le suivi passe avant la vitesse.
    clarity = ID du projet Microsoft Clarity DU CLIENT (un par client) : lui reste chargé au 1er geste ou 1,5 s après
    le chargement (ce n'est pas une balise de conversion, il ne doit pas freiner la photo du haut). Vide = rien d'ajouté."""
    out = ''
    if gtm:
        out += ("<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});"
                "var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
                "j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})"
                "(window,document,'script','dataLayer','" + gtm + "');</script>\n")
    out += ('<script async src="https://www.googletagmanager.com/gtag/js?id=' + aw + '"></script>\n'
            "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','" + aw + "',{allow_enhanced_conversions:true});</script>\n"
            "<script>" + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), CLIC_JS), encoding='utf-8').read().strip().replace('__AW__', aw) + "</script>")
    if clarity:
        out += ("\n<script>window.clarity=window.clarity||function(){(clarity.q=clarity.q||[]).push(arguments)};"
                "(function(){var f=0;function go(){if(f)return;f=1;var k=document.createElement('script');k.async=true;"
                "k.src='https://www.clarity.ms/tag/" + clarity + "';document.head.appendChild(k);}"
                "['pointerdown','touchstart','keydown','scroll'].forEach(function(e){addEventListener(e,go,{once:true,passive:true});});"
                "addEventListener('load',function(){setTimeout(go,1500);});})();</script>")
    return out

QUALITE_WEBP = 70            # 07/12/2026 : 78 → 70, ~25 % plus léger, différence invisible sur photos de chantier
WEBP_DEPUIS = 1796652000     # 07/12/2026 : les WebP plus vieux sont refaits à la nouvelle qualité
_WEBP = {}
def webp_variantes(src):
    """src = '/img/ring/x.jpg' → [(url, largeur)] des versions WebP, créées si absentes ou plus vieilles que l'original."""
    if src in _WEBP: return _WEBP[src]
    rel = src.lstrip('/'); f = os.path.join(ROOT, rel); out = []
    if os.path.exists(f) and re.search(r'\.(jpe?g|png)$', rel, re.I):
        try:
            from PIL import Image, ImageOps
            base = re.sub(r'\.(jpe?g|png)$', '', rel, flags=re.I)
            base = (base[4:] if base.startswith('img/') else base).replace('/', '-')
            with Image.open(f) as im0:
                im = ImageOps.exif_transpose(im0).convert('RGB')
                W, H = im.size
                for w in [x for x in LARGEURS if x < W * 0.92] + [W]:
                    nom = f'{base}-{w}.webp'; dst = os.path.join(WEBP_DIR, nom)
                    if not os.path.exists(dst) or os.path.getmtime(dst) < max(os.path.getmtime(f), WEBP_DEPUIS):
                        os.makedirs(WEBP_DIR, exist_ok=True)
                        (im if w == W else im.resize((w, round(H * w / W)), Image.LANCZOS)).save(dst, 'WEBP', quality=QUALITE_WEBP, method=6)
                    out.append((f'/img/webp/{nom}', w))
        except Exception as e:
            print('webp ignoré pour', src, ':', e); out = []
    _WEBP[src] = out
    return out

def srcset(src): return ', '.join(f'{u} {w}w' for u, w in webp_variantes(src))

def pic(src, alt, sizes, attrs='loading="lazy" decoding="async"', extra=''):
    """Une photo : <img> JPEG d'origine (repli) dans un <picture> qui propose les versions WebP à la bonne taille."""
    img = f'<img src="{src}" alt="{alt}"{extra} {attrs}>'
    ss = srcset(src)
    return f'<picture><source type="image/webp" srcset="{ss}" sizes="{sizes}">{img}</picture>' if ss else img

def premiere_phrase(a):
    """FAQ (audit B1/G6, 01/12) : la 1re phrase de la réponse reste visible sans clic, la suite va dans le dépliant.
    Si la 1re phrase est très courte (« Oui. »), on garde aussi la suivante. Renvoie (chapô, suite)."""
    for m in re.finditer(r'[.!?…](?=\s+[A-ZÀÂÇÉÈÊÎÔÛ«0-9])', a):
        c = m.end(); t = a[:c]
        if t.count('<') != t.count('>'): continue
        if len(plain(t)) >= 28: return t.strip(), a[c:].strip()
    return a.strip(), ''

def _cls(c): return f' class="{c}"' if c else ''

FAQ_VISIBLES = 8   # au-delà, les questions passent derrière « Voir les autres questions » sur mobile
def faq_html(items):
    out = []
    for k, (q, a) in enumerate(items):
        chapo, suite = premiere_phrase(a)
        cache = k >= FAQ_VISIBLES
        t = f'<span class="faq-t"><h3 class="faq-q">{q}</h3><span class="faq-chapo">{chapo}</span></span>'
        if suite:
            out.append(f'<details{_cls("faq-cache" if cache else "")}><summary>{t}{ic("plus")}</summary><p>{suite}</p></details>')
        else:
            out.append(f'<div class="faq-item{" faq-cache" if cache else ""}">{t}</div>')
    return ''.join(out)

# Données structurées (C1/G10) : aucun effet prouvé sur le niveau de qualité, cohérence entreprise + bonus SEO.
# Pas d'aggregateRating : les avis viennent de la fiche Google (consignes Google : pas d'avis repris d'un autre site,
# et les avis « sur soi-même » d'une LocalBusiness ne donnent pas d'étoiles).
SCHEMA_TYPE = {'peinture-interieure': 'HousePainter', 'peinture-interieure-devis': 'HousePainter', 'peinture-interieure-artisan': 'HousePainter', 'ravalement': 'HomeAndConstructionBusiness',
               'nettoyage-facade': 'HomeAndConstructionBusiness', 'devis': 'HomeAndConstructionBusiness'}
def jsonld(p=None, url=None, faq=None):
    s = SITE
    rue, cp_ville = s['adresse'].split(', ', 1)
    biz = {'@context': 'https://schema.org',
           '@type': (p or {}).get('schema_type') or (SCHEMA_TYPE.get(p['out'].split('/')[0], 'RoofingContractor') if p else 'HomeAndConstructionBusiness'),
           'name': s['name'], 'url': url, 'telephone': s['tel'], 'email': s['email'],
           'image': s['base'] + ((p or {}).get('img') or '/roof.jpg'), 'foundingDate': '2009',
           'address': {'@type': 'PostalAddress', 'streetAddress': rue, 'postalCode': cp_ville.split(' ', 1)[0],
                       'addressLocality': cp_ville.split(' ', 1)[1], 'addressCountry': 'FR'},
           'areaServed': [{'@type': 'City', 'name': z} for z in ZONES]}
    blocs = [biz]
    if faq:
        blocs.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': html.unescape(plain(q)), 'acceptedAnswer': {'@type': 'Answer', 'text': html.unescape(plain(a))}} for q, a in faq]})
    return ''.join('<script type="application/ld+json">' + json.dumps(b, ensure_ascii=False).replace('</', '<\\/') + '</script>\n' for b in blocs)

# Pied de page et page « L'entreprise » : les pages de campagne publiées sous potentieel.fr/tonio-renov/.
PRESTATIONS = [('couvreur-bayonne', 'Couvreur à Bayonne et sur la Côte Basque'), ('couvreur', 'Fuite et réparation de toiture'), ('refection-toiture', 'Réfection de toiture et charpente'),
               ('entretien', 'Nettoyage de toiture'), ('ravalement', 'Ravalement et peinture de façade'),
               ('nettoyage-facade', 'Nettoyage de façade'), ('peinture-interieure-artisan', 'Peinture intérieure')]
FOOT_TAG = "Toiture, façade &amp; peinture · Boucau"
FOOT_TXT = ("Artisan couvreur et peintre basé à Boucau depuis 2009 : réparation, réfection et nettoyage de toiture, charpente, "
            "façade et peinture intérieure, sur la Côte Basque et le sud des Landes. Devis gratuit, garantie décennale.")

def grand(src):
    """data-full = version 1000 px de la photo (img/galerie-real-…) pour la fenêtre d'agrandissement, si elle existe."""
    nom = src.rsplit('/', 1)[-1]
    if '/ring/' in src and os.path.exists(os.path.join(ROOT, 'img', 'galerie-real-' + nom)):
        return f' data-full="/img/galerie-real-{nom}"'
    return ''

def _full(src): return grand(src) or f' data-full="{src}"'

def gal_li(g):
    """Une carte de la galerie. (src, légende[, étiquette[, alt]]) ; ('PAIRE', [(src, alt, étiquette) × 2], légende) = avant / après côte à côte.
    01/12 : 4e élément facultatif = alt qui décrit la photo (sinon la légende) ; versions WebP + srcset ; data-full = grande version."""
    if g[0] == 'PAIRE':
        moities = ''.join(f'<div class="gal-moitie">{pic("/" + src, alt, TAILLES_PAIRE, extra=_full("/" + src))}<span class="ba-tag">{tag}</span></div>' for src, alt, tag in g[1])
        return f'      <li class="gal-pair">{moities}<figcaption>{g[2]}</figcaption></li>' + chr(10)
    tag = f'<span class="ba-tag">{g[2]}</span>' if len(g) > 2 and g[2] else ''
    alt = g[3] if len(g) > 3 and g[3] else g[1]
    return f'      <li>{pic("/" + g[0], alt, TAILLES_GAL, extra=_full("/" + g[0]))}{tag}<figcaption>{g[1]}</figcaption></li>' + chr(10)

def render(p):
    global CARTE_FOOT_RESTE
    CARTE_FOOT_RESTE = 1 if p.get('cartes_sans_pied') else None
    s = SITE
    M = MEDIA[p['out']]
    h1_inner, _ = split_words(p['h1'])
    lignes = [html.unescape(plain(x)) for x in re.findall(r"<span class='h1-(?:l|sub)'>(.*?)</span>", p['h1'])]
    offre = re.findall(r"<span class='h1-offre'>(.*?)</span>", p['h1'])
    n = max([len(x) for x in lignes] + [len(html.unescape(plain(re.sub(r'<s .*?</s>', '', o)))) * 1.4 for o in offre]) if lignes else 0
    h1_style = f' style="--n:{n:.0f}"' if n else ''
    # 02/12/2026 (Emrick) : h1_justif = chaque ligne du H1 (offre comprise, sur une ligne, taille unique) prend toute la largeur :
    # toutes les lignes commencent et finissent au même endroit (app.js cale la taille de chaque ligne).
    h1_cls = (' class="h1-b h1-justif"' if p.get('h1_justif') else ' class="h1-b h1-egal"' if p.get('h1_egal') else ' class="h1-b"') if lignes else ''
    h1 = f'<h1{h1_cls}{h1_style} aria-label="{p.get("h1_label") or plain(p["h1"])}">{h1_inner}</h1>'
    if h1_cls: h1 += f'<script>{JS_H1.strip()}</script>'
    # 07/12/2026 (Emrick) : l'offre −30 % sort du H1 et s'affiche juste dessous, en ligne d'accroche (le mois : mois_courant + app.js).
    if p.get('accroche'): h1 += f'<p class="hero-accroche fade" style="--d:1.6"><mark>{p["accroche"]}</mark></p>'
    # 01/12/2026 : ni « 500 chantiers » ni « RGE » (promesses non prouvées, adspolicy 6020955), même en repli.
    trust = [("home", "Artisan depuis 2009", "basé à Boucau"), ("shield-check", "Garantie décennale", "sur tous nos travaux"),
             ("shield", "Assurance RC Pro", "artisan assuré")] + ([p['last_trust']] if p.get('last_trust') else [])
    if p.get('band'): trust = p['band']
    proof = ''.join(f'<span>{ic(i)}{t}</span>' for i, t in p.get('proof', [("check", "Visite gratuite"), ("shield", "Sans engagement")]))
    rarete = '' if p.get('rarete') is False else '<p class="rarete reveal on-dark" style="--d:1.5"><em>Tonio prend 6 à 8 nouveaux chantiers par mois pour garder la qualité, pas à la chaîne.</em></p>'
    band = ''.join(f'<li>{ic(i)}<div><b>{a}</b><small>{b}</small></div></li>' for i, a, b in trust)
    band_html = (f'<section class="band marquee" aria-label="Nos garanties"><div class="band-track"><ul>{band}</ul><ul aria-hidden="true">{band}</ul></div></section>'
                 if p.get('marquee') else f'<section class="band" aria-label="Nos garanties"><div class="wrap"><ul>{band}</ul></div></section>')
    # Anneau de vraies photos de Tonio (prestation de la page) à la place de la bande de garanties.
    # 12 emplacements (6 colonnes × 2) : les photos tournent en boucle s'il y en a moins.
    if p.get('ring'):
        ph = [(('' if r[0].startswith('/') else '/') + r[0], r[1], r[2] if len(r) > 2 else '') for r in p['ring']]
        # 01/12 (G2) : seule la 1re colonne se charge tout de suite (et en priorité s'il n'y a pas de photo de fond), le reste en différé.
        def anneau_attrs(c, k):
            if c == 0 and k == 0: return ('fetchpriority="high" ' if p.get('fond') else '') + 'decoding="async" draggable="false"'
            return ('' if c == 0 else 'loading="lazy" ') + 'decoding="async" draggable="false"'
        # 02/12/2026 (Emrick : photos répétées) : la case i de l'anneau est à 90° + 30°×i. Avec moins de 12 photos,
        # chaque case restante reprend la photo la plus éloignée de ses autres apparitions (à l'opposé, 180°),
        # pour qu'une même photo ne soit jamais visible deux fois à l'écran.
        ordre = list(range(min(len(ph), 12)))
        while len(ordre) < 12:
            s_ = len(ordre)
            def ecart(j): return min(min(abs(s_ - t), 12 - abs(s_ - t)) for t, x in enumerate(ordre) if x == j)
            ordre.append(max(range(len(ph)), key=lambda j: (ecart(j), -ordre.count(j))))
        cols = ''.join(
            f'<div class="ring3d-col" style="--a:{c * 30}deg">'
            + ''.join(f'<div class="ring3d-v">{pic(ph[ordre[c + 6 * k]][0], ph[ordre[c + 6 * k]][1], TAILLES_ANNEAU, attrs=anneau_attrs(c, k), extra=grand(ph[ordre[c + 6 * k]][0]))}' + (f'<span class="ba-tag">{ph[ordre[c + 6 * k]][2]}</span>' if ph[ordre[c + 6 * k]][2] else '') + '</div>' for k in (0, 1))
            + '</div>' for c in range(6))
        ring_in = f'<div class="ring3d"><div class="ring3d-scene"><div class="ring3d-rot">{cols}</div></div></div>'
        band_html = '' if p.get('ring_hero') else f'<section class="ring-sec" aria-label="Chantiers réalisés par Tonio">{ring_in}</section>'
    ring_hero = f'<div class="ring-hero fade" style="--d:4" aria-label="Chantiers réalisés par Tonio">{ring_in}</div>' + ECHELLE_HERO if p.get('ring') and p.get('ring_hero') else ''
    # Offre limitée au mois en cours : date de fin écrite par app.js (dernier jour du mois).
    fin = '<span data-fin-mois>la fin du mois</span>'
    signs = ''.join(f'<li class="sign reveal" style="--d:{k}"><span class="sign-ic">{ic(i)}</span><div><h3>{t}</h3><p>{d}</p></div></li>' for k, (i, t, d) in enumerate(p['signs']['items']))
    steps = ''.join(f'<li class="step reveal" style="--d:{k}"><span class="step-n">{k+1}</span><h3>{t}</h3><p>{d}</p></li>' for k, (t, d) in enumerate(p['method_steps']))
    real = ''.join(f'<li>{ic("check")}<span>{t}</span></li>' for t in p['real']['items'])
    revs = []
    for k, key in enumerate(p['reviews']):
        r = R[key]; big = ' big' if k == 0 and not p.get('marquee') else ''
        revs.append(f'<figure class="rev{big}">{stars()}<blockquote class="rev-q">« {r["q"]} »</blockquote><button type="button" class="rev-more" hidden>Lire la suite</button><figcaption class="rev-who"><span class="rev-av">{r["i"]}</span><span><b>{r["n"]}</b><small>{r["v"]}</small></span></figcaption></figure>')
    f = p['form']
    prog = '<i></i>' * 6
    # 01/12/2026 (audit B1/G6) : question + 1re phrase de la réponse visibles, la suite dans le dépliant.
    # Mobile : 8 questions visibles, les autres derrière « Voir les autres questions ».
    faq = faq_html(p['faq'])
    reste = len(p['faq']) - FAQ_VISIBLES
    faq_plus = f'<button type="button" class="faq-plus">{"Voir la dernière question" if reste == 1 else f"Voir les {reste} autres questions"}</button>' if reste > 0 else ''
    zones = ''.join(f'<li class="{"base" if z=="Boucau" else ""}">{ic("pin")}{z}</li>' for z in ZONES)
    def rangee(villes, sens):
        lis = ''.join(f'<li class="{"base" if z == "Boucau" else ""}" data-ville="{z}">{ic("pin")}{z}</li>' for z in villes)
        return f'<div class="vd-row vd-{sens}"><div class="vd-track"><ul class="chips">{lis}</ul><ul class="chips" aria-hidden="true">{lis}</ul></div></div>'
    moitie = (len(ZONES) + 1) // 2
    zones_defile = rangee(ZONES[:moitie], 'g') + rangee(ZONES[moitie:], 'd')
    tel = f'tel:{s["tel"]}'
    sig_h2 = h2(p['signs']['t'])
    method_h2 = h2("Tonio vient voir avant de chiffrer", 'on-dark')
    real_h2 = h2(p['real']['t'])
    rev_h2 = h2("Ce que disent nos clients sur la Côte Basque")
    zone_h2 = h2("Basés à Boucau, on se déplace sur toute la Côte Basque")
    faq_h2 = h2("Vos questions avant de nous appeler")
    cta_h2 = h2(p['cta']['t'])
    call_btn = lambda label, extra='': f'''<a class="btn btn-call {extra}" href="{tel}"><span class="sh-spark" aria-hidden="true"><span class="sh-slide"><span class="sh-spin"></span></span></span><span class="sh-back" aria-hidden="true"></span><svg class="ic ring" viewBox="0 0 24 24" aria-hidden="true">{ICONS["phone"]}</svg><span>{label}</span></a>'''
    next_btn = f'''<button type="button" class="btn btn-next" disabled><span class="sh-spark" aria-hidden="true"><span class="sh-slide"><span class="sh-spin"></span></span></span><span class="sh-back" aria-hidden="true"></span><span class="lbl">Continuer</span>{ic("arrow","arr")}</button>'''

    DOMAINE_PAGE = {'entretien': 'Nettoyage de toiture', 'couvreur': 'Fuite / réparation de toiture', 'couvreur-bayonne': 'Couvreur', 'refection-toiture': 'Réfection de toiture',
                    'ravalement': 'Ravalement de façade', 'nettoyage-facade': 'Nettoyage de façade', 'peinture-interieure': 'Peinture intérieure',
                    'peinture-interieure-devis': 'Peinture intérieure', 'peinture-interieure-artisan': 'Peinture intérieure',
                    'devis': 'Devis (toiture, façade ou peinture)'}

    def devis_bloc(pos, titre, ident, hero=False):
        """Un formulaire complet. `pos` rend les identifiants uniques : il y en a deux par page.
        `hero=True` renvoie la carte seule, à poser dans la colonne droite du hero."""
        # 24/11/2026 (Emrick) : plus d'étapes ni de questions. Un seul écran : prénom + téléphone + Envoyer,
        # pour être rappelé par Tonio et profiter de l'offre. Le métier part au CRM via data-domaine.
        etapes = []
        n_et = 1
        court = True
        compte = lambda k: '' if court else f'<span class="fcount">Étape {k} sur {n_et}</span>'
        champs = (
            (f'<div class="field"><label for="f-nom-{pos}">Prénom</label>'
             f'<input id="f-nom-{pos}" data-champ="nom" type="text" placeholder="Votre prénom" autocomplete="given-name"></div>' if court else
             f'<div class="field"><label for="f-nom-{pos}">Nom</label>'
             f'<input id="f-nom-{pos}" data-champ="nom" type="text" placeholder="Votre nom" autocomplete="name"></div>')
            + f'<div class="field"><label for="f-tel-{pos}">Téléphone</label>'
            f'<input id="f-tel-{pos}" data-champ="tel" type="tel" inputmode="tel" placeholder="06 12 34 56 78" autocomplete="tel"></div>'
            + ('' if court else
            f'<div class="field"><label for="f-ville-{pos}">Ville</label>'
            f'<input id="f-ville-{pos}" data-champ="ville" type="text" placeholder="Bayonne, Anglet, Biarritz…" autocomplete="address-level2"></div>')
        )
        q_coord = f.get('q_coord', 'Vos coordonnées pour le rappel')
        fsteps = ''.join(f'<div class="fstep{" active" if k == 1 else ""}" data-step="{k}">{compte(k)}<p class="fq" tabindex="-1" data-focus>{q}</p>{opts(fld, o)}</div>\n        '
                         for k, (fld, q, o) in enumerate(etapes, 1))
        # 21/11/2026 (Emrick) : à l'étape prénom + téléphone, rappel en gros de l'offre et de qui rappelle (Tonio lui-même).
        rappel = ''
        if f.get('rappel'):
            q_coord = 'Vos coordonnées pour être rappelé'
            # 25/11/2026 (Emrick) : encadré « Être rappelé par Tonio pour profiter… » retiré : les champs et Envoyer remontent.
        # 02/12/2026 (Emrick, page artisan) : form sans_q_coord=True retire la ligne « Vos coordonnées pour être rappelé ».
        ligne_q = '' if f.get('sans_q_coord') else f'<p class="fq" tabindex="-1" data-focus>{q_coord}</p>'
        # 07/12/2026 : étape coordonnées seule = visible dès le HTML (sinon le formulaire s'ouvrait au passage d'app.js : décalage du hero, CLS 0,58).
        fsteps += f'<div class="fstep{" active" if n_et == 1 else ""}" data-step="{n_et}">{compte(n_et)}{rappel}{ligne_q}{champs}</div>\n        '
        fsteps += f'<div class="fstep" data-step="{n_et + 1}" aria-live="polite">'
        carte_t = (f'<h2 class="fc-t">{plain(titre)}</h2>' + ((f'<p class="fc-sub">{f["sub_haut"]}</p>' if f.get('sub_haut') else '') if hero else f'<p class="fc-sub">{f["sub"]}</p>')) if p.get('form_titre_carte') else ''
        corps = f'''<div class="devis-shell">
      {carte_t}
      <form class="devis-form form-simple" data-pos="{pos}"{f' data-envoyer="{f["envoyer"]}"' if f.get('envoyer') else ''} data-domaine="{DOMAINE_PAGE.get(p['out'].split('/')[0], f.get('domaine') or '')}" novalidate>
        {fsteps}<div class="done"><div class="done-ic">{ic("check")}</div><h3 tabindex="-1" data-focus>Demande envoyée</h3><p>{p.get('merci') or f"Merci ! Un artisan {s['name']} vous rappelle sous 24h pour affiner le devis."}</p><a class="btn btn-call" href="{tel}"><span class="sh-spark" aria-hidden="true"><span class="sh-slide"><span class="sh-spin"></span></span></span><span class="sh-back" aria-hidden="true"></span>{ic("phone")}<span>Ou appelez le {s['phone']}</span></a></div></div>
        <div class="factions">{next_btn}</div>
      </form>
    </div>'''
        if hero and p.get('form_titre_carte'):
            # 25/11/2026 (Emrick, test) : la ligne d'avis Google quitte l'espace entre l'offre et le bouton d'appel,
            # elle passe juste au-dessus du formulaire (mobile : entre l'anneau de photos et le formulaire).
            avis_l = (f'<p class="google-badge form-avis fade" style="--d:3">'
                      '<span class="g-logo" aria-hidden="true"><b style="color:#4285F4">G</b><b style="color:#DB4437">o</b><b style="color:#F4B400">o</b><b style="color:#4285F4">g</b><b style="color:#0F9D58">l</b><b style="color:#DB4437">e</b></span>'
                      f'{stars()}<span><b>5/5</b> · <b>{p.get("avis", str(len(AVIS_GOOGLE)))} avis</b></span></p>')
            return f'''<div class="hero-form" id="{ident}">
      {avis_l}
      {corps}
    </div>'''
        if p.get('form_titre_carte'):
            return f'''<section class="sec sec-light devis" id="{ident}">
  <div class="wrap">
    {corps}
    <p class="alt-call form-note">{p.get('note_rappel') or s['prenom_rappel'] + ' vous rappelle lui-même sous 24 h'}, gratuitement et sans engagement. Votre prénom et votre numéro servent uniquement à ce rappel (<a href="/confidentialite/">confidentialité</a>).</p>
    <p class="alt-call">Vous préférez en parler ? Appelez-nous au <a href="{tel}">{s['phone']}</a></p>
  </div>
</section>'''
        if hero:
            return f'''<div class="hero-form" id="{ident}">
      <div class="hf-head"><h2 class="hf-t">{titre}</h2>{f'<p class="hf-fin">Offre valable jusqu’au {fin}</p>' if p.get('offre_mois') else (f'<p class="hf-fin">{p["offre_note"]}</p>' if p.get('offre_note') else '')}</div>
      {corps}
    </div>'''
        return f'''<section class="sec sec-light devis" id="{ident}">
  <div class="wrap">
    <div class="sec-head center">{titre}<p class="lead">{f['sub']}{f'<br><span class="offre-fin">Offre valable jusqu’au {fin}.</span>' if p.get('offre_mois') else ''}</p></div>
    {corps}
    <p class="alt-call form-note">{p.get('note_rappel') or s['prenom_rappel'] + ' vous rappelle lui-même sous 24 h'}, gratuitement et sans engagement. Votre prénom et votre numéro servent uniquement à ce rappel (<a href="/confidentialite/">confidentialité</a>).</p>
    <p class="alt-call">Vous préférez en parler ? Appelez-nous au <a href="{tel}">{s['phone']}</a></p>
  </div>
</section>'''

    # Le formulaire du haut est dans le hero : texte et boutons à gauche, formulaire à droite
    # sur ordinateur ; en dessous du titre et des boutons d'appel sur mobile.
    # 01/12 (G1) : photo de fond du hero = LCP. Préchargée en WebP à la taille de l'écran ; rien à précharger sur fond uni.
    if p.get('fond'): preload_hero = ''
    elif srcset(p['img']): preload_hero = f'<link rel="preload" as="image" type="image/webp" imagesrcset="{srcset(p["img"])}" imagesizes="100vw" fetchpriority="high">\n'
    else: preload_hero = f'<link rel="preload" as="image" href="{p["img"]}" fetchpriority="high">\n'
    kw_html = kw_sections(p)
    # Navigation légère (A5/G7, billet Google du 05/02/2025) : ancres de la page, sans 2e bouton d'appel.
    nav = [('#prestations', 'Prestations', 'tn-plus')] if 'id="prestations"' in kw_html else []
    nav += [('#photos', 'Réalisations', 'tn-plus'), ('#avis', 'Avis', ''), ('#zone', 'Zone', 'tn-moyen'), ('#faq', 'FAQ', ''), ('#devis-bas', 'Contact', 'tn-plus')]
    topnav = '<nav class="topnav" aria-label="Sur cette page">' + ''.join(f'<a{_cls(c)} href="{h}">{t}</a>' for h, t, c in nav) + '</nav>'
    presta = ''.join(f'<li><a href="/{d}/"' + (' aria-current="page"' if p['path'] == f'/{d}/' else '') + f'>{t}</a></li>' for d, t in PRESTATIONS)
    devis_haut = devis_bloc('haut', f['t'], 'devis', hero=True)
    devis_bas = devis_bloc('bas', h2(f['t2']), 'devis-bas')

    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
<script>document.documentElement.classList.add('js')</script>
<!-- Balises Google chargées dès l'ouverture (07/12/2026, Emrick) ; Clarity zhq6m9ic49 au 1er geste ou 1,5 s. -->
{balises('AW-18220615555', s['gtm'], 'zhq6m9ic49')}
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{p['title']}</title>
<meta name="description" content="{p['desc']}">
<meta name="theme-color" content="#0b1827">
<meta property="og:type" content="website">
<meta property="og:title" content="{p['title']}">
<meta property="og:description" content="{p['desc']}">
<meta property="og:image" content="{s['base']}{p['img']}">
<link rel="canonical" href="{s['base']}{p['path']}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
{preload_hero}<link rel="preload" href="/fonts/geist-latin.woff2" as="font" type="font/woff2" crossorigin>
<style>
{CSS}
</style>
</head>
<body class="angles-droits"><!-- 25/11/2026 (Emrick) : modèle « ravalement » validé, angles droits + photos plus grandes sur toutes les pages -->
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={s['gtm']}"
height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
<a class="skip" href="#devis">Aller au formulaire de devis</a>

<!-- Barre du haut retirée le 22/11/2026 (Emrick) : le H1 et le formulaire remontent. -->

<!-- 25/11/2026 (Emrick) : l'entreprise dans une petite barre blanche en haut (non collante), pour séparer du hero. -->
<!-- 01/12/2026 (audit niveau de qualité A5) : logo = lien vers la page « L'entreprise » (/tonio-renov/), + petites ancres de la page. À VALIDER PAR EMRICK. -->
<header class="topbar{' topbar-bleu' if p.get('topbar_bleu') else ''}"><div class="topbar-in"><a class="brand topbar-brand" href="/" aria-label="{s['name']}, artisan à Boucau depuis 2009">{mark(bool(p.get('topbar_bleu')))}<span><b>{s['name']}</b><small>Artisan à Boucau depuis 2009</small></span></a>{topnav}</div></header>

<main id="top"{' class="form-bleu"' if p.get('form_bleu') else ''}>
<section class="hero{(' fond-uni fond-' + p['fond']) if p.get('fond') else ''}">
  {'' if p.get('fond') else '<div class="hero-bg">' + pic(p["img"], p["alt"], '100vw', attrs='width="1024" height="1024" fetchpriority="high" decoding="async"', extra=f' style="--pos:{p["pos"]}"') + '</div>'}
  <div class="hero-in">
    <div class="hero-copy">
      {h1}
      <div class="hero-cta fade" style="--d:2">
        <a class="btn btn-primary btn-stack{' btn-court' if ' ' not in p['ghost'] else ''}" href="{tel}"><span class="sh-spark" aria-hidden="true"><span class="sh-slide"><span class="sh-spin"></span></span></span><span class="sh-back" aria-hidden="true"></span>{ic("phone","btn-ph")}<span class="btn-txt"><b>{p['ghost']}</b><small>{s['phone']}</small></span></a>
      </div>
      <p class="hero-proof fade{" proof-centre" if p.get("proof_centre") else ""}" style="--d:3">{proof}</p>
    </div>
    {ring_hero}
    {devis_haut}
  </div>
</section>

{band_html}

<section class="sec sec-light gal-big" id="photos">
  <div class="wrap">
    <div class="sec-head center">{h2(p.get("gal_t", "Nos derniers chantiers sur la Côte Basque"))}</div>
    <ul class="gal-grid gal-grand reveal" style="--d:1"{' data-carousel="all"' if p.get('marquee') else ''}>
{''.join(gal_li(g) for g in gallery_photos(p['path']))}    </ul>
  </div>
</section>

<!-- Ordre validé par Emrick (24/11) : hero (formulaire prénom + téléphone) → photos en grand (carrousel auto) → avis qui défilent
     → zone → formulaire → sections score de qualité (FAQ, mots-clés) tout en bas.
     Méthode et bloc CTA à texte retirés du flux (pavés de texte). -->
<section class="sec sec-light" id="avis" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head center">{rev_h2}<p class="rev-sum reveal">{stars()}<span><b>5/5</b> · {p.get('rev_sum', 'avis vérifiés de clients de la Côte Basque et des Landes')}</span></p></div>
    <div class="rev-grid"{' data-carousel="all"' if p.get('marquee') else ''}>{''.join(revs)}</div>
  </div>
</section>


<section class="sec sec-light zone-sec" id="zone" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head center">{zone_h2}<p class="lead">{p.get('zone_lead', "<strong>Artisan local</strong> : pas d'intermédiaire, pas de sous-traitance. On connaît les toitures et les façades du secteur, exposées au vent et aux embruns.")}</p></div>
    <form class="ville-cherche" data-prenom="Tonio" role="search" action="#" autocomplete="off">
      <label class="sr-only" for="ville-q">Chercher ma ville</label>
      {ic("search", "vc-ic")}<input id="ville-q" type="search" placeholder="Chercher ma ville" enterkeyhint="search" spellcheck="false">
    </form>
    <p class="ville-res" aria-live="polite" hidden></p>
  </div>
  <div class="ville-defile" aria-label="Communes où Tonio intervient">{zones_defile}</div>
</section>
{devis_bas}
<!-- Sections score de qualité (mots-clés de la campagne) : toujours sous le dernier formulaire. -->
<section class="sec sec-dark faq-sec" id="faq">
  <div class="wrap">
    <div class="sec-head center">{faq_h2}<p class="lead reveal" style="--d:1">Une autre question ? Appelez-nous au <a href="{tel}"><strong>{s['phone']}</strong></a>.</p></div>
    <div class="faq-list">{faq}</div>{faq_plus}
  </div>
</section>
{kw_html}</main>

<footer>
  <div class="wrap foot">
    <div><a class="brand" href="#top">{mark()}<span><b>{s['name']}</b><small>{p.get('foot_tag', FOOT_TAG)}</small></span></a><p>{p.get('foot_txt') or p.get('foot_p') or FOOT_TXT}</p></div>
    <div><h4>Contact</h4><ul class="foot-liens"><li><a class="tel-foot" href="{tel}">{s['phone']}</a></li><li><a href="mailto:{s['email']}">{s['email']}</a></li><li><a href="/">L'entreprise</a></li><li>Boucau (64), Pays basque</li></ul></div>
    <nav aria-label="Prestations"><h4>Prestations</h4><ul class="foot-liens">{presta}<li><a href="/devis/">Tous nos travaux, devis gratuit</a></li></ul></nav>
  </div>
  <div class="wrap foot-bottom"><span>© 2026 {s['name']} — Tous droits réservés</span><span class="foot-legal"><a href="/mentions-legales/">Mentions légales</a><a href="/confidentialite/">Confidentialité</a><a href="https://toniorenov.fr">toniorenov.fr</a></span><span class="foot-id">{s['legal_nom']}, {s['legal_forme']} · SIRET {s['siret'].replace(' ', '&nbsp;')} · {s['adresse']}</span></div>
</footer>

<a class="fab" href="{tel}" aria-label="Appeler {s['name']} au {s['phone']}"><span class="fab-pulse" aria-hidden="true"></span><svg class="ic ring" viewBox="0 0 24 24" aria-hidden="true">{ICONS["phone"]}</svg><span>Appeler</span></a>

<script>
{JS}
</script>
{jsonld(p, s['base'] + p['path'], p['faq'])}
</body>
</html>
'''

_TAILLES = {}
def avec_dims(page):
    """Ajoute width/height à chaque <img> local qui n'en a pas (évite que la page saute au chargement sur mobile)."""
    def fix(m):
        tag = m.group(0)
        if ' width=' in tag: return tag
        src = re.search(r'src="(/[^"]+)"', tag)
        if not src: return tag
        f = os.path.join(ROOT, src.group(1).lstrip('/'))
        if f not in _TAILLES:
            try:
                from PIL import Image
                with Image.open(f) as im: _TAILLES[f] = im.size
            except Exception:
                _TAILLES[f] = None
        if not _TAILLES[f]: return tag
        w, h = _TAILLES[f]
        return tag[:-1].rstrip('/').rstrip() + f' width="{w}" height="{h}">'
    return re.sub(r'<img\b[^>]*>', fix, page)

def page_legale(titre, corps):
    s = SITE
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titre} · {s['name']}</title>
<meta name="robots" content="noindex, follow">
<meta name="theme-color" content="#0b1827">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<style>
{CSS}
</style>
</head>
<body>
<header class="legal-top"><div class="wrap"><a class="brand" href="/">{mark()}<span><b>{s['name']}</b><small>Toiture &amp; façade · Boucau</small></span></a></div></header>
<main class="wrap legal">
<h1>{titre}</h1>
{corps}
</main>
<footer><div class="wrap foot-bottom"><span>© 2026 {s['name']}</span><span class="foot-legal"><a href="/mentions-legales/">Mentions légales</a><a href="/confidentialite/">Confidentialité</a></span><span class="foot-id">{s['legal_nom']}, {s['legal_forme']} · SIRET {s['siret'].replace(' ', '&nbsp;')} · {s['adresse']}</span></div></footer>
</body>
</html>
'''

def legales():
    s = SITE
    tel = f'<a href="tel:{s["tel"]}">{s["phone"]}</a>'
    mail = f'<a href="mailto:{s["email"]}">{s["email"]}</a>'
    mentions = f'''<p>Mise à jour : 24 novembre 2026.</p>
<h2>Éditeur du site</h2>
<p>{s['name']} est le nom commercial de {s['legal_nom']}, {s['legal_forme']}.<br>
Adresse : {s['adresse']}<br>
SIREN : {s['siren']} · SIRET : {s['siret']}<br>
Immatriculé au Registre national des entreprises (RNE) le 03/03/2026.<br>
Téléphone : {tel} · E-mail : {mail}</p>
<p>Directeur de la publication : {s['legal_nom']}.</p>
<h2>Hébergement</h2>
<p>Vercel Inc., 440 N Barranca Ave #4133, Covina, CA 91723, États-Unis · vercel.com</p>
<h2>Photos et contenus</h2>
<p>Les photos de chantiers sont celles de {s['name']}. Les photos marquées « illustration » proviennent d’Unsplash. Les textes et photos de ce site ne peuvent pas être repris sans autorisation.</p>
<h2>Données personnelles</h2>
<p>Voir la page <a href="/confidentialite/">Confidentialité</a>.</p>'''
    confid = f'''<p>Mise à jour : 24 novembre 2026.</p>
<h2>Qui est responsable de vos données ?</h2>
<p>{s['legal_nom']}, {s['legal_forme']} ({s['name']}), {s['adresse']}. Contact : {mail} ou {tel}.</p>
<h2>Ce que nous recueillons et pourquoi</h2>
<ul>
<li><b>Le formulaire de devis</b> : vos réponses aux questions, votre prénom ou nom, votre téléphone et, si vous la donnez, votre ville. Ces informations servent uniquement à vous rappeler et à préparer votre devis, à votre demande.</li>
<li><b>Les appels</b> : le numéro affiché sur ce site renvoie les appels vers Tonio. Les appels peuvent être enregistrés pour suivre les demandes et améliorer le service.</li>
<li><b>La mesure des visites</b> : nous savons de quelle annonce ou de quel site vous venez et quelles actions vous faites sur la page (appel, formulaire), pour savoir quelles annonces sont utiles.</li>
</ul>
<h2>Qui y a accès ?</h2>
<p>Tonio, et le prestataire technique qui gère le formulaire, le numéro d’appel et le suivi des demandes pour son compte. Vos données ne sont jamais vendues.</p>
<h2>Combien de temps ?</h2>
<p>3 ans après notre dernier échange, sauf si vous devenez client : elles sont alors gardées le temps nécessaire au chantier, à la facturation et aux garanties.</p>
<h2>Cookies et publicité Google</h2>
<p>Ce site utilise la balise Google Ads pour mesurer les demandes venues des annonces (clic sur une annonce, appel, formulaire). Google peut déposer des cookies à cette fin. Vous pouvez les refuser dans les réglages de votre navigateur et gérer la publicité personnalisée sur adssettings.google.com.</p>
<h2>Vos droits</h2>
<p>Vous pouvez demander à consulter, corriger ou supprimer vos données, ou vous opposer à leur utilisation, en écrivant à {mail}. Si vous estimez que vos droits ne sont pas respectés, vous pouvez saisir la CNIL (cnil.fr).</p>'''
    for dossier, titre, corps in (('mentions-legales', 'Mentions légales', mentions), ('confidentialite', 'Confidentialité', confid)):
        target = os.path.join(ROOT, dossier, 'index.html')
        os.makedirs(os.path.dirname(target), exist_ok=True)
        open(target, 'w', encoding='utf-8').write(typo_fr(page_legale(titre, corps)))
        print('écrit', dossier + '/index.html')

# Copie des pages de campagne sous potentieel.fr/tonio-renov/ (dépôt emrickdesign/potentieel),
# chemins absolus préfixés. index.html, urgence/ et zinguerie/ (hors campagne) ne sont pas publiés là-bas.
POTENTIEEL = os.path.join(os.path.expanduser('~'), 'Documents', 'Potentieel site ', 'tonio-renov')
PREFIXE = '/tonio-renov'
PAGES_POTENTIEEL = ['couvreur', 'couvreur-bayonne', 'refection-toiture', 'entretien', 'ravalement', 'nettoyage-facade',
                    'peinture-interieure', 'peinture-interieure-devis', 'peinture-interieure-artisan', 'devis', 'mentions-legales', 'confidentialite']

def prefixer(page):
    page = re.sub(r'(\s(?:href|src|data-full|action|poster)=")/(?!/)', r'\1' + PREFIXE + '/', page)
    # srcset / imagesrcset : chaque URL de la liste
    page = re.sub(r'(\s(?:srcset|imagesrcset)=")([^"]*)"',
                  lambda m: m.group(1) + re.sub(r'(^|,\s*)/(?!/)', lambda n: n.group(1) + PREFIXE + '/', m.group(2)) + '"', page)
    page = re.sub(r'url\(/(?!/)', 'url(' + PREFIXE + '/', page)   # 07/12/2026 : polices du CSS en ligne
    # 01/12/2026 : /tonio-renov/ n'est plus redirigé vers /devis/ : c'est la page « L'entreprise » (page_entreprise()).
    return page

def page_entreprise():
    """Page « L'entreprise » publiée à potentieel.fr/tonio-renov/ (01/12/2026, audit A5/G7) : le logo et le pied de page
    des LP y mènent (page qui répond 200 et présente l'entreprise). Rien d'inventé : identité légale, prestations, zone."""
    s = SITE
    tel = f'<a href="tel:{s["tel"]}">{s["phone"]}</a>'
    mail = f'<a href="mailto:{s["email"]}">{s["email"]}</a>'
    liens = ''.join(f'<li><a href="/{d}/">{t}</a></li>' for d, t in PRESTATIONS)
    villes = ', '.join(ZONES[:-1]) + ' et ' + ZONES[-1]
    url = s['base'] + '/'
    corps = f'''<p>{s['name']} est l’entreprise de {s['legal_nom']}, artisan installé à Boucau (64) depuis 2009. Tonio vient lui-même voir vos travaux, fait le devis et réalise le chantier : toiture, charpente, façade et peinture, sur la Côte Basque et le sud des Landes.</p>
<h2>Nos prestations</h2>
<ul>{liens}<li><a href="/devis/">Tous nos travaux : demander un devis gratuit</a></li></ul>
<h2>Où intervient Tonio ?</h2>
<p>{villes}.</p>
<h2>Nous contacter</h2>
<p>Téléphone : {tel} · E-mail : {mail}<br>Adresse : {s['adresse']}</p>
<p>Devis gratuit. Travaux couverts par la garantie décennale et l’assurance RC Pro.</p>
<h2>Informations légales</h2>
<p>{s['legal_nom']}, {s['legal_forme']} · SIREN {s['siren']} · SIRET {s['siret']}. Voir les <a href="/mentions-legales/">mentions légales</a> et la page <a href="/confidentialite/">confidentialité</a>.</p>'''
    page = page_legale(f"{s['name']}, artisan couvreur et peintre à Boucau", corps)
    page = page.replace('<meta name="robots" content="noindex, follow">',
                        '<meta name="description" content="' + s['name'] + ', artisan à Boucau depuis 2009 : réparation, réfection et nettoyage de toiture, charpente, façade et peinture intérieure sur la Côte Basque et le sud des Landes. Devis gratuit, garantie décennale.">\n'
                        f'<link rel="canonical" href="{url}">\n' + jsonld(None, url), 1)
    page = page.replace(f"<title>{s['name']}, artisan couvreur et peintre à Boucau · {s['name']}</title>", f"<title>{s['name']} · artisan couvreur et peintre à Boucau</title>", 1)
    return typo_fr(page)

# Plan du site de potentieel.fr : bloc Tonio entre deux repères (le blog réécrit le sien de la même façon).
SITEMAP = os.path.join(os.path.dirname(POTENTIEEL), 'sitemap.xml')
def sitemap_potentieel():
    if not os.path.exists(SITEMAP): print('sitemap.xml absent, sauté'); return
    import datetime
    jour = datetime.date.today().isoformat()
    urls = [''] + [d + '/' for d, _ in PRESTATIONS] + ['peinture-interieure-devis/', 'devis/']
    bloc = '  <!-- tonio-renov:debut -->\n' + ''.join(
        f'  <url>\n    <loc>{SITE["base"]}/{u}</loc>\n    <lastmod>{jour}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>{"0.5" if u else "0.4"}</priority>\n  </url>\n' for u in urls) + '  <!-- tonio-renov:fin -->\n'
    sm = open(SITEMAP, encoding='utf-8').read()
    if '<!-- tonio-renov:debut -->' in sm:
        sm = re.sub(r'  <!-- tonio-renov:debut -->.*?<!-- tonio-renov:fin -->\n', lambda m: bloc, sm, flags=re.S)
    else:
        sm = sm.replace('</urlset>', bloc + '</urlset>', 1)
    open(SITEMAP, 'w', encoding='utf-8').write(sm)
    print('sitemap.xml : bloc tonio-renov à jour (' + str(len(urls)) + ' URL)')

def controle_promesses(nom, page):
    """G9/A4 : une même page ne doit pas dire deux choses différentes sur la garantie ou le délai. Alerte au build
    (texte visible + title + meta, sans scripts ni styles). Mettre STRICT = True pour bloquer le build."""
    t = re.sub(r'(?s)<script.*?</script>|<style.*?</style>', ' ', page)
    t = html.unescape(re.sub(r'<(?:title|meta)[^>]*?(?:content="([^"]*)")?[^>]*>', lambda m: ' ' + (m.group(1) or '') + ' ', t))
    t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t)).replace('\u00a0', ' ')
    pb = []
    if re.search(r'garantie à vie|garantie[^.]{0,25}à vie', t, re.I) and re.search(r'(reprise|garantie|garanti)[^.]{0,40}\b2 ans\b', t, re.I):
        pb.append('« garantie à vie » et une garantie de « 2 ans »')
    if re.search(r'(intervention|intervient|intervenir|passe|déplace)[^.]{0,40}sous 24 ?h', t, re.I) and re.search(r'(intervention|intervient|intervenir|passe|déplace)[^.]{0,40}(sous|souvent sous) 48 ?h', t, re.I):
        pb.append('intervention « sous 24 h » et « sous 48 h »')
    for x in pb:
        msg = f'PROMESSES CONTRADICTOIRES sur {nom} : {x}'
        if STRICT: raise SystemExit(msg)
        print('  ATTENTION', msg)
STRICT = False

def publier_potentieel():
    import shutil
    if not os.path.isdir(os.path.dirname(POTENTIEEL)):
        print('dépôt potentieel absent, copie sautée'); return
    for d in PAGES_POTENTIEEL:
        src = os.path.join(ROOT, d, 'index.html'); dst = os.path.join(POTENTIEEL, d, 'index.html')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'w', encoding='utf-8').write(prefixer(open(src, encoding='utf-8').read()))
    open(os.path.join(POTENTIEEL, 'index.html'), 'w', encoding='utf-8').write(prefixer(page_entreprise()))
    sitemap_potentieel()
    for f in ('favicon.svg', 'roof.jpg', 'facade.jpg'):
        shutil.copy2(os.path.join(ROOT, f), os.path.join(POTENTIEEL, f))
    shutil.copytree(os.path.join(ROOT, 'img'), os.path.join(POTENTIEEL, 'img'), dirs_exist_ok=True)
    shutil.copytree(os.path.join(ROOT, 'fonts'), os.path.join(POTENTIEEL, 'fonts'), dirs_exist_ok=True)
    print('copié sous', POTENTIEEL, ':', ', '.join(PAGES_POTENTIEEL), "+ index.html (L'entreprise)")

if __name__ == '__main__':
    for p in PAGES:
        d = seo_json(p)
        if d and d.get('title'): p['title'] = d['title']
        if d and d.get('desc'): p['desc'] = d['desc']
        target = os.path.join(ROOT, p['out'])
        os.makedirs(os.path.dirname(target), exist_ok=True)
        page = avec_dims(typo_fr(mois_courant(render(p))))
        open(target, 'w', encoding='utf-8').write(page)
        print('écrit', p['out'], f'{os.path.getsize(target)//1024} Ko')
        if p['out'].split('/')[0] in PAGES_POTENTIEEL: controle_promesses(p['out'], page)
    fav = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#fff"/>'
           '<g transform="translate(4 15) scale(.0968)"><g transform="translate(-395 -438)">'
           '<polygon fill="#152c48" points="704,442 1008,695 934,695 704,505 476,695 400,695 505,607 505,514 562,514 562,558"/>'
           '<polygon fill="#8c1c2c" points="704,532 901,695 869,695 704,562 539,695 507,695"/></g></g></svg>')
    open(os.path.join(ROOT, 'favicon.svg'), 'w', encoding='utf-8').write(fav)
    legales()
    publier_potentieel()
