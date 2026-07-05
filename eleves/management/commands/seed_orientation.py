"""
Peuple la base avec des données de référence :
- Matières scolaires
- Questions du test RIASEC (24 questions, 4 par dimension)
- Filières universitaires avec leurs critères de notation

Usage : python manage.py seed_orientation
"""
from django.core.management.base import BaseCommand
from eleves.models import Matiere
from tests_orientation.models import Question
from filieres.models import Filiere, CritereMatiere

MATIERES = [
    ("Mathématiques", "MATH"),
    ("Physique-Chimie", "PC"),
    ("Sciences de la Vie et de la Terre", "SVT"),
    ("Français", "FR"),
    ("Philosophie", "PHILO"),
    ("Anglais", "ANG"),
    ("Histoire-Géographie", "HG"),
    ("Économie", "ECO"),
    ("Informatique", "INFO"),
    ("Arts Plastiques", "ARTS"),
]

QUESTIONS_RIASEC = [
    ("R", "J'aime réparer des objets mécaniques ou électroniques."),
    ("R", "Je préfère travailler avec mes mains plutôt que derrière un bureau."),
    ("R", "Les activités de plein air et le sport me plaisent particulièrement."),
    ("R", "Je suis à l'aise avec les outils, les machines ou les appareils techniques."),

    ("I", "J'aime résoudre des problèmes complexes et logiques."),
    ("I", "Je suis curieux(se) de comprendre comment les choses fonctionnent en profondeur."),
    ("I", "Les sciences et les mathématiques m'intéressent beaucoup."),
    ("I", "J'aime faire des recherches et analyser des données."),

    ("A", "J'aime créer, dessiner, écrire ou composer."),
    ("A", "Je préfère les activités où je peux exprimer mon imagination."),
    ("A", "La musique, le théâtre ou les arts visuels m'attirent."),
    ("A", "J'aime sortir des sentiers battus et proposer des idées originales."),

    ("S", "J'aime aider, conseiller ou accompagner les autres."),
    ("S", "Travailler en équipe me motive plus que travailler seul(e)."),
    ("S", "Enseigner ou expliquer quelque chose à quelqu'un me plaît."),
    ("S", "Je suis sensible aux problèmes sociaux de mon entourage."),

    ("E", "J'aime prendre des initiatives et diriger un projet."),
    ("E", "Convaincre les autres de mes idées me vient naturellement."),
    ("E", "L'entrepreneuriat et le monde des affaires m'intéressent."),
    ("E", "J'aime relever des défis et prendre des décisions rapidement."),

    ("C", "J'aime organiser, classer et planifier mes activités."),
    ("C", "Le travail précis avec des chiffres ou des données me plaît."),
    ("C", "Je suis rigoureux(se) et attentif(ve) aux détails."),
    ("C", "Je préfère suivre des procédures claires plutôt qu'improviser."),
]

