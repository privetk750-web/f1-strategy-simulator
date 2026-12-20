import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import requests
import plotly.graph_objects as go

st.set_page_config(
    page_title="F1 Strategy Simulator",
    page_icon="🏎️",
    layout="wide",
)

plt.rcParams.update({
    "figure.facecolor": "none",
    "axes.facecolor": "none",
    "axes.edgecolor": "#333842",
    "axes.labelcolor": "#d7dae1",
    "text.color": "#f5f5f5",
    "xtick.color": "#9ca1ad",
    "ytick.color": "#9ca1ad",
    "grid.color": "#2a2e37",
    "legend.facecolor": "#12141a",
    "legend.edgecolor": "#2a2e37",
})

API_BASE = "https://api.jolpi.ca/ergast/f1"

DEFAULT_TRACK = {
    "laps": 50,
    "base": 90.0,
    "deg_mult": 1.0,
    "pit_loss": 21.0,
}

TRACK_OVERRIDES = {
    "albert_park":   {"laps": 58, "base": 80.5, "deg_mult": 1.0, "pit_loss": 20.0},
    "sepang":        {"laps": 56, "base": 94.8, "deg_mult": 1.2, "pit_loss": 21.5},
    "bahrain":       {"laps": 57, "base": 92.0, "deg_mult": 1.4, "pit_loss": 21.0},
    "jeddah":        {"laps": 50, "base": 89.0, "deg_mult": 1.1, "pit_loss": 20.0},
    "shanghai":      {"laps": 56, "base": 94.8, "deg_mult": 1.2, "pit_loss": 21.5},
    "suzuka":        {"laps": 53, "base": 91.0, "deg_mult": 1.2, "pit_loss": 21.0},
    "miami":         {"laps": 57, "base": 90.0, "deg_mult": 1.1, "pit_loss": 20.5},
    "imola":         {"laps": 63, "base": 76.0, "deg_mult": 1.0, "pit_loss": 20.0},
    "monaco":        {"laps": 78, "base": 73.4, "deg_mult": 0.5, "pit_loss": 19.0},
    "catalunya":     {"laps": 66, "base": 78.0, "deg_mult": 1.3, "pit_loss": 20.5},
    "villeneuve":    {"laps": 70, "base": 74.0, "deg_mult": 1.0, "pit_loss": 19.5},
    "red_bull_ring": {"laps": 71, "base": 67.0, "deg_mult": 1.0, "pit_loss": 19.0},
    "silverstone":   {"laps": 52, "base": 88.2, "deg_mult": 1.3, "pit_loss": 20.5},
    "hungaroring":   {"laps": 70, "base": 78.0, "deg_mult": 1.1, "pit_loss": 20.0},
    "spa":           {"laps": 44, "base": 106.0, "deg_mult": 1.2, "pit_loss": 21.5},
    "zandvoort":     {"laps": 72, "base": 72.0, "deg_mult": 1.1, "pit_loss": 20.0},
    "monza":         {"laps": 53, "base": 81.5, "deg_mult": 0.9, "pit_loss": 22.0},
    "baku":          {"laps": 51, "base": 104.0, "deg_mult": 0.9, "pit_loss": 20.0},
    "marina_bay":    {"laps": 62, "base": 95.0, "deg_mult": 0.9, "pit_loss": 21.0},
    "americas":      {"laps": 56, "base": 98.0, "deg_mult": 1.1, "pit_loss": 20.5},
    "rodriguez":     {"laps": 71, "base": 79.0, "deg_mult": 1.0, "pit_loss": 20.0},
    "interlagos":    {"laps": 71, "base": 72.0, "deg_mult": 1.1, "pit_loss": 20.0},
    "vegas":         {"laps": 50, "base": 95.0, "deg_mult": 0.8, "pit_loss": 20.0},
    "lusail":        {"laps": 57, "base": 84.0, "deg_mult": 1.3, "pit_loss": 21.0},
    "yas_marina":    {"laps": 58, "base": 86.0, "deg_mult": 1.0, "pit_loss": 20.5},
    "madring":       {"laps": 57, "base": 92.0, "deg_mult": 1.1, "pit_loss": 21.0},
}

DRIVER_BONUS_OVERRIDES = {
    "max_verstappen": -0.25,
    "leclerc": -0.20,
    "norris": -0.22,
    "piastri": -0.18,
    "hamilton": -0.15,
    "russell": -0.16,
    "antonelli": -0.12,
    "alonso": -0.10,
    "sainz": -0.09,
    "gasly": -0.05,
}

CURRENT_GRID_2026 = {
    "Lando Norris (NOR)": -0.22,
    "Oscar Piastri (PIA)": -0.18,
    "George Russell (RUS)": -0.16,
    "Kimi Antonelli (ANT)": -0.12,
    "Max Verstappen (VER)": -0.25,
    "Isack Hadjar (HAD)": -0.08,
    "Charles Leclerc (LEC)": -0.20,
    "Lewis Hamilton (HAM)": -0.15,
    "Alex Albon (ALB)": -0.07,
    "Carlos Sainz (SAI)": -0.09,
    "Liam Lawson (LAW)": -0.06,
    "Arvid Lindblad (LIN)": -0.04,
    "Fernando Alonso (ALO)": -0.10,
    "Lance Stroll (STR)": -0.03,
    "Esteban Ocon (OCO)": -0.05,
    "Ollie Bearman (BEA)": -0.04,
    "Nico Hulkenberg (HUL)": -0.05,
    "Gabriel Bortoleto (BOR)": -0.04,
    "Valtteri Bottas (BOT)": -0.06,
    "Sergio Perez (PER)": -0.07,
    "Pierre Gasly (GAS)": -0.05,
    "Franco Colapinto (COL)": -0.03,
}

