"""
Charge les CSV générés dans la base MySQL 'football_scouting'.

Étapes :
    1. Se connecte à MySQL et crée la base via le script schema.sql
    2. Charge tous les CSV dans leurs tables respectives avec pandas

Prérequis :
    pip install -r requirements.txt
    Fichier .env à la racine avec :
        MYSQL_USER, MYSQL_PASSWORD, MYSQL_HOST, MYSQL_PORT
"""

import os
import re
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = os.getenv("MYSQL_PORT", "3306")
DB_NAME = "football_scouting"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
SQL_FILE = os.path.join(BASE_DIR, "sql", "schema.sql")


def get_engine(with_db: bool = True):
    """
    Crée un engine SQLAlchemy vers MySQL.

    :param with_db: si True, se connecte à la base football_scouting.
                    Si False, se connecte au serveur sans préciser de base.
    :return: SQLAlchemy Engine
    """
    db_suffix = f"/{DB_NAME}" if with_db else ""
    url = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}{db_suffix}"
    return create_engine(url)


def split_sql_statements(sql_script: str) -> list:
    """
    Découpe un script SQL en statements en gérant les blocs DELIMITER //.

    Les fonctions/procédures stockées utilisent // comme délimiteur car
    elles contiennent des ; internes.

    :param sql_script: contenu brut du fichier .sql
    :return: liste de statements SQL prêts à être exécutés
    """
    # On enlève les commentaires en ligne pour simplifier
    cleaned_lines = []
    for line in sql_script.split("\n"):
        # Garde la ligne sauf si c'est un commentaire pur
        if not line.strip().startswith("--"):
            cleaned_lines.append(line)
    sql = "\n".join(cleaned_lines)

    statements = []
    # On capture les blocs DELIMITER // ... // DELIMITER ; en premier
    routine_pattern = re.compile(
        r"DELIMITER\s+//(.*?)//\s*DELIMITER\s+;",
        re.DOTALL | re.IGNORECASE
    )
    for match in routine_pattern.finditer(sql):
        statements.append(match.group(1).strip())

    # On retire ces blocs du SQL restant
    sql_without_routines = routine_pattern.sub("", sql)

    # On split le reste sur ;
    for stmt in sql_without_routines.split(";"):
        stmt = stmt.strip()
        if stmt:
            statements.append(stmt)

    return statements


def run_schema_sql():
    """Exécute schema.sql : création BDD, tables, vue, fonction."""
    print("[1/2] Execution de schema.sql ...")

    with open(SQL_FILE, "r", encoding="utf-8") as f:
        sql_script = f.read()

    statements = split_sql_statements(sql_script)

    # On execute d'abord la partie hors-base (CREATE DATABASE)
    engine_no_db = get_engine(with_db=False)
    db_created = False
    with engine_no_db.connect() as conn:
        for stmt in statements:
            upper = stmt.upper().lstrip()
            if upper.startswith(("DROP DATABASE", "CREATE DATABASE", "USE ")):
                try:
                    conn.execute(text(stmt))
                    conn.commit()
                    if upper.startswith("CREATE DATABASE"):
                        db_created = True
                except Exception as e:
                    print(f"     ! {e}")

    # Puis le reste avec la base selectionnee
    engine = get_engine(with_db=True)
    with engine.connect() as conn:
        for stmt in statements:
            upper = stmt.upper().lstrip()
            # Skip les statements deja executes
            if upper.startswith(("DROP DATABASE", "CREATE DATABASE", "USE ")):
                continue
            # Skip les SELECT/WITH d'exemple en bas de fichier
            if upper.startswith(("SELECT", "WITH")):
                continue
            try:
                conn.execute(text(stmt))
                conn.commit()
            except Exception as e:
                print(f"     ! Erreur : {str(e)[:120]}")

    print("     -> Base creee avec tables, vue et fonction.\n")


def load_csv_to_table(engine, csv_file: str, table_name: str):
    """
    Charge un CSV dans une table MySQL existante.

    :param engine: SQLAlchemy engine pointant vers la base
    :param csv_file: nom du fichier CSV (relatif a /data)
    :param table_name: nom de la table cible
    """
    csv_path = os.path.join(DATA_DIR, csv_file)
    df = pd.read_csv(csv_path)
    df.to_sql(table_name, con=engine, if_exists="append", index=False)
    print(f"     -> {table_name:25s}  ({len(df)} lignes)")


def load_all_data():
    """Charge tous les CSV dans la base dans l'ordre des cles etrangeres."""
    print("[2/2] Chargement des donnees CSV ...")
    engine = get_engine(with_db=True)

    # ORDRE IMPORTANT : respecte les contraintes de cles etrangeres
    load_csv_to_table(engine, "leagues.csv",      "leagues")
    load_csv_to_table(engine, "clubs.csv",        "clubs")
    load_csv_to_table(engine, "competitions.csv", "competitions")
    load_csv_to_table(engine, "players.csv",      "players")
    load_csv_to_table(engine, "performances.csv", "performances")
    load_csv_to_table(engine, "player_competitions.csv", "player_competitions")

    print("\n     -> Donnees chargees avec succes.")


def main():
    print("=" * 60)
    print(" CHARGEMENT DE LA BASE football_scouting ")
    print("=" * 60)
    run_schema_sql()
    load_all_data()
    print("=" * 60)
    print(" Prochaine etape : python python/03_scouting_pipeline.py")
    print("=" * 60)


if __name__ == "__main__":
    main()