# (nom, code, domaine, description, debouches, duree, series, riasec, criteres[(code_matiere, coef)])
FILIERES = [
    (
        "Informatique & Génie Logiciel", "INFO-GL", "info_tech",
        "Conception et développement de logiciels, applications et systèmes informatiques.",
        "Développeur, ingénieur logiciel, architecte système, data scientist.",
        3, "S1,S2,S3", "IR",
        [("MATH", 3), ("PC", 2), ("INFO", 3)]
    ),
    (
        "Médecine", "MED", "sante",
        "Formation au diagnostic et au traitement des maladies, en vue de l'exercice médical.",
        "Médecin généraliste, médecin spécialiste, chercheur en santé.",
        7, "S1,S2", "IS",
        [("SVT", 3), ("PC", 2), ("MATH", 1)]
    ),
    (
        "Droit", "DROIT", "droit_sp",
        "Étude des règles juridiques régissant la société, les institutions et les relations entre personnes.",
        "Avocat, magistrat, juriste d'entreprise, notaire.",
        4, "L,L2,G", "SE",
        [("FR", 2), ("HG", 2), ("PHILO", 2)]
    ),
    (
        "Économie & Gestion", "ECO-GEST", "eco_gestion",
        "Analyse économique, gestion d'entreprise, management et stratégie.",
        "Économiste, contrôleur de gestion, chargé d'études, manager.",
        3, "G,S1,S2", "EC",
        [("MATH", 2), ("ECO", 3), ("FR", 1)]
    ),
    (
        "Sciences Politiques", "SC-PO", "droit_sp",
        "Étude des systèmes politiques, des institutions et des relations internationales.",
        "Diplomate, analyste politique, journaliste, chargé de communication institutionnelle.",
        4, "L,G", "SE",
        [("HG", 3), ("FR", 2), ("PHILO", 2)]
    ),
    (
        "Génie Civil", "GC", "sciences",
        "Conception, construction et entretien des infrastructures (bâtiments, routes, ponts).",
        "Ingénieur BTP, conducteur de travaux, urbaniste.",
        5, "S1,S3", "RI",
        [("MATH", 3), ("PC", 3)]
    ),
    (
        "Lettres Modernes & Linguistique", "LETTRES", "lettres_shs",
        "Étude approfondie de la langue, de la littérature et de la communication.",
        "Professeur de lettres, traducteur, rédacteur, éditeur.",
        3, "L,L2", "AS",
        [("FR", 3), ("ANG", 2), ("PHILO", 1)]
    ),
    (
        "Pharmacie", "PHARMA", "sante",
        "Formation à la conception, au contrôle et à la délivrance des médicaments.",
        "Pharmacien d'officine, pharmacien hospitalier, industrie pharmaceutique.",
        6, "S1,S2", "IC",
        [("SVT", 3), ("PC", 2), ("MATH", 1)]
    ),
    (
        "Arts & Design", "ARTS-DESIGN", "arts",
        "Formation à la création visuelle, au design graphique et aux arts appliqués.",
        "Designer graphique, illustrateur, directeur artistique, architecte d'intérieur.",
        3, "L,L2,G", "AR",
        [("ARTS", 3), ("FR", 1)]
    ),
    (
        "Génie Électrique & Télécoms", "GE-TELECOM", "sciences",
        "Conception de systèmes électriques, électroniques et de télécommunication.",
        "Ingénieur télécoms, ingénieur réseaux, électrotechnicien.",
        5, "S1,S3", "RI",
        [("PC", 3), ("MATH", 3)]
    ),
    (
        "Sciences de l'Éducation", "SC-EDUC", "lettres_shs",
        "Étude des méthodes d'enseignement, de la pédagogie et du développement de l'enfant.",
        "Enseignant, conseiller pédagogique, formateur, inspecteur de l'éducation.",
        3, "L,L2,G", "SA",
        [("FR", 2), ("PHILO", 2), ("HG", 1)]
    ),
    (
        "Comptabilité & Finance", "COMPTA-FIN", "eco_gestion",
        "Formation à la gestion financière, la comptabilité et l'audit des organisations.",
        "Comptable, auditeur, contrôleur financier, expert-comptable.",
        3, "G", "CE",
        [("MATH", 2), ("ECO", 2), ("FR", 1)]
    ),
]


class Command(BaseCommand):
    help = "Peuple la base avec les matières, les questions RIASEC et les filières de référence"

    def handle(self, *args, **options):
        nb_matieres = 0
        matiere_objs = {}
        for nom, code in MATIERES:
            m, created = Matiere.objects.get_or_create(code=code, defaults={'nom': nom})
            matiere_objs[code] = m
            if created:
                nb_matieres += 1
        self.stdout.write(self.style.SUCCESS(f"  + {nb_matieres} matière(s) créée(s)"))

        nb_questions = 0
        for i, (categorie, enonce) in enumerate(QUESTIONS_RIASEC, start=1):
            _, created = Question.objects.get_or_create(
                enonce=enonce, defaults={'categorie': categorie, 'ordre': i}
            )
            if created:
                nb_questions += 1
        self.stdout.write(self.style.SUCCESS(f"  + {nb_questions} question(s) RIASEC créée(s)"))

        nb_filieres = 0
        nb_criteres = 0
        for nom, code, domaine, desc, debouches, duree, series, riasec, criteres in FILIERES:
            filiere, created = Filiere.objects.get_or_create(
                code=code,
                defaults={
                    'nom': nom, 'domaine': domaine, 'description': desc, 'debouches': debouches,
                    'duree_annees': duree, 'series_bac_recommandees': series, 'riasec_profil': riasec,
                }
            )
            if created:
                nb_filieres += 1

            for code_matiere, coef in criteres:
                _, c_created = CritereMatiere.objects.get_or_create(
                    filiere=filiere, matiere=matiere_objs[code_matiere],
                    defaults={'coefficient': coef}
                )
                if c_created:
                    nb_criteres += 1

        self.stdout.write(self.style.SUCCESS(f"  + {nb_filieres} filière(s) créée(s), {nb_criteres} critère(s) créé(s)"))
        self.stdout.write(self.style.SUCCESS(
            f"\n✅ Terminé. Total en base : {Matiere.objects.count()} matières, "
            f"{Question.objects.count()} questions, {Filiere.objects.count()} filières."
        ))