DEFAULT_TEAM_PROFILE = {
    "pit_bias": 0,
    "pit_skill": 1.0,
}

DEFAULT_DRIVER_PROFILE = {
    "tyre_mgmt": 1.0,
}

TEAM_PROFILES = {
    "McLaren":      {"pit_bias": 0,  "pit_skill": 0.97},
    "Mercedes":     {"pit_bias": 1,  "pit_skill": 0.98},
    "Red Bull":     {"pit_bias": -1, "pit_skill": 0.97},
    "Ferrari":      {"pit_bias": -1, "pit_skill": 0.98},
    "Williams":     {"pit_bias": 0,  "pit_skill": 1.01},
    "Racing Bulls": {"pit_bias": -1, "pit_skill": 1.00},
    "Aston Martin": {"pit_bias": 2,  "pit_skill": 1.02},
    "Haas":         {"pit_bias": 1,  "pit_skill": 1.01},
    "Audi":         {"pit_bias": 0,  "pit_skill": 1.00},
    "Cadillac":     {"pit_bias": 2,  "pit_skill": 1.02},
    "Alpine":       {"pit_bias": 0,  "pit_skill": 1.01},
}

DRIVER_TEAM = {
    "Lando Norris (NOR)": "McLaren",
    "Oscar Piastri (PIA)": "McLaren",
    "George Russell (RUS)": "Mercedes",
    "Kimi Antonelli (ANT)": "Mercedes",
    "Max Verstappen (VER)": "Red Bull",
    "Isack Hadjar (HAD)": "Red Bull",
    "Charles Leclerc (LEC)": "Ferrari",
    "Lewis Hamilton (HAM)": "Ferrari",
    "Alex Albon (ALB)": "Williams",
    "Carlos Sainz (SAI)": "Williams",
    "Liam Lawson (LAW)": "Racing Bulls",
    "Arvid Lindblad (LIN)": "Racing Bulls",
    "Fernando Alonso (ALO)": "Aston Martin",
    "Lance Stroll (STR)": "Aston Martin",
    "Esteban Ocon (OCO)": "Haas",
    "Ollie Bearman (BEA)": "Haas",
    "Nico Hulkenberg (HUL)": "Audi",
    "Gabriel Bortoleto (BOR)": "Audi",
    "Valtteri Bottas (BOT)": "Cadillac",
    "Sergio Perez (PER)": "Cadillac",
    "Pierre Gasly (GAS)": "Alpine",
    "Franco Colapinto (COL)": "Alpine",
}

DRIVER_PROFILES = {
    "Max Verstappen (VER)": {"tyre_mgmt": 0.97},
    "Lando Norris (NOR)": {"tyre_mgmt": 0.98},
    "Oscar Piastri (PIA)": {"tyre_mgmt": 0.98},
    "Charles Leclerc (LEC)": {"tyre_mgmt": 0.99},
    "Lewis Hamilton (HAM)": {"tyre_mgmt": 0.97},
    "George Russell (RUS)": {"tyre_mgmt": 0.98},
    "Kimi Antonelli (ANT)": {"tyre_mgmt": 1.00},
    "Fernando Alonso (ALO)": {"tyre_mgmt": 0.96},
    "Carlos Sainz (SAI)": {"tyre_mgmt": 0.97},
    "Alex Albon (ALB)": {"tyre_mgmt": 0.99},
    "Pierre Gasly (GAS)": {"tyre_mgmt": 0.99},
    "Esteban Ocon (OCO)": {"tyre_mgmt": 0.99},
    "Nico Hulkenberg (HUL)": {"tyre_mgmt": 0.98},
    "Valtteri Bottas (BOT)": {"tyre_mgmt": 0.98},
    "Sergio Perez (PER)": {"tyre_mgmt": 0.96},
    "Lance Stroll (STR)": {"tyre_mgmt": 1.00},
    "Ollie Bearman (BEA)": {"tyre_mgmt": 1.00},
    "Gabriel Bortoleto (BOR)": {"tyre_mgmt": 1.01},
    "Liam Lawson (LAW)": {"tyre_mgmt": 1.00},
    "Isack Hadjar (HAD)": {"tyre_mgmt": 1.00},
    "Arvid Lindblad (LIN)": {"tyre_mgmt": 1.01},
    "Franco Colapinto (COL)": {"tyre_mgmt": 1.00},
}

WEATHER = {
    "Сухо": {
        "base_delta": 0.0,
        "deg_mult": 1.0,
        "sc_bonus": 0.0,
    },
    "Лёгкий дождь": {
        "base_delta": 7.0,
        "deg_mult": 0.55,
        "sc_bonus": 0.10,
    },
    "Сильный дождь": {
        "base_delta": 16.0,
        "deg_mult": 0.35,
        "sc_bonus": 0.20,
    },
}

