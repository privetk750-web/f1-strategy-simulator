import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import requests

st.set_page_config(
    page_title="F1 Strategy Simulator",
    page_icon="🏎️",
    layout="wide",
)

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

DEFAULT_TEAM_PROFILE = {"pit_bias": 0, "pit_skill": 1.0}
DEFAULT_DRIVER_PROFILE = {"tyre_mgmt": 1.0}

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
    "Сухо": {"base_delta": 0.0, "deg_mult": 1.0, "sc_bonus": 0.0},
    "Лёгкий дождь": {"base_delta": 7.0, "deg_mult": 0.55, "sc_bonus": 0.10},
    "Сильный дождь": {"base_delta": 16.0, "deg_mult": 0.35, "sc_bonus": 0.20},
}

TYRE_BASE = {
    "SOFT":         {"offset": -0.6, "deg": 0.085, "cliff": 20, "cliff_pen": 0.045},
    "MEDIUM":       {"offset":  0.0, "deg": 0.050, "cliff": 30, "cliff_pen": 0.025},
    "HARD":         {"offset":  0.6, "deg": 0.028, "cliff": 45, "cliff_pen": 0.015},
    "INTERMEDIATE": {"offset":  2.0, "deg": 0.060, "cliff": 30, "cliff_pen": 0.020},
    "WET":          {"offset":  3.5, "deg": 0.045, "cliff": 35, "cliff_pen": 0.015},
}

WEATHER_TYRE_PENALTY = {
    "Сухо": {"SOFT": 0.0, "MEDIUM": 0.0, "HARD": 0.0, "INTERMEDIATE": 5.0, "WET": 9.0},
    "Лёгкий дождь": {"SOFT": 9.0, "MEDIUM": 7.0, "HARD": 6.0, "INTERMEDIATE": 0.0, "WET": 3.0},
    "Сильный дождь": {"SOFT": 20.0, "MEDIUM": 18.0, "HARD": 16.0, "INTERMEDIATE": 6.0, "WET": 0.0},
}

