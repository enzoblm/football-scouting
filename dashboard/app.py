"""
DASHBOARD INTERACTIF — Scouting Football

Lance un dashboard Plotly Dash qui visualise les résultats du pipeline
de scouting. Le dashboard récupère les données depuis la table
'scouting_results' de MySQL.

Lancement :  python dashboard/app.py
Puis ouvrir : http://127.0.0.1:8050

Fonctionnalités requises (cahier des charges) :
    - 3 KPIs    -> Nb joueurs, valeur totale, score moyen
    - 2 graphes -> Scatter perf/prix + bar segments
    - 1 filtre  -> Dropdown sur la ligue + slider sur l'âge
    - 1 callback qui met à jour tout selon les filtres
"""

import os
import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Connexion à MySQL et chargement des données scouting_results
# ---------------------------------------------------------------------------
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = os.getenv("MYSQL_PORT", "3306")
DB_NAME = "football_scouting"

ENGINE = create_engine(
    f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{DB_NAME}"
)

print("Chargement des donnees du dashboard...")
df = pd.read_sql("SELECT * FROM scouting_results", ENGINE)
print(f"   -> {len(df)} joueurs chargés.")

# Listes pour les filtres
LEAGUES = sorted(df["league_name"].unique())
POSITIONS = ["Tous", "GK", "DF", "MF", "FW"]

# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------
COLORS = {
    "background":   "#0f1419",
    "card":         "#1a2332",
    "primary":      "#00d4aa",
    "text":         "#e6e8eb",
    "text_muted":   "#8b95a5",
    "accent":       "#ff6b35",
}

CARD_STYLE = {
    "backgroundColor": COLORS["card"],
    "padding":         "20px",
    "borderRadius":    "12px",
    "boxShadow":       "0 2px 8px rgba(0,0,0,0.3)",
    "textAlign":       "center",
}

# ---------------------------------------------------------------------------
# Application Dash
# ---------------------------------------------------------------------------
app = Dash(__name__)
app.title = "Football Scouting Dashboard"

app.layout = html.Div(
    style={
        "backgroundColor": COLORS["background"],
        "minHeight":       "100vh",
        "fontFamily":      "Helvetica, Arial, sans-serif",
        "color":           COLORS["text"],
        "padding":         "30px",
    },
    children=[
        # ============================== HEADER ==============================
        html.Div([
            html.H1("⚽ Football Scouting Dashboard",
                    style={"margin": "0", "color": COLORS["primary"]}),
            html.P("Détection des pépites et joueurs sous-évalués — saison 2024/2025",
                   style={"color": COLORS["text_muted"], "marginTop": "5px"}),
        ], style={"marginBottom": "30px"}),

        # ============================== FILTRES =============================
        html.Div([
            html.Div([
                html.Label("Championnat", style={"fontWeight": "bold"}),
                dcc.Dropdown(
                    id="league-filter",
                    options=[{"label": "Tous", "value": "ALL"}] +
                            [{"label": l, "value": l} for l in LEAGUES],
                    value="ALL",
                    clearable=False,
                    style={"color": "#000"},
                ),
            ], style={"flex": "1", "marginRight": "20px"}),

            html.Div([
                html.Label("Poste", style={"fontWeight": "bold"}),
                dcc.Dropdown(
                    id="position-filter",
                    options=[{"label": p, "value": p} for p in POSITIONS],
                    value="Tous",
                    clearable=False,
                    style={"color": "#000"},
                ),
            ], style={"flex": "1", "marginRight": "20px"}),

            html.Div([
                html.Label("Âge", style={"fontWeight": "bold"}),
                dcc.RangeSlider(
                    id="age-slider",
                    min=int(df["age"].min()),
                    max=int(df["age"].max()),
                    step=1,
                    value=[int(df["age"].min()), int(df["age"].max())],
                    marks={i: str(i) for i in range(int(df["age"].min()),
                                                    int(df["age"].max()) + 1, 3)},
                ),
            ], style={"flex": "2"}),
        ], style={"display": "flex", "alignItems": "center",
                  "marginBottom": "30px", "gap": "15px"}),

        # ============================== KPIs ================================
        html.Div(id="kpi-container", style={
            "display": "grid",
            "gridTemplateColumns": "repeat(4, 1fr)",
            "gap": "20px",
            "marginBottom": "30px",
        }),

        # ============================== GRAPHIQUES ==========================
        html.Div([
            html.Div([
                dcc.Graph(id="scatter-perf-value"),
            ], style={"backgroundColor": COLORS["card"], "padding": "15px",
                      "borderRadius": "12px", "marginBottom": "20px"}),

            html.Div([
                html.Div([dcc.Graph(id="bar-segments")],
                         style={"flex": "1", "backgroundColor": COLORS["card"],
                                "padding": "15px", "borderRadius": "12px",
                                "marginRight": "10px"}),
                html.Div([dcc.Graph(id="bar-continents")],
                         style={"flex": "1", "backgroundColor": COLORS["card"],
                                "padding": "15px", "borderRadius": "12px",
                                "marginLeft": "10px"}),
            ], style={"display": "flex"}),
        ]),

        # ============================== TABLE TOP PEPITES ===================
        html.Div([
            html.H3("🌟 Top 10 des joueurs à scouter",
                    style={"color": COLORS["primary"]}),
            html.Div(id="top-table"),
        ], style={"backgroundColor": COLORS["card"], "padding": "20px",
                  "borderRadius": "12px", "marginTop": "30px"}),
    ]
)


