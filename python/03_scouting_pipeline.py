"""
PIPELINE PRINCIPAL : Algorithme de scouting football

Étapes :
    1. Lecture des données depuis MySQL (via la vue v_player_full)
    2. Enrichissement via une API externe (REST Countries -> continent, region)
    3. Application d'un algorithme de scouting (style RFM adapté au foot)
    4. Écriture des résultats enrichis dans une nouvelle table : scouting_results

L'algorithme : un Scoring 'Scouting Index' qui combine 3 dimensions :
    - PERFORMANCE  : goal contributions + précision passes
    - POTENTIAL    : score basé sur l'âge (jeunes valorisés)
    - VALUE        : rapport perf/prix (joueurs sous-évalués valorisés)

Chaque joueur reçoit un score de 1 à 5 sur chaque dimension,
puis un score global et une segmentation en 4 catégories :
    - "Star confirmée"     (score élevé sur tout)
    - "Pépite à signer"    (jeune + sous-évalué + bonne perf)
    - "Joueur expérimenté" (vieux mais performant)
    - "À surveiller"       (le reste)
"""

import os
import pandas as pd
import numpy as np
import requests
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

ENGINE = create_engine(
    f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{DB_NAME}"
)


# ===========================================================================
# 1. LECTURE DE LA BASE
# ===========================================================================
def load_players_from_db() -> pd.DataFrame:
    """Lit la vue v_player_full pour récupérer toutes les données consolidées."""
    print("[1/4] Lecture des donnees depuis MySQL (vue v_player_full)...")
    query = "SELECT * FROM v_player_full"
    df = pd.read_sql(query, ENGINE)
    print(f"      -> {len(df)} joueurs chargés.")
    return df


# ===========================================================================
# 2. APPEL API EXTERNE — REST Countries
# ===========================================================================
def enrich_with_country_api(df: pd.DataFrame) -> pd.DataFrame:
    """
    Enrichit le DataFrame avec des infos sur le pays du joueur via
    l'API publique REST Countries (https://restcountries.com).

    On récupère pour chaque nationalité unique :
        - le continent  (region)
        - la sous-région (subregion)
        - la population

    Cela permet d'analyser le marché par zone géographique
    (ex: marché sud-américain, marché africain...).
    """
    print("[2/4] Enrichissement via l'API REST Countries...")

    # On collecte les nationalites uniques pour limiter les appels
    countries = df["nationality"].unique()
    enrichment = {}

    for country in countries:
        try:
            url = f"https://restcountries.com/v3.1/name/{country}"
            response = requests.get(url, params={"fullText": "false"}, timeout=10)
            if response.status_code == 200:
                data = response.json()[0]  # on prend le premier match
                enrichment[country] = {
                    "continent": data.get("region", "Unknown"),
                    "subregion": data.get("subregion", "Unknown"),
                    "population": data.get("population", 0),
                }
            else:
                enrichment[country] = {
                    "continent": "Unknown", "subregion": "Unknown", "population": 0
                }
        except Exception as e:
            print(f"      ! Echec API pour {country} : {e}")
            enrichment[country] = {
                "continent": "Unknown", "subregion": "Unknown", "population": 0
            }

    # On ajoute les colonnes
    df["continent"]  = df["nationality"].map(lambda c: enrichment[c]["continent"])
    df["subregion"]  = df["nationality"].map(lambda c: enrichment[c]["subregion"])
    df["population"] = df["nationality"].map(lambda c: enrichment[c]["population"])

    print(f"      -> {len(enrichment)} pays enrichis.")
    return df


# ===========================================================================
# 3. ALGORITHME DE SCOUTING
# ===========================================================================
def score_dimension(series: pd.Series, ascending: bool = True, bins: int = 5) -> pd.Series:
    """
    Convertit une série numérique en un score de 1 à `bins` (par quintiles).

    :param series: série pandas numérique
    :param ascending: si True, les plus grandes valeurs ont le score le plus élevé
    :param bins: nombre de classes (5 par défaut = quintiles)
    :return: série de scores entiers 1 à `bins`
    """
    # qcut peut échouer si trop de duplicates -> on utilise rank
    ranks = series.rank(method="first", ascending=ascending)
    return pd.qcut(ranks, q=bins, labels=range(1, bins + 1)).astype(int)