STRATEGY_TEMPLATES = [
    ("SOFT", "MEDIUM"),
    ("SOFT", "HARD"),
    ("MEDIUM", "SOFT"),
    ("MEDIUM", "HARD"),
    ("HARD", "SOFT"),
    ("HARD", "MEDIUM"),
    ("SOFT", "MEDIUM", "HARD"),
    ("MEDIUM", "HARD", "SOFT"),
    ("SOFT", "HARD", "MEDIUM"),
    ("MEDIUM", "SOFT", "HARD"),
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

        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1280px;
        }

        .hero {
            padding: 2.2rem 2.4rem;
            margin-bottom: 1.6rem;
            border-radius: 24px;
            background:
                linear-gradient(120deg, rgba(225, 6, 0, 0.22), rgba(225, 6, 0, 0.02) 45%),
                rgba(255, 255, 255, 0.035);
            border: 1px solid rgba(255, 255, 255, 0.10);
            box-shadow: 0 24px 70px rgba(0, 0, 0, 0.35);
        }

        .hero-kicker {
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
            color: #ffffff;
        }

        .hero p {
            margin: 0.8rem 0 0 0;
            max-width: 760px;
            color: #b8bcc7;
            line-height: 1.6;
        }

        div[data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.045);
            border: 1px solid rgba(255, 255, 255, 0.09);
            border-radius: 18px;
            padding: 1rem 1.1rem;
            box-shadow: 0 12px 35px rgba(0, 0, 0, 0.22);
        }

        div[data-testid="stMetricValue"] {
            color: #ffffff;
            font-weight: 800;
        }

        .podium-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 1rem;
            margin: 1.2rem 0 1.6rem 0;
        }

        .podium-card {
            display: flex;
            flex-direction: column;
            min-height: 210px;
            padding: 1.35rem 1.25rem;
            border-radius: 20px;
            background: rgba(255, 255, 255, 0.045);
            border: 1px solid rgba(255, 255, 255, 0.09);
            box-shadow: 0 18px 45px rgba(0, 0, 0, 0.24);
        }

        .podium-card.winner {
            background:
                linear-gradient(145deg, rgba(225, 6, 0, 0.25), rgba(225, 6, 0, 0.03) 62%),
                rgba(255, 255, 255, 0.045);
            border-color: rgba(225, 6, 0, 0.55);
        }

        .podium-top {
            display: flex;
            justify-content: space-between;
            gap: 0.6rem;
            margin-bottom: 0.8rem;
        }

        .podium-position {
            padding: 0.3rem 0.6rem;
            border-radius: 999px;
            background: rgba(225, 6, 0, 0.14);
            border: 1px solid rgba(225, 6, 0, 0.28);
            font-size: 0.75rem;
            font-weight: 800;
            color: #ff8a85;
        }

        .podium-team {
            font-size: 0.73rem;
            font-weight: 700;
            color: #8f95a3;
            text-align: right;
        }

        .podium-name {
            font-size: 1.08rem;
            font-weight: 800;
            color: #ffffff;
            margin-bottom: 0.45rem;
        }

        .podium-strategy {
            font-size: 0.82rem;
            color: #aeb3bf;
            margin-bottom: 1rem;
        }

        .podium-bottom {
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
            gap: 0.7rem;
            margin-top: auto;
        }

        .podium-time {
            font-size: 1.8rem;
            font-weight: 800;
            color: #ffffff;
        }

        .podium-time span {
            font-size: 0.78rem;
            color: #9ca1ad;
        }

        .podium-gap {
            font-size: 0.8rem;
            font-weight: 800;
            color: #d7dae1;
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
            }
            .podium-card,
            .podium-card.winner {
                grid-column: auto;
                min-height: auto;
                padding: 1.1rem 1rem;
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
                Сравнивайте тактику двух пилотов, учитывайте погоду,
                трафик, стартовые позиции и стройте прогноз победителя
                для трасс сезонов 2000–2026.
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
        response = requests.get(f"{API_BASE}/circuits.json?limit=1000", timeout=20)
        response.raise_for_status()
        payload = response.json()

        for circuit in payload["MRData"]["CircuitTable"]["Circuits"]:
            location = circuit["Location"]
            tracks[circuit["circuitId"]] = (
                f"{circuit['circuitName']} "
                f"({location['locality']}, {location['country']})"
            )
    except Exception:
        pass

    try:
        response = requests.get(f"{API_BASE}/drivers.json?limit=1000", timeout=20)
        response.raise_for_status()
        payload = response.json()

        for driver in payload["MRData"]["DriverTable"]["Drivers"]:
            code = driver.get("code", driver["familyName"][:3].upper())
            drivers[driver["driverId"]] = (
                f"{driver['givenName']} {driver['familyName']} ({code})"
            )
    except Exception:
        pass

    return tracks, drivers, {}


@st.cache_data(ttl=86400, show_spinner=False)
def load_season_drivers(year):
    try:
        response = requests.get(
            f"{API_BASE}/{year}/drivers.json?limit=100",
            timeout=20,
        )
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
        config[display_name] = DRIVER_BONUS_OVERRIDES.get(driver_id, 0.0)
    return dict(sorted(config.items()))


def get_strategy_profile(driver_name):
    driver_profile = DRIVER_PROFILES.get(driver_name, DEFAULT_DRIVER_PROFILE)
    team_name = DRIVER_TEAM.get(driver_name)
    team_profile = TEAM_PROFILES.get(team_name, DEFAULT_TEAM_PROFILE)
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


def get_all_tyre_specs(track):
    return {weather: get_tyre_specs(track, weather) for weather in WEATHER}


def predict_qualifying(track, drivers, weather_name):
    weather = WEATHER[weather_name]
    soft = get_tyre_specs(track, weather_name)["SOFT"]

    rows = []

    for driver_name, driver_bonus in drivers.items():
        _, _, team_name = get_strategy_profile(driver_name)

        quali_time = (
            track["base"]
            + weather["base_delta"]
            + driver_bonus
            + soft["offset"]
            - 0.4
        )

        rows.append(
            {
                "Пилот": driver_name,
                "Команда": team_name or "—",
                "Квалификационное время, сек": round(quali_time, 3),
            }
        )

    rows.sort(key=lambda item: item["Квалификационное время, сек"])

    leader_time = rows[0]["Квалификационное время, сек"]

    for position, row in enumerate(rows, start=1):
        row["Поз."] = position
        row["Отставание, сек"] = round(
            row["Квалификационное время, сек"] - leader_time,
            3,
        )

    return rows


def make_stints(compounds, pit_laps, total_laps):
    points = [0] + list(pit_laps) + [total_laps]
    lengths = [
        points[index + 1] - points[index]
        for index in range(len(points) - 1)
    ]
    return list(zip(compounds, lengths))


def simulate_stints(
    track,
    driver_bonus,
    tyre_specs_by_weather,
    stints,
    weather_name,
    weather_change=None,
    sc_lap=None,
    tyre_mgmt=1.0,
    pit_loss_mod=1.0,
    start_position=1,
    traffic_penalty=0.0,
):
    total_laps = track["laps"]
    lap_times = []
    current_lap = 1

    for stint_index, (compound, stint_length) in enumerate(stints):
        for age in range(1, stint_length + 1):
            weather_now = weather_name

            if weather_change and current_lap >= weather_change["lap"]:
                weather_now = weather_change["weather"]

            weather = WEATHER[weather_now]
            spec = tyre_specs_by_weather[weather_now][compound]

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

            if start_position > 10 and current_lap <= 10:
                traffic_factor = (start_position - 10) / 10
                lap_time += traffic_penalty * traffic_factor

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
    tyre_specs_by_weather,
    stints,
    weather_name,
    sc_prob,
    weather_change=None,
    runs=300,
    seed=42,
    tyre_mgmt=1.0,
    pit_loss_mod=1.0,
    start_position=1,
    traffic_penalty=0.0,
):
    rng = np.random.default_rng(seed)
    total_laps = track["laps"]
    weather = WEATHER[weather_name]
    effective_sc_prob = min(1.0, sc_prob + weather["sc_bonus"])
    times = []

    for _ in range(runs):
        sc_lap = (
            int(rng.integers(10, total_laps - 5))
            if rng.random() < effective_sc_prob
            else None
        )

        lap_times = simulate_stints(
            track=track,
            driver_bonus=driver_bonus,
            tyre_specs_by_weather=tyre_specs_by_weather,
            stints=stints,
            weather_name=weather_name,
            weather_change=weather_change,
            sc_lap=sc_lap,
            tyre_mgmt=tyre_mgmt,
            pit_loss_mod=pit_loss_mod,
            start_position=start_position,
            traffic_penalty=traffic_penalty,
        )
        times.append(sum(lap_times))

    return np.array(times)