TYRE_BASE = {
    "SOFT":         {"offset": -0.6, "deg": 0.085, "cliff": 20, "cliff_pen": 0.045},
    "MEDIUM":       {"offset":  0.0, "deg": 0.050, "cliff": 30, "cliff_pen": 0.025},
    "HARD":         {"offset":  0.6, "deg": 0.028, "cliff": 45, "cliff_pen": 0.015},
    "INTERMEDIATE": {"offset":  2.0, "deg": 0.060, "cliff": 30, "cliff_pen": 0.020},
    "WET":          {"offset":  3.5, "deg": 0.045, "cliff": 35, "cliff_pen": 0.015},
}

WEATHER_TYRE_PENALTY = {
    "Сухо": {
        "SOFT": 0.0,
        "MEDIUM": 0.0,
        "HARD": 0.0,
        "INTERMEDIATE": 5.0,
        "WET": 9.0,
    },
    "Лёгкий дождь": {
        "SOFT": 9.0,
        "MEDIUM": 7.0,
        "HARD": 6.0,
        "INTERMEDIATE": 0.0,
        "WET": 3.0,
    },
    "Сильный дождь": {
        "SOFT": 20.0,
        "MEDIUM": 18.0,
        "HARD": 16.0,
        "INTERMEDIATE": 6.0,
        "WET": 0.0,
    },
}

STRATEGY_PAIRS = [
    ("SOFT", "MEDIUM"),
    ("SOFT", "HARD"),
    ("MEDIUM", "SOFT"),
    ("MEDIUM", "HARD"),
    ("HARD", "SOFT"),
    ("HARD", "MEDIUM"),
    ("INTERMEDIATE", "WET"),
    ("WET", "INTERMEDIATE"),
]


