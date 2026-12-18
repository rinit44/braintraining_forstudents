# Braintraining

Application Python (Tkinter) d'exercices interactifs, reliée à une base de données MySQL.
Elle enregistre les résultats des élèves et gère les utilisateurs (élèves et profs).

Projet réalisé dans le cadre de la formation CFC informaticien (module PRO DB PY).

## Fonctionnalités

- Exercices : GEO01, INFO02, INFO05
- Enregistrement des résultats (durée, nombre d'essais, nombre de réussites)
- Écran des résultats avec filtres (élève, exercice, dates), totaux et pagination
- Création, modification et suppression des résultats (profs)
- Connexion et inscription, mots de passe hashés avec bcrypt
- Gestion des élèves par les profs (niveau 1 = élève, niveau 2 = prof)

## Prérequis

- Python 3
- MySQL 8.0

## Installation

1. Cloner le dépôt :

   ```bash
   git clone https://github.com/rinit44/braintraining_forstudents.git
   cd braintraining_forstudents
   ```

2. Installer les dépendances :

   ```bash
   pip install -r requirements.txt
   ```

3. Créer la base de données en exécutant le script `create_database.sql` dans MySQL.

4. Copier `src/db_config_example.py` en `src/db_config.py` et y mettre vos paramètres de connexion.
   Ce fichier n'est pas versionné.

## Lancement

```bash
cd src
python menu.py
```

## Structure

```
create_database.sql   Script de création de la base de données
requirements.txt      Dépendances Python
doc/                  MCD et MLD
img/                  Images des exercices
src/
  menu.py             Menu principal (point d'entrée)
  geo01.py            Exercices
  info02.py
  info05.py
  resultats.py        Écran des résultats
  database.py         Accès à la base de données
```

## Contact

- Propriétaire du dépôt : frederique.andolfatto@eduvaud.ch
- Enseignant ayant créé le projet de base : jeanphilippe.chavey@eduvaud.ch