# ---------------------------------------------------------------------------
# Helper : applique les filtres
# ---------------------------------------------------------------------------
def filter_data(league, position, age_range):
    dff = df.copy()
    if league != "ALL":
        dff = dff[dff["league_name"] == league]
    if position != "Tous":
        dff = dff[dff["position"] == position]
    dff = dff[(dff["age"] >= age_range[0]) & (dff["age"] <= age_range[1])]
    return dff


# ---------------------------------------------------------------------------
# CALLBACK PRINCIPAL : tout est mis à jour selon les filtres
# ---------------------------------------------------------------------------
@app.callback(
    Output("kpi-container",      "children"),
    Output("scatter-perf-value", "figure"),
    Output("bar-segments",       "figure"),
    Output("bar-continents",     "figure"),
    Output("top-table",          "children"),
    Input("league-filter",   "value"),
    Input("position-filter", "value"),
    Input("age-slider",      "value"),
)
def update_dashboard(league, position, age_range):
    dff = filter_data(league, position, age_range)

    # ============================ KPIs ============================
    if len(dff) == 0:
        kpis = [html.Div("Aucun joueur ne correspond aux filtres",
                         style={**CARD_STYLE, "gridColumn": "span 4"})]
    else:
        kpis = [
            html.Div([
                html.Div("👥", style={"fontSize": "28px"}),
                html.H2(f"{len(dff)}", style={"color": COLORS["primary"], "margin": "5px 0"}),
                html.P("Joueurs", style={"color": COLORS["text_muted"]}),
            ], style=CARD_STYLE),

            html.Div([
                html.Div("💰", style={"fontSize": "28px"}),
                html.H2(f"{dff['market_value_meur'].sum():.0f} M€",
                        style={"color": COLORS["primary"], "margin": "5px 0"}),
                html.P("Valeur totale", style={"color": COLORS["text_muted"]}),
            ], style=CARD_STYLE),

            html.Div([
                html.Div("⭐", style={"fontSize": "28px"}),
                html.H2(f"{dff['scouting_score'].mean():.1f}/15",
                        style={"color": COLORS["primary"], "margin": "5px 0"}),
                html.P("Score moyen", style={"color": COLORS["text_muted"]}),
            ], style=CARD_STYLE),

            html.Div([
                html.Div("⚽", style={"fontSize": "28px"}),
                html.H2(f"{int(dff['goals'].sum())}",
                        style={"color": COLORS["primary"], "margin": "5px 0"}),
                html.P("Buts cumulés", style={"color": COLORS["text_muted"]}),
            ], style=CARD_STYLE),
        ]

    # ============================ GRAPHE 1 : SCATTER ============================
    scatter = px.scatter(
        dff, x="market_value_meur", y="goal_contributions",
        color="segment", size="scouting_score",
        hover_name="full_name",
        hover_data=["age", "position", "club_name", "league_name"],
        title="Performance vs Valeur marchande — détection des sous-évalués",
        labels={
            "market_value_meur": "Valeur marchande (M€)",
            "goal_contributions": "Buts + Passes décisives",
        },
        template="plotly_dark",
    )
    scatter.update_layout(
        plot_bgcolor=COLORS["card"], paper_bgcolor=COLORS["card"],
        font_color=COLORS["text"],
    )

    # ============================ GRAPHE 2 : BAR SEGMENTS ============================
    seg_counts = dff["segment"].value_counts().reset_index()
    seg_counts.columns = ["segment", "count"]
    bar_seg = px.bar(
        seg_counts, x="segment", y="count",
        title="Répartition par segment",
        color="segment", template="plotly_dark",
    )
    bar_seg.update_layout(
        plot_bgcolor=COLORS["card"], paper_bgcolor=COLORS["card"],
        font_color=COLORS["text"], showlegend=False,
    )

    # ============================ GRAPHE 3 : BAR CONTINENTS ============================
    cont_avg = dff.groupby("continent")["market_value_meur"].mean().reset_index()
    bar_cont = px.bar(
        cont_avg, x="continent", y="market_value_meur",
        title="Valeur moyenne par continent (M€)",
        color="continent", template="plotly_dark",
    )
    bar_cont.update_layout(
        plot_bgcolor=COLORS["card"], paper_bgcolor=COLORS["card"],
        font_color=COLORS["text"], showlegend=False,
    )

    # ============================ TABLE TOP ============================
    top10 = dff.nlargest(10, "scouting_score")[
        ["full_name", "age", "position", "club_name",
         "market_value_meur", "scouting_score", "segment"]
    ]
    table = html.Table([
        html.Thead(html.Tr([html.Th(c, style={"padding": "8px",
                                              "borderBottom": f"2px solid {COLORS['primary']}",
                                              "textAlign": "left"})
                            for c in top10.columns])),
        html.Tbody([
            html.Tr([
                html.Td(row[c], style={"padding": "8px",
                                       "borderBottom": "1px solid #333"})
                for c in top10.columns
            ])
            for _, row in top10.iterrows()
        ])
    ], style={"width": "100%", "color": COLORS["text"]})

    return kpis, scatter, bar_seg, bar_cont, table


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("\nDashboard lance sur http://127.0.0.1:8050\n")
    app.run(debug=True)
