"""Genere une image PNG du schema de la BDD pour le README."""
from PIL import Image, ImageDraw, ImageFont
import os

WIDTH, HEIGHT = 1400, 900
BG = (250, 250, 252)
BORDER = (60, 70, 90)
HEADER_BG = (40, 60, 110)
TEXT = (30, 30, 40)
WHITE = (255, 255, 255)
FK_COLOR = (180, 80, 80)
PK_COLOR = (60, 130, 90)
LINK_COLOR = (100, 110, 130)

img = Image.new("RGB", (WIDTH, HEIGHT), BG)
draw = ImageDraw.Draw(img)

# Polices (fallback sur la police par défaut si pas dispo)
try:
    f_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
    f_text  = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    f_big   = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
except Exception:
    f_title = ImageFont.load_default()
    f_text  = ImageFont.load_default()
    f_big   = ImageFont.load_default()

# Titre
draw.text((WIDTH // 2 - 220, 20), "Schema de la base 'football_scouting'", fill=TEXT, font=f_big)

# Definition des tables (nom, x, y, largeur, colonnes)
tables = {
    "leagues": {
        "pos": (60, 100),
        "cols": [
            ("league_id", "PK", "int"),
            ("name",      "UK", "varchar"),
            ("country",   "",   "varchar"),
            ("tier",      "",   "int"),
        ],
    },
    "clubs": {
        "pos": (380, 100),
        "cols": [
            ("club_id",         "PK", "int"),
            ("name",            "",   "varchar"),
            ("league_id",       "FK", "int"),
            ("city",            "",   "varchar"),
            ("club_value_meur", "",   "decimal"),
        ],
    },
    "players": {
        "pos": (700, 100),
        "cols": [
            ("player_id",         "PK", "int"),
            ("full_name",         "",   "varchar"),
            ("nationality",       "",   "varchar"),
            ("age",               "",   "int"),
            ("position",          "",   "enum"),
            ("club_id",           "FK", "int"),
            ("market_value_meur", "",   "decimal"),
            ("contract_end",      "",   "int"),
        ],
    },
    "performances": {
        "pos": (1060, 100),
        "cols": [
            ("perf_id",       "PK", "int"),
            ("player_id",     "FK", "int"),
            ("season",        "",   "varchar"),
            ("matches",       "",   "int"),
            ("goals",         "",   "int"),
            ("assists",       "",   "int"),
            ("pass_accuracy", "",   "decimal"),
        ],
    },
    "competitions": {
        "pos": (60, 500),
        "cols": [
            ("competition_id", "PK", "int"),
            ("name",           "UK", "varchar"),
            ("region",         "",   "varchar"),
            ("type",           "",   "enum"),
        ],
    },
    "player_competitions": {
        "pos": (380, 500),
        "cols": [
            ("player_id",       "PK,FK", "int"),
            ("competition_id",  "PK,FK", "int"),
            ("matches_in_comp", "",      "int"),
            ("goals_in_comp",   "",      "int"),
        ],
    },
    "scouting_results": {
        "pos": (760, 500),
        "cols": [
            ("player_id",         "PK,FK", "int"),
            ("continent",         "",      "varchar (API)"),
            ("score_performance", "",      "int"),
            ("score_potential",   "",      "int"),
            ("score_value",       "",      "int"),
            ("scouting_score",    "",      "int"),
            ("segment",           "",      "varchar"),
        ],
    },
}

# Dessine les tables
ROW_H = 24
TABLE_W = 280

def draw_table(name, info):
    x, y = info["pos"]
    n = len(info["cols"]) + 1  # header
    h = n * ROW_H + 8
    # Cadre
    draw.rectangle([x, y, x + TABLE_W, y + h], outline=BORDER, width=2, fill=WHITE)
    # Header
    draw.rectangle([x, y, x + TABLE_W, y + ROW_H + 4], fill=HEADER_BG)
    draw.text((x + 10, y + 4), name, fill=WHITE, font=f_title)
    # Colonnes
    for i, (col, key, typ) in enumerate(info["cols"]):
        row_y = y + ROW_H + 4 + i * ROW_H
        # Ligne separatrice
        if i > 0:
            draw.line([x, row_y, x + TABLE_W, row_y], fill=(220, 220, 230), width=1)
        # Nom de colonne
        if "PK" in key:
            color = PK_COLOR
            prefix = "🔑 "
        elif "FK" in key:
            color = FK_COLOR
            prefix = "🔗 "
        elif "UK" in key:
            color = (160, 100, 30)
            prefix = "  "
        else:
            color = TEXT
            prefix = "  "
        draw.text((x + 8, row_y + 4), f"{prefix}{col}", fill=color, font=f_text)
        # Type a droite
        draw.text((x + 180, row_y + 4), typ, fill=(120, 120, 130), font=f_text)
        # Badge key
        if key:
            draw.text((x + TABLE_W - 38, row_y + 4), f"[{key}]", fill=color, font=f_text)
    # Stocke les info pour les liens
    info["box"] = (x, y, x + TABLE_W, y + h)
    return info["box"]

for name, info in tables.items():
    draw_table(name, info)

# Helper pour relier deux tables
def link(t1, t2, label="", style="solid"):
    b1 = tables[t1]["box"]
    b2 = tables[t2]["box"]
    # Centre des cotes
    if b2[0] > b1[2]:  # t2 a droite de t1
        x1, y1 = b1[2], (b1[1] + b1[3]) // 2
        x2, y2 = b2[0], (b2[1] + b2[3]) // 2
    elif b2[2] < b1[0]:  # t2 a gauche
        x1, y1 = b1[0], (b1[1] + b1[3]) // 2
        x2, y2 = b2[2], (b2[1] + b2[3]) // 2
    elif b2[1] > b1[3]:  # t2 en bas
        x1, y1 = (b1[0] + b1[2]) // 2, b1[3]
        x2, y2 = (b2[0] + b2[2]) // 2, b2[1]
    else:  # t2 en haut
        x1, y1 = (b1[0] + b1[2]) // 2, b1[1]
        x2, y2 = (b2[0] + b2[2]) // 2, b2[3]

    if style == "dashed":
        # Trait pointille
        n = 20
        for i in range(n):
            if i % 2 == 0:
                sx = x1 + (x2 - x1) * i / n
                sy = y1 + (y2 - y1) * i / n
                ex = x1 + (x2 - x1) * (i + 1) / n
                ey = y1 + (y2 - y1) * (i + 1) / n
                draw.line([sx, sy, ex, ey], fill=LINK_COLOR, width=2)
    else:
        draw.line([x1, y1, x2, y2], fill=LINK_COLOR, width=2)

    # Label sur le milieu
    if label:
        mx, my = (x1 + x2) // 2, (y1 + y2) // 2
        draw.rectangle([mx - 30, my - 9, mx + 30, my + 9], fill=BG, outline=LINK_COLOR)
        draw.text((mx - 22, my - 7), label, fill=TEXT, font=f_text)


link("leagues",       "clubs",        "1:N")
link("clubs",         "players",      "1:N")
link("players",       "performances", "1:1")
link("players",       "player_competitions", "1:N")
link("competitions",  "player_competitions", "1:N")
link("players",       "scouting_results",    "1:1", style="dashed")

# Legende
ly = HEIGHT - 80
draw.text((60, ly), "Legende :", fill=TEXT, font=f_title)
draw.text((60, ly + 25), "🔑 [PK] cle primaire   🔗 [FK] cle etrangere   [UK] unique",
          fill=TEXT, font=f_text)
draw.text((60, ly + 45),
          "Trait plein = relation creee par le SQL   |   Trait pointille = table generee par le pipeline Python",
          fill=LINK_COLOR, font=f_text)

# Sauvegarde
out_path = os.path.join(os.path.dirname(__file__), "..", "docs", "schema_capture.png")
img.save(out_path, "PNG")
print(f"Schema sauvegarde dans {out_path}")