def compute_scouting_scores(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calcule 3 sous-scores + 1 score global + segmentation.
    """
    print("[3/4] Application de l'algorithme de scouting...")

    df = df.copy()

    # ---- DIMENSION 1 : PERFORMANCE ----
    # Combinaison de goal_contributions et pass_accuracy
    df["perf_raw"] = df["goal_contributions"] * 1.0 + df["pass_accuracy"] * 0.1
    df["score_performance"] = score_dimension(df["perf_raw"], ascending=True)

    # ---- DIMENSION 2 : POTENTIAL (lié à l'âge) ----
    # Plus on est jeune, mieux c'est : on inverse l'âge
    df["potential_raw"] = -df["age"]  # négatif pour que 'ascending=True' donne le bon classement
    df["score_potential"] = score_dimension(df["potential_raw"], ascending=True)

    # ---- DIMENSION 3 : VALUE (rapport perf/prix) ----
    # Joueurs sous-évalués : beaucoup de contributions pour peu de millions
    df["value_raw"] = df["goal_contributions"] / df["market_value_meur"].replace(0, np.nan)
    df["value_raw"] = df["value_raw"].fillna(0)
    df["score_value"] = score_dimension(df["value_raw"], ascending=True)

    # ---- SCORE GLOBAL ----
    df["scouting_score"] = (
        df["score_performance"] + df["score_potential"] + df["score_value"]
    )

    # ---- SEGMENTATION ----
    def segment_player(row):
        if row["score_performance"] >= 4 and row["score_potential"] >= 4:
            return "Pépite à signer"
        elif row["score_performance"] >= 4 and row["score_value"] >= 4:
            return "Bonne affaire"
        elif row["score_performance"] >= 4:
            return "Star confirmée"
        elif row["score_potential"] >= 4 and row["score_value"] >= 4:
            return "Jeune prometteur"
        elif row["score_potential"] <= 2 and row["score_performance"] >= 3:
            return "Joueur expérimenté"
        else:
            return "À surveiller"

    df["segment"] = df.apply(segment_player, axis=1)

    print("      -> Scoring termine.")
    print("\n      Repartition des segments :")
    print(df["segment"].value_counts().to_string())
    print()
    return df


# ===========================================================================
# 4. ÉCRITURE EN BASE
# ===========================================================================
def write_results_to_db(df: pd.DataFrame, table_name: str = "scouting_results"):
    """Écrit les résultats enrichis dans une nouvelle table MySQL."""
    print(f"[4/4] Ecriture des resultats dans la table '{table_name}'...")

    # On selectionne les colonnes utiles
    output_cols = [
        "player_id", "full_name", "nationality", "continent", "subregion",
        "age", "position", "club_name", "league_name",
        "market_value_meur", "matches", "goals", "assists",
        "pass_accuracy", "goal_contributions",
        "score_performance", "score_potential", "score_value",
        "scouting_score", "segment"
    ]
    out_df = df[output_cols].copy()

    out_df.to_sql(table_name, con=ENGINE, if_exists="replace", index=False)
    print(f"      -> {len(out_df)} lignes ecrites dans '{table_name}'.")


# ===========================================================================
# MAIN
# ===========================================================================
def main():
    print("=" * 60)
    print(" PIPELINE DE SCOUTING FOOTBALL ")
    print("=" * 60)

    df = load_players_from_db()
    df = enrich_with_country_api(df)
    df = compute_scouting_scores(df)
    write_results_to_db(df)

    print("=" * 60)
    print(" PIPELINE TERMINE - Lancez maintenant le dashboard : ")
    print("   python dashboard/app.py")
    print("=" * 60)


if __name__ == "__main__":
    main()