def evaluate_strategy(
    track,
    driver_bonus,
    tyre_specs_by_weather,
    stints,
    weather_name,
    sc_prob,
    weather_change,
    start_position,
    traffic_penalty,
):
    laps = simulate_stints(
        track=track,
        driver_bonus=driver_bonus,
        tyre_specs_by_weather=tyre_specs_by_weather,
        stints=stints,
        weather_name=weather_name,
        weather_change=weather_change,
        start_position=start_position,
        traffic_penalty=traffic_penalty,
    )

    mc_times = run_monte_carlo(
        track=track,
        driver_bonus=driver_bonus,
        tyre_specs_by_weather=tyre_specs_by_weather,
        stints=stints,
        weather_name=weather_name,
        sc_prob=sc_prob,
        weather_change=weather_change,
        start_position=start_position,
        traffic_penalty=traffic_penalty,
    )

    return {
        "laps": laps,
        "total_time": sum(laps),
        "mc_mean": float(np.mean(mc_times)),
        "mc_std": float(np.std(mc_times)),
    }


def find_best_strategy(
    track,
    driver_bonus,
    tyre_specs_by_weather,
    weather_name,
    weather_change,
    start_position,
    traffic_penalty,
    tyre_mgmt=1.0,
    pit_loss_mod=1.0,
    pit_bias=0,
):
    total_laps = track["laps"]
    best_result = None

    for compounds in STRATEGY_TEMPLATES:
        if len(compounds) == 2:
            center = total_laps // 2 + pit_bias
            pit_options = [
                (pit,)
                for pit in range(
                    max(8, center - 12),
                    min(total_laps - 7, center + 13),
                    4,
                )
            ]
        else:
            center1 = total_laps // 3 + pit_bias
            center2 = 2 * total_laps // 3 + pit_bias
            pit_options = []

            for pit1 in range(
                max(8, center1 - 8),
                min(total_laps - 20, center1 + 9),
                6,
            ):
                for pit2 in range(
                    max(pit1 + 8, center2 - 8),
                    min(total_laps - 7, center2 + 9),
                    6,
                ):
                    pit_options.append((pit1, pit2))

        for pit_laps in pit_options:
            stints = make_stints(compounds, pit_laps, total_laps)

            laps = simulate_stints(
                track=track,
                driver_bonus=driver_bonus,
                tyre_specs_by_weather=tyre_specs_by_weather,
                stints=stints,
                weather_name=weather_name,
                weather_change=weather_change,
                tyre_mgmt=tyre_mgmt,
                pit_loss_mod=pit_loss_mod,
                start_position=start_position,
                traffic_penalty=traffic_penalty,
            )
            total_time = sum(laps)

            if best_result is None or total_time < best_result["total_time"]:
                best_result = {
                    "compounds": compounds,
                    "pit_laps": pit_laps,
                    "stints": stints,
                    "laps": laps,
                    "total_time": total_time,
                }

    return best_result


