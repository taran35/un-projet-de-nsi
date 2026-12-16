import datetime as d
import sqlite3
from contextlib import closing

def creer_base():
    with closing(sqlite3.connect("bdd.db")) as connexion:
        curseur = connexion.cursor()

        curseur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT, 
                pseudo TEXT NOT NULL
                )
        """)

        curseur.execute("""
            CREATE TABLE IF NOT EXISTS data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                map_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                score INTEGER NOT NULL,
                date DATETIME NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        colonnes_data = {
            colonne[1] for colonne in curseur.execute("PRAGMA table_info(data)")
        }
        if "map_id" not in colonnes_data:
            curseur.execute(
                "ALTER TABLE data ADD COLUMN map_id INTEGER NOT NULL DEFAULT 0"
            )

        connexion.commit()


def login(pseudo):
    creer_base()
    with closing(sqlite3.connect("bdd.db")) as connexion:
        with connexion:
            curseur = connexion.cursor()

            curseur.execute(
                "SELECT 1 FROM users WHERE pseudo = ?",
                (pseudo,)
            )
            exist = curseur.fetchone() is not None

            if not exist:
                curseur.execute(
                    "INSERT INTO users (pseudo) VALUES (?)",
                    (pseudo,)
                )

        return pseudo

def meilleur_score(pseudo, map_id):
    creer_base()
    with closing(sqlite3.connect("bdd.db")) as connexion:
        curseur = connexion.cursor()
        curseur.execute(
            "SELECT id FROM users WHERE pseudo = ? LIMIT 1",
            (pseudo,)
        )
        utilisateur = curseur.fetchone()
        if utilisateur is None:
            raise ValueError(f"Utilisateur inconnu : {pseudo}")

        meilleur = curseur.execute(
            "SELECT MAX(score) FROM data WHERE user_id = ? AND map_id = ?",
            (utilisateur[0], map_id)
        ).fetchone()[0]
        return meilleur

def insert_score(pseudo, map_id, score, date=None):
    creer_base()
    with closing(sqlite3.connect("bdd.db")) as connexion:
        with connexion:
            curseur = connexion.cursor()

            curseur.execute(
                "SELECT id FROM users WHERE pseudo = ? LIMIT 1",
                (pseudo,)
            )
            utilisateur = curseur.fetchone()
            if utilisateur is None:
                raise ValueError(f"Utilisateur inconnu : {pseudo}")
            user_id = utilisateur[0]

            meilleur_score = curseur.execute(
                "SELECT MAX(score) FROM data WHERE user_id = ? AND map_id = ?",
                (user_id, map_id)
            ).fetchone()[0]
            if meilleur_score is not None and score <= meilleur_score:
                return False

            curseur.execute(
                "INSERT INTO data (map_id, user_id, score, date) VALUES (?, ?, ?, ?)",
                (map_id, user_id, score, date or d.datetime.now())
            )
        return True
