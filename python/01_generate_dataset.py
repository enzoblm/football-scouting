"""
Génération d'un dataset football réaliste pour le projet de scouting.
Inspiré de la structure des datasets Kaggle 'FIFA players' et 'Transfermarkt'.

Tables générées (CSV) :
  - clubs.csv          : clubs européens
  - leagues.csv        : championnats
  - players.csv        : joueurs avec stats et valeur marchande
  - performances.csv   : stats saisonnières par joueur
  - competitions.csv   : compétitions (Ligue des Champions, Europa League...)
  - player_competitions.csv : table de liaison many-to-many

Auteur : Enzo - INSEEC MSc2 Manager Data Marketing
"""

import csv
import random
import os

random.seed(42)  # Pour la reproductibilité

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. LEAGUES (championnats)
# ---------------------------------------------------------------------------
leagues = [
    (1, "Ligue 1", "France", 1),
    (2, "Premier League", "Angleterre", 1),
    (3, "La Liga", "Espagne", 1),
    (4, "Bundesliga", "Allemagne", 1),
    (5, "Serie A", "Italie", 1),
    (6, "Liga Portugal", "Portugal", 1),
    (7, "Eredivisie", "Pays-Bas", 1),
]

# ---------------------------------------------------------------------------
# 2. CLUBS
# ---------------------------------------------------------------------------
clubs_data = [
    # Ligue 1
    ("Paris Saint-Germain", 1, "Paris", 845.0),
    ("Olympique de Marseille", 1, "Marseille", 215.0),
    ("Olympique Lyonnais", 1, "Lyon", 195.0),
    ("AS Monaco", 1, "Monaco", 310.0),
    ("Lille OSC", 1, "Lille", 175.0),
    ("OGC Nice", 1, "Nice", 165.0),
    # Premier League
    ("Manchester City", 2, "Manchester", 1280.0),
    ("Arsenal", 2, "Londres", 1150.0),
    ("Liverpool", 2, "Liverpool", 1080.0),
    ("Chelsea", 2, "Londres", 920.0),
    ("Manchester United", 2, "Manchester", 780.0),
    ("Tottenham", 2, "Londres", 870.0),
    # La Liga
    ("Real Madrid", 3, "Madrid", 1320.0),
    ("FC Barcelone", 3, "Barcelone", 1100.0),
    ("Atletico Madrid", 3, "Madrid", 615.0),
    ("Real Sociedad", 3, "San Sebastian", 310.0),
    # Bundesliga
    ("Bayern Munich", 4, "Munich", 940.0),
    ("Borussia Dortmund", 4, "Dortmund", 580.0),
    ("RB Leipzig", 4, "Leipzig", 510.0),
    ("Bayer Leverkusen", 4, "Leverkusen", 640.0),
    # Serie A
    ("Inter Milan", 5, "Milan", 720.0),
    ("Juventus", 5, "Turin", 615.0),
    ("AC Milan", 5, "Milan", 590.0),
    ("Napoli", 5, "Naples", 550.0),
    ("AS Roma", 5, "Rome", 420.0),
    # Liga Portugal
    ("Benfica", 6, "Lisbonne", 380.0),
    ("Porto", 6, "Porto", 320.0),
    ("Sporting CP", 6, "Lisbonne", 295.0),
    # Eredivisie
    ("Ajax", 7, "Amsterdam", 240.0),
    ("PSV Eindhoven", 7, "Eindhoven", 215.0),
    ("Feyenoord", 7, "Rotterdam", 195.0),
]

clubs = []
for idx, (name, league_id, city, value) in enumerate(clubs_data, start=1):
    clubs.append((idx, name, league_id, city, value))

# ---------------------------------------------------------------------------
# 3. COMPETITIONS
# ---------------------------------------------------------------------------
competitions = [
    (1, "UEFA Champions League", "Europe", "Club"),
    (2, "UEFA Europa League", "Europe", "Club"),
    (3, "UEFA Conference League", "Europe", "Club"),
    (4, "Coupe du Monde 2022", "Monde", "Selection"),
    (5, "Euro 2024", "Europe", "Selection"),
    (6, "Copa America 2024", "Amerique", "Selection"),
]

# ---------------------------------------------------------------------------
# 4. PLAYERS
# ---------------------------------------------------------------------------
positions = ["GK", "DF", "MF", "FW"]
nationalities = [
    "France", "Brazil", "Argentina", "Spain", "Germany", "England",
    "Portugal", "Italy", "Netherlands", "Belgium", "Croatia", "Senegal",
    "Morocco", "Nigeria", "Colombia", "Uruguay", "Norway", "Denmark"
]