def predict_winner(
    track,
    drivers,
    tyre_specs_by_weather,
    weather_name,
    weather_change,
    sc_prob,
    traffic_penalty,
    grid_order=None,
    mc_top_n=5,
):
    if grid_order:
        sorted_drivers = [
            (name, drivers[name])
            for name in grid_order
            if name in drivers
        ]
    else:
        sorted_drivers = sorted(drivers.items(), key=lambda item: item[1])

    predictions = []

    for grid_position, (driver_name, driver_bonus) in enumerate(
        sorted_drivers,
        start=1,
    ):
        driver_profile, team_profile, team_name = get_strategy_profile(driver_name)

        best = find_best_strategy(
            track=track,
            driver_bonus=driver_bonus,
            tyre_specs_by_weather=tyre_specs_by_weather,
            weather_name=weather_name,
            weather_change=weather_change,
            start_position=grid_position,
            traffic_penalty=traffic_penalty,
            tyre_mgmt=driver_profile["tyre_mgmt"],
            pit_loss_mod=team_profile["pit_skill"],
            pit_bias=team_profile["pit_bias"],
        )

        predictions.append(
            {
                "driver": driver_name,
                "team": team_name or "—",
                "grid": grid_position,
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
            tyre_specs_by_weather=tyre_specs_by_weather,
            stints=item["stints"],
            weather_name=weather_name,
            sc_prob=sc_prob,
            weather_change=weather_change,
            tyre_mgmt=item["tyre_mgmt"],
            pit_loss_mod=item["pit_skill"],
            start_position=item["grid"],
            traffic_penalty=traffic_penalty,
        )
        item["mc_mean"] = float(np.mean(mc_times))
        item["mc_std"] = float(np.std(mc_times))

    for item in predictions[mc_top_n:]:
        item["mc_mean"] = None
        item["mc_std"] = None

    return predictions


def render_comparison(
    track,
    drivers,
    tyre_specs_by_weather,
    weather_name,
    weather_change,
    sc_prob,
    traffic_penalty,
    track_name,
):
    total_laps = track["laps"]
    compounds = list(TYRE_BASE.keys())

    stop_count = st.sidebar.radio(
        "Количество пит-стопов:",
        [1, 2],
        horizontal=True,
    )

    st.sidebar.header("🏎️ Пилот 1")
    driver_1_name = st.sidebar.selectbox(
        "Первый пилот:",
        list(drivers.keys()),
        index=0,
        key="driver_1",
    )
    start_1 = st.sidebar.slider(
        "Стартовая позиция П1:",
        1,
        20,
        1,
        key="start_1",
    )
    tyre_1a = st.sidebar.selectbox(
        "Шины, отрезок 1 (П1):",
        compounds,
        index=compounds.index("MEDIUM"),
        key="tyre_1a",
    )
    tyre_1b = st.sidebar.selectbox(
        "Шины, отрезок 2 (П1):",
        compounds,
        index=compounds.index("HARD"),
        key="tyre_1b",
    )

    pit_1a = st.sidebar.slider(
        "Пит-стоп 1 (П1):",
        5,
        total_laps - 10,
        total_laps // 2,
        key="pit_1a",
    )

    if stop_count == 2:
        tyre_1c = st.sidebar.selectbox(
            "Шины, отрезок 3 (П1):",
            compounds,
            index=compounds.index("SOFT"),
            key="tyre_1c",
        )
        pit_1b = st.sidebar.slider(
            "Пит-стоп 2 (П1):",
            pit_1a + 5,
            total_laps - 5,
            min(total_laps - 5, pit_1a + 15),
            key="pit_1b",
        )
        stints_1 = make_stints(
            (tyre_1a, tyre_1b, tyre_1c),
            (pit_1a, pit_1b),
            total_laps,
        )
    else:
        stints_1 = make_stints(
            (tyre_1a, tyre_1b),
            (pit_1a,),
            total_laps,
        )

    st.sidebar.header("🏎️ Пилот 2")
    driver_2_name = st.sidebar.selectbox(
        "Второй пилот:",
        list(drivers.keys()),
        index=1 if len(drivers) > 1 else 0,
        key="driver_2",
    )
    start_2 = st.sidebar.slider(
        "Стартовая позиция П2:",
        1,
        20,
        2,
        key="start_2",
    )
    tyre_2a = st.sidebar.selectbox(
        "Шины, отрезок 1 (П2):",
        compounds,
        index=compounds.index("SOFT"),
        key="tyre_2a",
    )
    tyre_2b = st.sidebar.selectbox(
        "Шины, отрезок 2 (П2):",
        compounds,
        index=compounds.index("MEDIUM"),
        key="tyre_2b",
    )

    pit_2a = st.sidebar.slider(
        "Пит-стоп 1 (П2):",
        5,
        total_laps - 10,
        max(5, total_laps // 2 + 5),
        key="pit_2a",
    )

    if stop_count == 2:
        tyre_2c = st.sidebar.selectbox(
            "Шины, отрезок 3 (П2):",
            compounds,
            index=compounds.index("HARD"),
            key="tyre_2c",
        )
        pit_2b = st.sidebar.slider(
            "Пит-стоп 2 (П2):",
            pit_2a + 5,
            total_laps - 5,
            min(total_laps - 5, pit_2a + 15),
            key="pit_2b",
        )
        stints_2 = make_stints(
            (tyre_2a, tyre_2b, tyre_2c),
            (pit_2a, pit_2b),
            total_laps,
        )
    else:
        stints_2 = make_stints(
            (tyre_2a, tyre_2b),
            (pit_2a,),
            total_laps,
        )

    result_1 = evaluate_strategy(
        track=track,
        driver_bonus=drivers[driver_1_name],
        tyre_specs_by_weather=tyre_specs_by_weather,
        stints=stints_1,
        weather_name=weather_name,
        sc_prob=sc_prob,
        weather_change=weather_change,
        start_position=start_1,
        traffic_penalty=traffic_penalty,
    )

    result_2 = evaluate_strategy(
        track=track,
        driver_bonus=drivers[driver_2_name],
        tyre_specs_by_weather=tyre_specs_by_weather,
        stints=stints_2,
        weather_name=weather_name,
        sc_prob=sc_prob,
        weather_change=weather_change,
        start_position=start_2,
        traffic_penalty=traffic_penalty,
    )

    delta = result_1["total_time"] - result_2["total_time"]
    winner = driver_1_name if delta < 0 else driver_2_name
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
                "Старт": start_1,
                "Стратегия": " → ".join(c for c, _ in stints_1),
                "Пит-стопы": (
                    ", ".join(str(p) for p in (pit_1a, pit_1b))
                    if stop_count == 2
                    else str(pit_1a)
                ),
                "Время гонки, сек": round(result_1["total_time"], 2),
                "Монте-Карло, сек": round(result_1["mc_mean"], 2),
            },
            {
                "Пилот": driver_2_name,
                "Старт": start_2,
                "Стратегия": " → ".join(c for c, _ in stints_2),
                "Пит-стопы": (
                    ", ".join(str(p) for p in (pit_2a, pit_2b))
                    if stop_count == 2
                    else str(pit_2a)
                ),
                "Время гонки, сек": round(result_2["total_time"], 2),
                "Монте-Карло, сек": round(result_2["mc_mean"], 2),
            },
        ]
    )

    st.dataframe(comparison_df, use_container_width=True, hide_index=True)

    st.download_button(
        "📥 Скачать сравнение CSV",
        comparison_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="f1_comparison.csv",
        mime="text/csv",
    )

    st.subheader("Темп по кругам")

    lap_numbers = list(range(1, total_laps + 1))
    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=lap_numbers,
            y=result_1["laps"],
            mode="lines",
            name=driver_1_name,
            line=dict(width=3),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=lap_numbers,
            y=result_2["laps"],
            mode="lines",
            name=driver_2_name,
            line=dict(width=3),
        )
    )

    for pit in [p for p in (pit_1a, pit_1b if stop_count == 2 else None) if p]:
        fig.add_vline(x=pit, line_dash="dash", line_color="#ff4b45")

    for pit in [p for p in (pit_2a, pit_2b if stop_count == 2 else None) if p]:
        fig.add_vline(x=pit, line_dash="dot", line_color="#4da3ff")

    fig.update_layout(
        template="plotly_dark",
        title=f"Сравнение стратегий: {track_name.split(' (')[0]} — {weather_name}",
        xaxis_title="Номер круга",
        yaxis_title="Время круга, сек",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        height=520,
    )

    st.plotly_chart(fig, use_container_width=True)


