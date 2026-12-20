import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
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


@st.cache_data(ttl=86400, show_spinner=False)
def load_all_f1_data():
    tracks = {}
    drivers = {}
    drivers_by_season = {}

    for year in range(2000, 2027):
        try:
            circuits_url = f"{API_BASE}/{year}/circuits.json?limit=100"
            response = requests.get(circuits_url, timeout=15)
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

        season_drivers = {}

        try:
            drivers_url = f"{API_BASE}/{year}/drivers.json?limit=100"
            response = requests.get(drivers_url, timeout=15)
            response.raise_for_status()
            payload = response.json()

            for driver in payload["MRData"]["DriverTable"]["Drivers"]:
                driver_id = driver["driverId"]
                code = driver.get("code", driver["familyName"][:3].upper())

                display_name = (
                    f"{driver['givenName']} {driver['familyName']} ({code})"
                )
                drivers[driver_id] = display_name
                season_drivers[display_name] = DRIVER_BONUS_OVERRIDES.get(
                    driver_id,
                    0.0,
                )

        except Exception:
            pass

        drivers_by_season[year] = season_drivers

    return tracks, drivers, drivers_by_season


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
            wear = spec["deg"] * age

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
                pit_loss = track["pit_loss"] * 0.5 if is_sc_pit else track["pit_loss"]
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


def find_best_strategy(track, driver_bonus, tyre_specs, weather_name, pit_step=4):
    total_laps = track["laps"]
    best_result = None
    pit_laps = range(8, total_laps - 7, pit_step)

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


def predict_winner(track, drivers, tyre_specs, weather_name, sc_prob, mc_top_n=5):
    predictions = []

    for driver_name, driver_bonus in drivers.items():
        best = find_best_strategy(
            track=track,
            driver_bonus=driver_bonus,
            tyre_specs=tyre_specs,
            weather_name=weather_name,
        )

        predictions.append(
            {
                "driver": driver_name,
                "bonus": driver_bonus,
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

    top_n = min(10, len(predictions))
    leader_time = predictions[0]["total_time"]

    rows = []
    for position, item in enumerate(predictions[:top_n], start=1):
        gap = item["total_time"] - leader_time

        rows.append(
            {
                "Поз.": position,
                "Пилот": item["driver"],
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
    st.title("🏎️ Formula 1 Race Strategy & Tyre Simulator")
    st.write(
        "Сравните стратегии двух пилотов или постройте прогноз победителя "
        "для любой трассы сезонов 2000–2026."
    )

    with st.spinner("Загружаю трассы и пилотов 2000–2026..."):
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

    track = tracks[selected_track_name]
    tyre_specs = get_tyre_specs(track, weather_name)

    if mode == "Предсказать победителя":
        season = st.sidebar.selectbox(
            "Грид какого года:",
            sorted(drivers_by_season.keys(), reverse=True),
        )

        selected_grid = drivers_by_season.get(season, {})

        if not selected_grid:
            st.warning(
                f"Для сезона {season} нет списка пилотов. "
                "Выберите другой год."
            )
            st.stop()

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
            drivers=drivers,
            tyre_specs=tyre_specs,
            weather_name=weather_name,
            sc_prob=sc_prob,
            track_name=selected_track_name,
        )


if __name__ == "__main__":
    main()