# Prénoms et noms par nationalité pour rendre réaliste
first_names_pool = {
    "France": ["Kylian", "Antoine", "Olivier", "Aurelien", "Eduardo", "Bradley", "Theo", "Lucas"],
    "Brazil": ["Vinicius", "Rodrygo", "Endrick", "Casemiro", "Marquinhos", "Bruno", "Gabriel", "Raphinha"],
    "Argentina": ["Lionel", "Lautaro", "Julian", "Enzo", "Alexis", "Nicolas", "Rodrigo", "Paulo"],
    "Spain": ["Pedri", "Gavi", "Lamine", "Fermin", "Alvaro", "Dani", "Rodri", "Nico"],
    "Germany": ["Jamal", "Florian", "Kai", "Joshua", "Leroy", "Niclas", "Pascal", "Timo"],
    "England": ["Harry", "Jude", "Phil", "Bukayo", "Cole", "Marcus", "Declan", "James"],
    "Portugal": ["Cristiano", "Bruno", "Bernardo", "Joao", "Diogo", "Rafael", "Vitinha", "Ruben"],
    "Italy": ["Federico", "Nicolo", "Lorenzo", "Matteo", "Sandro", "Gianluca", "Davide", "Mateo"],
    "Netherlands": ["Memphis", "Frenkie", "Cody", "Xavi", "Denzel", "Virgil", "Matthijs", "Quinten"],
    "Belgium": ["Kevin", "Romelu", "Eden", "Youri", "Thibaut", "Jeremy", "Charles", "Leandro"],
    "Croatia": ["Luka", "Mateo", "Andrej", "Marcelo", "Ivan", "Mario", "Joska", "Borna"],
    "Senegal": ["Sadio", "Kalidou", "Edouard", "Idrissa", "Pape", "Boulaye", "Nicolas", "Krepin"],
    "Morocco": ["Achraf", "Hakim", "Sofyan", "Youssef", "Brahim", "Azzedine", "Bilal", "Anass"],
    "Nigeria": ["Victor", "Wilfred", "Samuel", "Ademola", "Calvin", "Alex", "Joe", "Frank"],
    "Colombia": ["Luis", "James", "Juan", "Davinson", "Yerry", "Jhon", "Mateus", "Daniel"],
    "Uruguay": ["Federico", "Darwin", "Ronald", "Giorgian", "Nahitan", "Manuel", "Facundo", "Maxi"],
    "Norway": ["Erling", "Martin", "Alexander", "Antonio", "Sander", "Patrick", "Kristian", "Morten"],
    "Denmark": ["Christian", "Pierre", "Andreas", "Rasmus", "Mikkel", "Joakim", "Joachim", "Jonas"],
}

last_names_pool = {
    "France": ["Mbappe", "Griezmann", "Giroud", "Tchouameni", "Camavinga", "Barcola", "Hernandez", "Digne"],
    "Brazil": ["Junior", "Goes", "Silva", "Henrique", "Martinelli", "Jesus", "Magalhaes", "Dias"],
    "Argentina": ["Messi", "Martinez", "Alvarez", "Fernandez", "Mac Allister", "Tagliafico", "De Paul", "Dybala"],
    "Spain": ["Gonzalez", "Yamal", "Ruiz", "Morata", "Olmo", "Carvajal", "Hernandez", "Williams"],
    "Germany": ["Musiala", "Wirtz", "Havertz", "Kimmich", "Sane", "Fullkrug", "Gross", "Werner"],
    "England": ["Kane", "Bellingham", "Foden", "Saka", "Palmer", "Rashford", "Rice", "Maddison"],
    "Portugal": ["Ronaldo", "Fernandes", "Silva", "Felix", "Jota", "Leao", "Neves", "Dias"],
    "Italy": ["Chiesa", "Barella", "Pellegrini", "Politano", "Tonali", "Scamacca", "Frattesi", "Retegui"],
    "Netherlands": ["Depay", "De Jong", "Gakpo", "Simons", "Dumfries", "Van Dijk", "De Ligt", "Timber"],
    "Belgium": ["De Bruyne", "Lukaku", "Hazard", "Tielemans", "Courtois", "Doku", "De Ketelaere", "Trossard"],
    "Croatia": ["Modric", "Kovacic", "Kramaric", "Brozovic", "Perisic", "Pasalic", "Gvardiol", "Sosa"],
    "Senegal": ["Mane", "Koulibaly", "Mendy", "Gueye", "Sarr", "Dia", "Jackson", "Diatta"],
    "Morocco": ["Hakimi", "Ziyech", "Amrabat", "En-Nesyri", "Diaz", "Ounahi", "El Khannouss", "Zaroury"],
    "Nigeria": ["Osimhen", "Ndidi", "Chukwueze", "Lookman", "Bassey", "Iwobi", "Aribo", "Onyeka"],
    "Colombia": ["Diaz", "Rodriguez", "Cuadrado", "Sanchez", "Mina", "Cordoba", "Uribe", "Munoz"],
    "Uruguay": ["Valverde", "Nunez", "Araujo", "De Arrascaeta", "Nandez", "Ugarte", "Pellistri", "Gomez"],
    "Norway": ["Haaland", "Odegaard", "Sorloth", "Nusa", "Berge", "Berg", "Thorsby", "Thorsvedt"],
    "Denmark": ["Eriksen", "Hojbjerg", "Christensen", "Hojlund", "Damsgaard", "Maehle", "Andersen", "Wind"],
}