def render_podium_cards(predictions):
    top = predictions[:3]
    medals = ["🥇", "🥈", "🥉"]
    leader_time = predictions[0]["total_time"]
    cards = []

    for index, item in enumerate(top):
        gap = item["total_time"] - leader_time
        gap_text = "Лидер прогноза" if index == 0 else f"+{gap:.2f} сек"
        card_class = "podium-card winner" if index == 0 else "podium-card"

        cards.append(
            f"""
            <div class="{card_class}">
                <div class="podium-top">
                    <div class="podium-position">{medals[index]} P{index + 1}</div>
                    <div class="podium-team">{item.get('team', '—')}</div>
                </div>
                <div class="podium-name">{item['driver']}</div>
                <div class="podium-strategy">
                    {' → '.join(item['compounds'])} · пит на кругах {', '.join(map(str, item['pit_laps']))}
                </div>
                <div class="podium-bottom">
                    <div class="podium-time">{item['total_time']:.2f}<span> сек</span></div>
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
    tyre_specs_by_weather,
    weather_name,
    weather_change,
    sc_prob,
    traffic_penalty,
    track_name,
):
    st.subheader("🏆 Прогноз победителя гонки")
    st.write(
        "Сначала строится прогноз квалификации, затем для каждого пилота "
        "подбирается лучшая стратегия с одним или двумя пит-стопами. "
        "Учитываются стартовая позиция, трафик и профиль команды."
    )

    qualifying = predict_qualifying(
        track=track,
        drivers=drivers,
        weather_name=weather_name,
    )

    st.subheader("⏱️ Прогноз квалификации")

    quali_df = pd.DataFrame(qualifying)
    quali_df = quali_df[
        [
            "Поз.",
            "Пилот",
            "Команда",
            "Квалификационное время, сек",
            "Отставание, сек",
        ]
    ]

    st.dataframe(quali_df, use_container_width=True, hide_index=True)

    st.download_button(
        "📥 Скачать квалификацию CSV",
        quali_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="f1_qualifying.csv",
        mime="text/csv",
    )

    grid_order = quali_df["Пилот"].tolist()

    with st.spinner("Перебираю стратегии и считаю прогноз..."):
        predictions = predict_winner(
            track=track,
            drivers=drivers,
            tyre_specs_by_weather=tyre_specs_by_weather,
            weather_name=weather_name,
            weather_change=weather_change,
            sc_prob=sc_prob,
            traffic_penalty=traffic_penalty,
            grid_order=grid_order,
        )

    winner = predictions[0]

    col1, col2, col3 = st.columns(3)
    col1.metric(
        "Прогноз победителя",
        winner["driver"].split(" (")[0],
        f"старт P{winner['grid']}",
    )
    col2.metric(
        "Лучшая стратегия",
        " → ".join(winner["compounds"]),
        f"пит: {', '.join(map(str, winner['pit_laps']))}",
    )
    col3.metric(
        "Время гонки",
        f"{winner['total_time']:.2f} сек",
    )

    st.success(
        f"По модели {winner['driver']} выигрывает гонку "
        f"на трассе {track_name.split(' (')[0]} при погоде «{weather_name}»."
    )

    render_podium_cards(predictions)

    top_n = min(10, len(predictions))
    leader_time = predictions[0]["total_time"]
    rows = []

    for position, item in enumerate(predictions[:top_n], start=1):
        rows.append(
            {
                "Поз.": position,
                "Пилот": item["driver"],
                "Команда": item.get("team", "—"),
                "Старт": item["grid"],
                "Стратегия": " → ".join(item["compounds"]),
                "Пит-стопы": ", ".join(map(str, item["pit_laps"])),
                "Время, сек": round(item["total_time"], 2),
                "Отставание, сек": round(item["total_time"] - leader_time, 2),
                "Монте-Карло, сек": (
                    round(item["mc_mean"], 2)
                    if item["mc_mean"] is not None
                    else "—"
                ),
            }
        )

    pred_df = pd.DataFrame(rows)
    st.dataframe(pred_df, use_container_width=True, hide_index=True)

    st.download_button(
        "📥 Скачать прогноз CSV",
        pred_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="f1_prediction.csv",
        mime="text/csv",
    )

    names = [item["driver"].split(" (")[0] for item in predictions[:top_n]]
    gaps = [item["total_time"] - leader_time for item in predictions[:top_n]]

    fig = go.Figure(
        go.Bar(
            x=gaps[::-1],
            y=names[::-1],
            orientation="h",
            marker=dict(
                color=gaps[::-1],
                colorscale=[[0.0, "#ff4b45"], [1.0, "#5a0a08"]],
            ),
            text=[f"+{gap:.2f} сек" for gap in gaps[::-1]],
            textposition="outside",
        )
    )

    fig.update_layout(
        template="plotly_dark",
        title=f"Прогноз темпа: {track_name.split(' (')[0]} — {weather_name}",
        xaxis_title="Отставание от лидера, сек",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=520,
        showlegend=False,
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Прогноз основан на упрощённой модели. Он не учитывает надёжность, "
        "штрафы и реальную тактику команд."
    )


def main():
    inject_css()
    render_hero()

    with st.spinner("Загружаю трассы и пилотов..."):
        tracks_raw, drivers_raw, drivers_by_season = load_all_f1_data()

    if not tracks_raw or not drivers_raw:
        st.error("Не удалось загрузить данные. Проверьте доступ к api.jolpi.ca.")
        st.stop()

    tracks = build_track_config(tracks_raw)
    drivers = build_driver_config(drivers_raw)
    drivers.update(CURRENT_GRID_2026)
    drivers_by_season[2026] = CURRENT_GRID_2026

    st.sidebar.header("🌍 Общие настройки")

    selected_track_name = st.sidebar.selectbox(
        "Трасса:",
        list(tracks.keys()),
    )
    weather_name = st.sidebar.selectbox(
        "Погода:",
        list(WEATHER.keys()),
    )
    track = tracks[selected_track_name]
    total_laps = track["laps"]

    sc_prob = st.sidebar.slider(
        "Вероятность Safety Car (%):",
        0,
        100,
        60,
    ) / 100.0

    traffic_penalty = st.sidebar.slider(
        "Штраф за трафик, сек/круг:",
        0.0,
        0.5,
        0.10,
        0.01,
    )

    weather_change = None
    change_weather = st.sidebar.checkbox("Смена погоды по ходу гонки")

    if change_weather:
        change_lap = st.sidebar.slider(
            "Круг смены погоды:",
            5,
            total_laps - 5,
            total_laps // 2,
        )
        weather_after = st.sidebar.selectbox(
            "Погода после смены:",
            [w for w in WEATHER if w != weather_name],
        )
        weather_change = {"lap": change_lap, "weather": weather_after}

    mode = st.sidebar.radio(
        "Режим:",
        ["Сравнение двух пилотов", "Предсказать победителя"],
    )

    available_seasons = list(range(2026, 1999, -1))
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

    tyre_specs_by_weather = get_all_tyre_specs(track)

    if mode == "Предсказать победителя":
        render_winner_predictor(
            track=track,
            drivers=selected_grid,
            tyre_specs_by_weather=tyre_specs_by_weather,
            weather_name=weather_name,
            weather_change=weather_change,
            sc_prob=sc_prob,
            traffic_penalty=traffic_penalty,
            track_name=f"{selected_track_name} • сезон {season}",
        )
    else:
        render_comparison(
            track=track,
            drivers=selected_grid,
            tyre_specs_by_weather=tyre_specs_by_weather,
            weather_name=weather_name,
            weather_change=weather_change,
            sc_prob=sc_prob,
            traffic_penalty=traffic_penalty,
            track_name=f"{selected_track_name} • сезон {season}",
        )


if __name__ == "__main__":
    main()