def inject_css():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .stApp {
            background:
                radial-gradient(circle at 15% 0%, rgba(225, 6, 0, 0.18), transparent 28%),
                radial-gradient(circle at 85% 10%, rgba(0, 120, 255, 0.10), transparent 26%),
                linear-gradient(180deg, #08090d 0%, #0d0f14 45%, #08090d 100%);
            color: #f5f5f5;
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #101218 0%, #0b0c10 100%);
            border-right: 1px solid rgba(255, 255, 255, 0.08);
        }

        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {
            color: #ffffff;
            letter-spacing: 0.02em;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1280px;
        }

        .hero {
            position: relative;
            padding: 2.2rem 2.4rem;
            margin-bottom: 1.6rem;
            border-radius: 24px;
            background:
                linear-gradient(120deg, rgba(225, 6, 0, 0.22), rgba(225, 6, 0, 0.02) 45%),
                rgba(255, 255, 255, 0.035);
            border: 1px solid rgba(255, 255, 255, 0.10);
            box-shadow: 0 24px 70px rgba(0, 0, 0, 0.35);
            overflow: hidden;
        }

        .hero::after {
            content: "";
            position: absolute;
            right: -80px;
            top: -80px;
            width: 280px;
            height: 280px;
            background: radial-gradient(circle, rgba(225, 6, 0, 0.35), transparent 65%);
            filter: blur(10px);
        }

        .hero-kicker {
            display: inline-block;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.18em;
            text-transform: uppercase;
            color: #ff4b45;
            margin-bottom: 0.7rem;
        }

        .hero h1 {
            margin: 0;
            font-size: clamp(2rem, 4vw, 3.2rem);
            font-weight: 800;
            letter-spacing: -0.04em;
            line-height: 1.05;
            color: #ffffff;
        }

        .hero p {
            margin: 0.8rem 0 0 0;
            max-width: 760px;
            color: #b8bcc7;
            font-size: 1rem;
            line-height: 1.6;
        }

        h2, h3 {
            color: #ffffff;
            letter-spacing: -0.02em;
        }

        div[data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.045);
            border: 1px solid rgba(255, 255, 255, 0.09);
            border-radius: 18px;
            padding: 1rem 1.1rem;
            box-shadow: 0 12px 35px rgba(0, 0, 0, 0.22);
            backdrop-filter: blur(8px);
        }

        div[data-testid="stMetricLabel"] {
            color: #aeb3bf;
            font-size: 0.82rem;
            font-weight: 600;
            letter-spacing: 0.02em;
        }

        div[data-testid="stMetricValue"] {
            color: #ffffff;
            font-weight: 800;
            letter-spacing: -0.03em;
        }

        div[data-testid="stMetricDelta"] {
            font-weight: 700;
        }

        div[data-testid="stDataFrame"] {
            border-radius: 18px;
            overflow: hidden;
            border: 1px solid rgba(255, 255, 255, 0.09);
        }

        .stButton > button {
            background: linear-gradient(135deg, #e10600, #b30500);
            color: white;
            border: none;
            border-radius: 12px;
            font-weight: 700;
            padding: 0.65rem 1.2rem;
            box-shadow: 0 10px 25px rgba(225, 6, 0, 0.28);
        }

        .stButton > button:hover {
            background: linear-gradient(135deg, #ff1a12, #c70600);
            border: none;
            transform: translateY(-1px);
        }

        div[data-baseweb="select"] > div,
        div[data-baseweb="input"] > div {
            background: rgba(255, 255, 255, 0.05);
            border-color: rgba(255, 255, 255, 0.12);
            border-radius: 10px;
        }

        div[data-testid="stAlert"] {
            border-radius: 16px;
        }

        hr {
            border-color: rgba(255, 255, 255, 0.08);
        }

        .podium-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 1rem;
            margin: 1.2rem 0 1.6rem 0;
        }

        .podium-card {
            position: relative;
            display: flex;
            flex-direction: column;
            min-height: 210px;
            padding: 1.35rem 1.25rem;
            border-radius: 20px;
            background:
                linear-gradient(180deg, rgba(255, 255, 255, 0.055), rgba(255, 255, 255, 0.025));
            border: 1px solid rgba(255, 255, 255, 0.09);
            box-shadow: 0 18px 45px rgba(0, 0, 0, 0.24);
            overflow: hidden;
            transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
        }

        .podium-card:hover {
            transform: translateY(-3px);
            border-color: rgba(255, 255, 255, 0.18);
            box-shadow: 0 24px 55px rgba(0, 0, 0, 0.32);
        }

        .podium-card::before {
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: linear-gradient(90deg, #ff3b35, #e10600);
            opacity: 0.85;
        }

        .podium-card.winner {
            background:
                linear-gradient(145deg, rgba(225, 6, 0, 0.25), rgba(225, 6, 0, 0.03) 62%),
                rgba(255, 255, 255, 0.045);
            border-color: rgba(225, 6, 0, 0.55);
            box-shadow: 0 22px 60px rgba(225, 6, 0, 0.22);
        }

        .podium-card.winner::after {
            content: "";
            position: absolute;
            right: -55px;
            top: -55px;
            width: 170px;
            height: 170px;
            background: radial-gradient(circle, rgba(225, 6, 0, 0.42), transparent 65%);
            pointer-events: none;
        }

        .podium-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.6rem;
            margin-bottom: 0.8rem;
        }

        .podium-position {
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            padding: 0.3rem 0.6rem;
            border-radius: 999px;
            background: rgba(225, 6, 0, 0.14);
            border: 1px solid rgba(225, 6, 0, 0.28);
            font-size: 0.75rem;
            font-weight: 800;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: #ff8a85;
        }

        .podium-team {
            font-size: 0.73rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            color: #8f95a3;
            text-align: right;
        }

        .podium-name {
            font-size: 1.08rem;
            font-weight: 800;
            line-height: 1.2;
            color: #ffffff;
            margin-bottom: 0.45rem;
        }

        .podium-strategy {
            font-size: 0.82rem;
            line-height: 1.45;
            color: #aeb3bf;
            margin-bottom: 1rem;
        }

        .podium-bottom {
            display: flex;
            align-items: flex-end;
            justify-content: space-between;
            gap: 0.7rem;
            margin-top: auto;
        }

        .podium-time {
            font-size: clamp(1.55rem, 2.4vw, 1.95rem);
            font-weight: 800;
            letter-spacing: -0.04em;
            color: #ffffff;
            line-height: 1;
        }

        .podium-time span {
            font-size: 0.78rem;
            font-weight: 600;
            color: #9ca1ad;
            letter-spacing: 0;
        }

        .podium-gap {
            font-size: 0.8rem;
            font-weight: 800;
            color: #d7dae1;
            text-align: right;
            white-space: nowrap;
        }

        @media (max-width: 1024px) {
            .podium-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }

            .podium-card.winner {
                grid-column: 1 / -1;
            }
        }

        @media (max-width: 640px) {
            .podium-grid {
                grid-template-columns: 1fr;
                gap: 0.85rem;
                margin: 1rem 0 1.3rem 0;
            }

            .podium-card,
            .podium-card.winner {
                grid-column: auto;
                min-height: auto;
                padding: 1.1rem 1rem;
                border-radius: 16px;
            }

            .podium-top {
                margin-bottom: 0.7rem;
            }

            .podium-name {
                font-size: 1rem;
            }

            .podium-strategy {
                font-size: 0.8rem;
                margin-bottom: 0.85rem;
            }

            .podium-bottom {
                align-items: center;
            }

            .podium-time {
                font-size: 1.6rem;
            }

            .podium-gap {
                font-size: 0.78rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero():
    st.markdown(
        """
        <div class="hero">
            <div class="hero-kicker">F1 Strategy Lab</div>
            <h1>Симулятор стратегии Формулы-1</h1>
            <p>
                Сравнивайте тактику двух пилотов, подбирайте шины и пит-стопы,
                меняйте погоду и стройте прогноз победителя для трасс
                сезонов 2000–2026.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(ttl=86400, show_spinner=False)
def load_all_f1_data():
    tracks = {}
    drivers = {}

    try:
        circuits_url = f"{API_BASE}/circuits.json?limit=1000"
        response = requests.get(circuits_url, timeout=20)
        response.raise_for_status()
        payload = response.json()

        for circuit in payload["MRData"]["CircuitTable"]["Circuits"]:
            circuit_id = circuit["circuitId"]
            location = circuit["Location"]

            display_name = (
                f"{circuit['circuitName']} "
                f"({location['locality']}, {location['country']})"
            )
            tracks[circuit_id] = display_name

    except Exception:
        pass

    try:
        drivers_url = f"{API_BASE}/drivers.json?limit=1000"
        response = requests.get(drivers_url, timeout=20)
        response.raise_for_status()
        payload = response.json()

        for driver in payload["MRData"]["DriverTable"]["Drivers"]:
            driver_id = driver["driverId"]
            code = driver.get("code", driver["familyName"][:3].upper())

            display_name = (
                f"{driver['givenName']} {driver['familyName']} ({code})"
            )
            drivers[driver_id] = display_name

    except Exception:
        pass

    return tracks, drivers, {}


@st.cache_data(ttl=86400, show_spinner=False)
def load_season_drivers(year):
    try:
        drivers_url = f"{API_BASE}/{year}/drivers.json?limit=100"
        response = requests.get(drivers_url, timeout=20)
        response.raise_for_status()
        payload = response.json()

        season_drivers = {}

        for driver in payload["MRData"]["DriverTable"]["Drivers"]:
            driver_id = driver["driverId"]
            code = driver.get("code", driver["familyName"][:3].upper())

            display_name = (
                f"{driver['givenName']} {driver['familyName']} ({code})"
            )
            season_drivers[display_name] = DRIVER_BONUS_OVERRIDES.get(
                driver_id,
                0.0,
            )

        return dict(sorted(season_drivers.items()))

    except Exception:
        return {}


def build_track_config(tracks_raw):
    config = {}

    for circuit_id, display_name in tracks_raw.items():
        params = DEFAULT_TRACK.copy()
        params.update(TRACK_OVERRIDES.get(circuit_id, {}))
        config[display_name] = params

    return dict(sorted(config.items()))


def build_driver_config(drivers_raw):
    config = {}

    for driver_id, display_name in drivers_raw.items():
        bonus = DRIVER_BONUS_OVERRIDES.get(driver_id, 0.0)
        config[display_name] = bonus

    return dict(sorted(config.items()))


def get_strategy_profile(driver_name):
    driver_profile = DRIVER_PROFILES.get(
        driver_name,
        DEFAULT_DRIVER_PROFILE,
    )
    team_name = DRIVER_TEAM.get(driver_name)
    team_profile = TEAM_PROFILES.get(
        team_name,
        DEFAULT_TEAM_PROFILE,
    )
    return driver_profile, team_profile, team_name


def get_tyre_specs(track, weather_name):
    weather = WEATHER[weather_name]
    specs = {}

    for compound, values in TYRE_BASE.items():
        specs[compound] = {
            "offset": values["offset"] + WEATHER_TYRE_PENALTY[weather_name][compound],
            "deg": values["deg"] * track["deg_mult"] * weather["deg_mult"],
            "cliff": values["cliff"],
            "cliff_pen": values["cliff_pen"],
        }

    return specs


def simulate_race(
    track,
    driver_bonus,
    tyre_specs,
    tyre_1,
    tyre_2,
    pit_lap,
    weather_name,
    sc_lap=None,
    tyre_mgmt=1.0,
    pit_loss_mod=1.0,
):
    total_laps = track["laps"]
    weather = WEATHER[weather_name]
    stints = [(tyre_1, pit_lap), (tyre_2, total_laps - pit_lap)]
    lap_times = []
    current_lap = 1

    for stint_index, (compound, stint_length) in enumerate(stints):
        spec = tyre_specs[compound]

        for age in range(1, stint_length + 1):
            fuel_effect = -0.035 * current_lap
            wear = spec["deg"] * age * tyre_mgmt

            if age > spec["cliff"]:
                wear += spec["cliff_pen"] * (age - spec["cliff"]) ** 2

            lap_time = (
                track["base"]
                + weather["base_delta"]
                + driver_bonus
                + spec["offset"]
                + fuel_effect
                + wear
            )

            if stint_index > 0 and age == 1:
                is_sc_pit = sc_lap is not None and abs(current_lap - sc_lap) <= 1
                base_pit_loss = track["pit_loss"] * pit_loss_mod
                pit_loss = base_pit_loss * 0.5 if is_sc_pit else base_pit_loss
                lap_time += pit_loss

            lap_times.append(lap_time)
            current_lap += 1

    return lap_times


def run_monte_carlo(
    track,
    driver_bonus,
    tyre_specs,
    tyre_1,
    tyre_2,
    pit_lap,
    weather_name,
    sc_prob,
    runs=300,
    seed=42,
    tyre_mgmt=1.0,
    pit_loss_mod=1.0,
):
    rng = np.random.default_rng(seed)
    total_laps = track["laps"]
    weather = WEATHER[weather_name]
    effective_sc_prob = min(1.0, sc_prob + weather["sc_bonus"])
    times = []

    for _ in range(runs):
        if rng.random() < effective_sc_prob:
            sc_lap = int(rng.integers(10, total_laps - 5))
        else:
            sc_lap = None

        lap_times = simulate_race(
            track=track,
            driver_bonus=driver_bonus,
            tyre_specs=tyre_specs,
            tyre_1=tyre_1,
            tyre_2=tyre_2,
            pit_lap=pit_lap,
            weather_name=weather_name,
            sc_lap=sc_lap,
            tyre_mgmt=tyre_mgmt,
            pit_loss_mod=pit_loss_mod,
        )
        times.append(sum(lap_times))

    return np.array(times)


def evaluate_strategy(
    track,
    driver_bonus,
    tyre_specs,
    tyre_1,
    tyre_2,
    pit_lap,
    weather_name,
    sc_prob,
):
    laps = simulate_race(
        track=track,
        driver_bonus=driver_bonus,
        tyre_specs=tyre_specs,
        tyre_1=tyre_1,
        tyre_2=tyre_2,
        pit_lap=pit_lap,
        weather_name=weather_name,
    )

    total_time = sum(laps)

    mc_times = run_monte_carlo(
        track=track,
        driver_bonus=driver_bonus,
        tyre_specs=tyre_specs,
        tyre_1=tyre_1,
        tyre_2=tyre_2,
        pit_lap=pit_lap,
        weather_name=weather_name,
        sc_prob=sc_prob,
    )

    return {
        "laps": laps,
        "total_time": total_time,
        "mc_mean": float(np.mean(mc_times)),
        "mc_std": float(np.std(mc_times)),
    }


def find_best_strategy(
    track,
    driver_bonus,
    tyre_specs,
    weather_name,
    pit_step=4,
    tyre_mgmt=1.0,
    pit_loss_mod=1.0,
    pit_bias=0,
):
    total_laps = track["laps"]
    best_result = None

    center = total_laps // 2 + pit_bias
    start = max(8, center - 12)
    end = min(total_laps - 7, center + 13)
    pit_laps = range(start, end, pit_step)

    for tyre_1, tyre_2 in STRATEGY_PAIRS:
        for pit_lap in pit_laps:
            laps = simulate_race(
                track=track,
                driver_bonus=driver_bonus,
                tyre_specs=tyre_specs,
                tyre_1=tyre_1,
                tyre_2=tyre_2,
                pit_lap=pit_lap,
                weather_name=weather_name,
                tyre_mgmt=tyre_mgmt,
                pit_loss_mod=pit_loss_mod,
            )
            total_time = sum(laps)

            if best_result is None or total_time < best_result["total_time"]:
                best_result = {
                    "tyre_1": tyre_1,
                    "tyre_2": tyre_2,
                    "pit_lap": pit_lap,
                    "laps": laps,
                    "total_time": total_time,
                }

    return best_result


def predict_winner(
    track,
    drivers,
    tyre_specs,
    weather_name,
    sc_prob,
    mc_top_n=5,
):
    predictions = []

    for driver_name, driver_bonus in drivers.items():
        driver_profile, team_profile, team_name = get_strategy_profile(driver_name)

        best = find_best_strategy(
            track=track,
            driver_bonus=driver_bonus,
            tyre_specs=tyre_specs,
            weather_name=weather_name,
            tyre_mgmt=driver_profile["tyre_mgmt"],
            pit_loss_mod=team_profile["pit_skill"],
            pit_bias=team_profile["pit_bias"],
        )

        predictions.append(
            {
                "driver": driver_name,
                "team": team_name or "—",
                "bonus": driver_bonus,
                "tyre_mgmt": driver_profile["tyre_mgmt"],
                "pit_skill": team_profile["pit_skill"],
                **best,
            }
        )

    predictions.sort(key=lambda item: item["total_time"])

    for item in predictions[:mc_top_n]:
        mc_times = run_monte_carlo(
            track=track,
            driver_bonus=item["bonus"],
            tyre_specs=tyre_specs,
            tyre_1=item["tyre_1"],
            tyre_2=item["tyre_2"],
            pit_lap=item["pit_lap"],
            weather_name=weather_name,
            sc_prob=sc_prob,
            tyre_mgmt=item["tyre_mgmt"],
            pit_loss_mod=item["pit_skill"],
        )
        item["mc_mean"] = float(np.mean(mc_times))
        item["mc_std"] = float(np.std(mc_times))

    for item in predictions[mc_top_n:]:
        item["mc_mean"] = None
        item["mc_std"] = None

    return predictions


def render_comparison(track, drivers, tyre_specs, weather_name, sc_prob, track_name):
    total_laps = track["laps"]
    compounds = list(TYRE_BASE.keys())

    st.sidebar.header("🏎️ Пилот 1")

    driver_1_name = st.sidebar.selectbox(
        "Первый пилот:",
        list(drivers.keys()),
        index=0,
        key="driver_1",
    )
    tyre_1a = st.sidebar.selectbox(
        "Шины на старте (П1):",
        compounds,
        index=compounds.index("MEDIUM"),
        key="tyre_1a",
    )
    tyre_1b = st.sidebar.selectbox(
        "Шины после пит-стопа (П1):",
        compounds,
        index=compounds.index("HARD"),
        key="tyre_1b",
    )
    pit_lap_1 = st.sidebar.slider(
        "Круг пит-стопа (П1):",
        min_value=5,
        max_value=total_laps - 5,
        value=total_laps // 2,
        key="pit_lap_1",
    )

    st.sidebar.header("🏎️ Пилот 2")

    driver_2_name = st.sidebar.selectbox(
        "Второй пилот:",
        list(drivers.keys()),
        index=1 if len(drivers) > 1 else 0,
        key="driver_2",
    )
    tyre_2a = st.sidebar.selectbox(
        "Шины на старте (П2):",
        compounds,
        index=compounds.index("SOFT"),
        key="tyre_2a",
    )
    tyre_2b = st.sidebar.selectbox(
        "Шины после пит-стопа (П2):",
        compounds,
        index=compounds.index("MEDIUM"),
        key="tyre_2b",
    )
    pit_lap_2 = st.sidebar.slider(
        "Круг пит-стопа (П2):",
        min_value=5,
        max_value=total_laps - 5,
        value=max(5, total_laps // 2 + 5),
        key="pit_lap_2",
    )

    result_1 = evaluate_strategy(
        track=track,
        driver_bonus=drivers[driver_1_name],
        tyre_specs=tyre_specs,
        tyre_1=tyre_1a,
        tyre_2=tyre_1b,
        pit_lap=pit_lap_1,
        weather_name=weather_name,
        sc_prob=sc_prob,
    )

    result_2 = evaluate_strategy(
        track=track,
        driver_bonus=drivers[driver_2_name],
        tyre_specs=tyre_specs,
        tyre_1=tyre_2a,
        tyre_2=tyre_2b,
        pit_lap=pit_lap_2,
        weather_name=weather_name,
        sc_prob=sc_prob,
    )

    delta = result_1["total_time"] - result_2["total_time"]

    if delta < 0:
        winner = driver_1_name
        winner_margin = abs(delta)
    else:
        winner = driver_2_name
        winner_margin = abs(delta)

    st.subheader("Результат сравнения")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        driver_1_name,
        f"{result_1['total_time']:.2f} сек",
        f"{delta:+.2f} сек",
        delta_color="inverse",
    )
    col2.metric(
        driver_2_name,
        f"{result_2['total_time']:.2f} сек",
        f"{-delta:+.2f} сек",
        delta_color="inverse",
    )
    col3.metric(
        "Быстрее по симуляции",
        winner.split(" (")[0],
        f"{winner_margin:.2f} сек",
    )

    comparison_df = pd.DataFrame(
        [
            {
                "Пилот": driver_1_name,
                "Шины": f"{tyre_1a} → {tyre_1b}",
                "Пит-стоп": f"круг {pit_lap_1}",
                "Время гонки, сек": round(result_1["total_time"], 2),
                "Монте-Карло, сек": round(result_1["mc_mean"], 2),
                "Разброс MC, сек": round(result_1["mc_std"], 2),
            },
            {
                "Пилот": driver_2_name,
                "Шины": f"{tyre_2a} → {tyre_2b}",
                "Пит-стоп": f"круг {pit_lap_2}",
                "Время гонки, сек": round(result_2["total_time"], 2),
                "Монте-Карло, сек": round(result_2["mc_mean"], 2),
                "Разброс MC, сек": round(result_2["mc_std"], 2),
            },
        ]
    )

    st.dataframe(comparison_df, use_container_width=True, hide_index=True)

    st.subheader("Темп по кругам")

    fig, ax = plt.subplots(figsize=(12, 5))

    ax.plot(
        range(1, total_laps + 1),
        result_1["laps"],
        linewidth=2,
        label=f"{driver_1_name}: {tyre_1a} → {tyre_1b}",
    )
    ax.plot(
        range(1, total_laps + 1),
        result_2["laps"],
        linewidth=2,
        label=f"{driver_2_name}: {tyre_2a} → {tyre_2b}",
    )

    ax.axvline(
        pit_lap_1,
        linestyle="--",
        alpha=0.6,
        label=f"Пит-стоп П1: круг {pit_lap_1}",
    )
    ax.axvline(
        pit_lap_2,
        linestyle=":",
        alpha=0.8,
        label=f"Пит-стоп П2: круг {pit_lap_2}",
    )

    ax.set_title(
        f"Сравнение стратегий: {track_name.split(' (')[0]} — {weather_name}"
    )
    ax.set_xlabel("Номер круга")
    ax.set_ylabel("Время круга, сек")
    ax.legend()
    ax.grid(True, alpha=0.3)

    st.pyplot(fig)

    if delta < 0:
        st.success(
            f"{driver_1_name} быстрее на {abs(delta):.2f} сек "
            f"за счёт выбранной стратегии."
        )
    elif delta > 0:
        st.success(
            f"{driver_2_name} быстрее на {abs(delta):.2f} сек "
            f"за счёт выбранной стратегии."
        )
    else:
        st.info("Обе стратегии дают одинаковое время гонки.")


def render_podium_cards(predictions):
    top = predictions[:3]
    medals = ["🥇", "🥈", "🥉"]
    leader_time = predictions[0]["total_time"]

    cards = []

    for index, item in enumerate(top):
        gap = item["total_time"] - leader_time

        if index == 0:
            gap_text = "Лидер прогноза"
        else:
            gap_text = f"+{gap:.2f} сек"

        card_class = "podium-card winner" if index == 0 else "podium-card"
        team = item.get("team", "—")

        cards.append(
            f"""
            <div class="{card_class}">
                <div class="podium-top">
                    <div class="podium-position">
                        {medals[index]} P{index + 1}
                    </div>
                    <div class="podium-team">{team}</div>
                </div>

                <div class="podium-name">{item['driver']}</div>

                <div class="podium-strategy">
                    {item['tyre_1']} → {item['tyre_2']}
                    · пит на круге {item['pit_lap']}
                </div>

                <div class="podium-bottom">
                    <div class="podium-time">
                        {item['total_time']:.2f}<span> сек</span>
                    </div>
                    <div class="podium-gap">{gap_text}</div>
                </div>
            </div>
            """
        )

    st.markdown(
        f'<div class="podium-grid">{"".join(cards)}</div>',
        unsafe_allow_html=True,
    )


def render_winner_predictor(
    track,
    drivers,
    tyre_specs,
    weather_name,
    sc_prob,
    track_name,
):
    st.subheader("🏆 Прогноз победителя гонки")
    st.write(
        "Для каждого пилота подбирается лучшая двухотрезная стратегия. "
        "Итоговый порядок строится по расчётному времени гонки."
    )

    with st.spinner("Перебираю стратегии и считаю прогноз..."):
        predictions = predict_winner(
            track=track,
            drivers=drivers,
            tyre_specs=tyre_specs,
            weather_name=weather_name,
            sc_prob=sc_prob,
        )

    winner = predictions[0]

    col1, col2, col3 = st.columns(3)
    col1.metric("Прогноз победителя", winner["driver"].split(" (")[0])
    col2.metric(
        "Лучшая стратегия",
        f"{winner['tyre_1']} → {winner['tyre_2']}",
        f"пит на круге {winner['pit_lap']}",
    )
    col3.metric("Время гонки", f"{winner['total_time']:.2f} сек")

    st.success(
        f"По модели {winner['driver']} выигрывает гонку "
        f"на трассе {track_name.split(' (')[0]} при погоде «{weather_name}»."
    )

    render_podium_cards(predictions)

    top_n = min(10, len(predictions))
    leader_time = predictions[0]["total_time"]

    rows = []
    for position, item in enumerate(predictions[:top_n], start=1):
        gap = item["total_time"] - leader_time

        rows.append(
            {
                "Поз.": position,
                "Пилот": item["driver"],
                "Команда": item.get("team", "—"),
                "Шины": f"{item['tyre_1']} → {item['tyre_2']}",
                "Пит-стоп": f"круг {item['pit_lap']}",
                "Время, сек": round(item["total_time"], 2),
                "Отставание, сек": round(gap, 2),
                "Монте-Карло, сек": (
                    round(item["mc_mean"], 2)
                    if item["mc_mean"] is not None
                    else "—"
                ),
            }
        )

    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    fig, ax = plt.subplots(figsize=(11, 5))

    names = [item["driver"].split(" (")[0] for item in predictions[:top_n]]
    times = [item["total_time"] for item in predictions[:top_n]]
    gaps = [time - leader_time for time in times]

    ax.barh(names[::-1], gaps[::-1], color="#e10600", alpha=0.85)
    ax.set_xlabel("Отставание от лидера, сек")
    ax.set_title(f"Прогноз темпа: {track_name.split(' (')[0]} — {weather_name}")
    ax.grid(True, axis="x", alpha=0.3)

    st.pyplot(fig)

    st.caption(
        "Прогноз основан на упрощённой физической модели. "
        "Он не учитывает трафик, квалификацию, штрафы, надёжность "
        "и реальную тактику команд."
    )


def main():
    inject_css()
    render_hero()

    with st.spinner("Загружаю трассы и пилотов..."):
        tracks_raw, drivers_raw, drivers_by_season = load_all_f1_data()

    if not tracks_raw or not drivers_raw:
        st.error(
            "Не удалось загрузить данные. Проверьте интернет-соединение "
            "или доступ к api.jolpi.ca."
        )
        st.stop()

    tracks = build_track_config(tracks_raw)
    drivers = build_driver_config(drivers_raw)
    drivers.update(CURRENT_GRID_2026)

    drivers_by_season[2026] = CURRENT_GRID_2026

    st.sidebar.header("🌍 Общие настройки")

    selected_track_name = st.sidebar.selectbox("Трасса:", list(tracks.keys()))
    weather_name = st.sidebar.selectbox("Погода:", list(WEATHER.keys()))
    sc_prob = st.sidebar.slider(
        "Вероятность Safety Car (%):",
        min_value=0,
        max_value=100,
        value=60,
    ) / 100.0

    mode = st.sidebar.radio(
        "Режим:",
        ["Сравнение двух пилотов", "Предсказать победителя"],
    )

    available_seasons = sorted(drivers_by_season.keys(), reverse=True)

    season = st.sidebar.selectbox(
        "Грид какого года:",
        available_seasons,
        key="selected_season",
    )

    selected_grid = load_season_drivers(season)

    if not selected_grid:
        selected_grid = dict(
            sorted(drivers_by_season.get(season, {}).items())
        )

    if not selected_grid and season == 2026:
        selected_grid = CURRENT_GRID_2026

    if not selected_grid:
        st.info(
            f"Для сезона {season} API не вернул состав. "
            "Показываю всех загруженных пилотов."
        )
        selected_grid = drivers

    track = tracks[selected_track_name]
    tyre_specs = get_tyre_specs(track, weather_name)

    if mode == "Предсказать победителя":
        render_winner_predictor(
            track=track,
            drivers=selected_grid,
            tyre_specs=tyre_specs,
            weather_name=weather_name,
            sc_prob=sc_prob,
            track_name=f"{selected_track_name} • сезон {season}",
        )
    else:
        render_comparison(
            track=track,
            drivers=selected_grid,
            tyre_specs=tyre_specs,
            weather_name=weather_name,
            sc_prob=sc_prob,
            track_name=f"{selected_track_name} • сезон {season}",
        )


if __name__ == "__main__":
    main()