# Génération de 80 joueurs (largement > 30 lignes par table)
NUM_PLAYERS = 80
players = []

for player_id in range(1, NUM_PLAYERS + 1):
    nat = random.choice(nationalities)
    first = random.choice(first_names_pool[nat])
    last = random.choice(last_names_pool[nat])
    full_name = f"{first} {last}"
    position = random.choices(positions, weights=[1, 3, 3, 2])[0]
    age = random.randint(18, 36)
    club_id = random.randint(1, len(clubs))

    # La valeur marchande dépend du poste, de l'âge et du club
    base_value = {"GK": 15, "DF": 25, "MF": 35, "FW": 40}[position]
    club_factor = clubs[club_id - 1][4] / 500  # club value influence
    age_factor = 1.2 if 22 <= age <= 28 else (0.7 if age >= 32 else 0.9)
    market_value = round(base_value * club_factor * age_factor * random.uniform(0.4, 2.8), 1)
    market_value = max(0.5, market_value)  # min 0.5M€

    height_cm = random.randint(168, 198) if position != "GK" else random.randint(185, 200)
    contract_end = random.choice([2026, 2026, 2027, 2027, 2028, 2029, 2030])

    players.append((
        player_id, full_name, nat, age, position, height_cm,
        club_id, market_value, contract_end
    ))

# ---------------------------------------------------------------------------
# 5. PERFORMANCES (stats saison 2024-2025)
# ---------------------------------------------------------------------------
performances = []
perf_id = 1
for p in players:
    player_id = p[0]
    position = p[4]
    age = p[3]

    # Stats dépendent de la position
    matches = random.randint(15, 38)
    minutes = matches * random.randint(60, 90)

    if position == "FW":
        goals = random.randint(2, 28)
        assists = random.randint(0, 12)
    elif position == "MF":
        goals = random.randint(0, 12)
        assists = random.randint(1, 14)
    elif position == "DF":
        goals = random.randint(0, 5)
        assists = random.randint(0, 4)
    else:  # GK
        goals = 0
        assists = random.randint(0, 1)

    yellow_cards = random.randint(0, 12)
    red_cards = random.choices([0, 1, 2], weights=[85, 13, 2])[0]
    pass_accuracy = round(random.uniform(72.0, 94.0), 1)

    performances.append((
        perf_id, player_id, "2024-2025", matches, minutes,
        goals, assists, yellow_cards, red_cards, pass_accuracy
    ))
    perf_id += 1

# ---------------------------------------------------------------------------
# 6. PLAYER_COMPETITIONS (table de liaison many-to-many)
# ---------------------------------------------------------------------------
# Chaque joueur participe à 1 à 3 compétitions
player_competitions = []
for p in players:
    player_id = p[0]
    num_comps = random.randint(1, 3)
    comps = random.sample(range(1, len(competitions) + 1), num_comps)
    for comp_id in comps:
        matches_comp = random.randint(2, 12)
        goals_comp = random.randint(0, 6)
        player_competitions.append((player_id, comp_id, matches_comp, goals_comp))

# ---------------------------------------------------------------------------
# ÉCRITURE DES CSV
# ---------------------------------------------------------------------------
def write_csv(filename, header, rows):
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    print(f"   - {filename} : {len(rows)} lignes")


print("Generation du dataset football...")

write_csv("leagues.csv",
          ["league_id", "name", "country", "tier"],
          leagues)

write_csv("clubs.csv",
          ["club_id", "name", "league_id", "city", "club_value_meur"],
          clubs)

write_csv("competitions.csv",
          ["competition_id", "name", "region", "type"],
          competitions)

write_csv("players.csv",
          ["player_id", "full_name", "nationality", "age", "position",
           "height_cm", "club_id", "market_value_meur", "contract_end"],
          players)

write_csv("performances.csv",
          ["perf_id", "player_id", "season", "matches", "minutes",
           "goals", "assists", "yellow_cards", "red_cards", "pass_accuracy"],
          performances)

write_csv("player_competitions.csv",
          ["player_id", "competition_id", "matches_in_comp", "goals_in_comp"],
          player_competitions)

print("\nDataset genere avec succes dans /data")
print(f"   Total : {NUM_PLAYERS} joueurs, {len(clubs)} clubs, {len(leagues)} ligues")
