import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import requests
import textwrap
import json

st.set_page_config(
    page_title="F1 Strategy Simulator",
    page_icon="🏎️",
    layout="wide",
)

API_BASE = "https://api.jolpi.ca/ergast/f1"

LANG_OPTIONS = {
    "Русский": "ru",
    "English": "en",
    "中文": "zh",
}

TRANSLATIONS = {
    "ru": {
        "hero_kicker": "F1 Strategy Lab",
        "hero_title": "Симулятор стратегии Формулы-1",
        "hero_desc": "Сравнивайте тактику двух пилотов, учитывайте погоду, трафик, стартовые позиции и стройте прогноз победителя для трасс сезонов 2000–2026.",
        "language": "Язык / Language / 语言",
        "general_settings": "🌍 Общие настройки",
        "season": "Сезон:",
        "track_of_season": "Трасса сезона:",
        "weather": "Погода:",
        "sc_prob": "Вероятность Safety Car (%):",
        "traffic_penalty": "Штраф за трафик, сек/круг:",
        "dnf_prob": "Вероятность схода (%):",
        "weather_change": "Смена погоды по ходу гонки",
        "change_lap": "Круг смены погоды:",
        "weather_after": "Погода после смены:",
        "mode": "Режим:",
        "save_scenario": "🔗 Сохранить сценарий",
        "scenario_saved": "Ссылка со сценарием обновлена.",
        "compare": "Сравнение двух пилотов",
        "predict": "Предсказать победителя",
        "auto": "Автоподбор стратегии",
        "whatif": "Что если",
        "pit_stops_count": "Количество пит-стопов:",
        "driver1": "🏎️ Пилот 1",
        "first_driver": "Первый пилот:",
        "start_pos_1": "Стартовая позиция П1:",
        "tyre_seg1_p1": "Шины, отрезок 1 (П1):",
        "tyre_seg2_p1": "Шины, отрезок 2 (П1):",
        "pit1_p1": "Пит-стоп 1 (П1):",
        "tyre_seg3_p1": "Шины, отрезок 3 (П1):",
        "pit2_p1": "Пит-стоп 2 (П1):",
        "driver2": "🏎️ Пилот 2",
        "second_driver": "Второй пилот:",
        "start_pos_2": "Стартовая позиция П2:",
        "tyre_seg1_p2": "Шины, отрезок 1 (П2):",
        "tyre_seg2_p2": "Шины, отрезок 2 (П2):",
        "pit1_p2": "Пит-стоп 1 (П2):",
        "tyre_seg3_p2": "Шины, отрезок 3 (П2):",
        "pit2_p2": "Пит-стоп 2 (П2):",
        "comparison_result": "Результат сравнения",
        "faster_sim": "Быстрее по симуляции",
        "strategy": "Стратегия",
        "pit_stops": "Пит-стопы",
        "race_time_sec": "Время гонки, сек",
        "monte_carlo_sec": "Монте-Карло, сек",
        "download_comparison": "📥 Скачать сравнение CSV",
        "lap_pace": "Темп по кругам",
        "strategy_timeline": "Стратегия по отрезкам",
        "tyres_and_stops": "Шины и пит-стопы по ходу гонки",
        "gap_evolution": "Эволюция отрыва",
        "cumulative_gap_title": "Разница накопленного времени: П1 минус П2",
        "gap_sec": "Отрыв, сек",
        "gap_caption": "Положительное значение означает, что первый пилот проигрывает. Отрицательное — что он впереди.",
        "race_time_spread": "Разброс времени гонки",
        "distribution_title": "Распределение времени гонки по 300 прогонам",
        "race_time_sec_x": "Итоговое время, сек",
        "runs_count": "Количество прогонов",
        "winner_forecast": "🏆 Прогноз победителя гонки",
        "qualifying_forecast": "⏱️ Прогноз квалификации",
        "pos": "Поз.",
        "driver": "Пилот",
        "team": "Команда",
        "quali_time_sec": "Квалификационное время, сек",
        "gap_sec": "Отставание, сек",
        "download_quali": "📥 Скачать квалификацию CSV",
        "quali_gap_title": "Отставание от поула в квалификации",
        "pole": "Поул",
        "best_strategy": "Лучшая стратегия",
        "pit": "пит",
        "race_time": "Время гонки",
        "points": "Очки",
        "expected_points": "Ожидаемые очки",
        "download_prediction": "📥 Скачать прогноз CSV",
        "championship": "🏁 Личный зачёт чемпионата",
        "add_result": "➕ Добавить результат гонки в чемпионат",
        "reset_champ": "🗑️ Сбросить чемпионат",
        "result_added": "Результат гонки добавлен в личный зачёт.",
        "champ_reset": "Личный зачёт сброшен.",
        "champ_empty": "Пока нет сохранённых гонок. Нажми «Добавить результат гонки в чемпионат».",
        "champ_title": "Личный зачёт — сезон",
        "points_x": "Очки",
        "auto_strategy": "🤖 Автоподбор стратегии",
        "start_position": "Стартовая позиция:",
        "max_stops": "Максимум пит-стопов:",
        "pace_best_strategy": "Темп лучшей стратегии",
        "lap": "Круг",
        "lap_time_sec": "Время круга, сек",
        "strategy_segments": "Лучшая стратегия по отрезкам",
        "mc_mean": "Среднее время, Монте-Карло",
        "spread": "Разброс",
        "whatif_mode": "🔀 Режим «Что если»",
        "tyre_seg1": "Шины, отрезок 1:",
        "tyre_seg2": "Шины, отрезок 2:",
        "baseline_pit": "Базовый круг пит-стопа:",
        "alt_pit": "Альтернативный круг пит-стопа:",
        "baseline": "Базовый вариант",
        "alternative": "Альтернатива",
        "difference": "Разница",
        "data_load_error": "Не удалось загрузить данные. Проверьте доступ к api.jolpi.ca.",
        "no_season_drivers": "Для сезона {season} API не вернул состав. Показываю всех загруженных пилотов.",
        "caption_model": "Прогноз основан на упрощённой модели. Он не учитывает надёжность, штрафы и реальную тактику команд.",
    },
    "en": {
        "hero_kicker": "F1 Strategy Lab",
        "hero_title": "Formula 1 Strategy Simulator",
        "hero_desc": "Compare two drivers, account for weather, traffic, grid positions and predict the winner for circuits from 2000 to 2026.",
        "language": "Language / Язык / 语言",
        "general_settings": "🌍 General settings",
        "season": "Season:",
        "track_of_season": "Season circuit:",
        "weather": "Weather:",
        "sc_prob": "Safety Car probability (%):",
        "traffic_penalty": "Traffic penalty, sec/lap:",
        "dnf_prob": "DNF probability (%):",
        "weather_change": "Weather change during the race",
        "change_lap": "Weather change lap:",
        "weather_after": "Weather after change:",
        "mode": "Mode:",
        "save_scenario": "🔗 Save scenario",
        "scenario_saved": "Scenario link updated.",
        "compare": "Compare two drivers",
        "predict": "Predict the winner",
        "auto": "Auto strategy finder",
        "whatif": "What if",
        "pit_stops_count": "Number of pit stops:",
        "driver1": "🏎️ Driver 1",
        "first_driver": "First driver:",
        "start_pos_1": "Driver 1 grid position:",
        "tyre_seg1_p1": "Tyres, stint 1 (D1):",
        "tyre_seg2_p1": "Tyres, stint 2 (D1):",
        "pit1_p1": "Pit stop 1 (D1):",
        "tyre_seg3_p1": "Tyres, stint 3 (D1):",
        "pit2_p1": "Pit stop 2 (D1):",
        "driver2": "🏎️ Driver 2",
        "second_driver": "Second driver:",
        "start_pos_2": "Driver 2 grid position:",
        "tyre_seg1_p2": "Tyres, stint 1 (D2):",
        "tyre_seg2_p2": "Tyres, stint 2 (D2):",
        "pit1_p2": "Pit stop 1 (D2):",
        "tyre_seg3_p2": "Tyres, stint 3 (D2):",
        "pit2_p2": "Pit stop 2 (D2):",
        "comparison_result": "Comparison result",
        "faster_sim": "Faster in simulation",
        "strategy": "Strategy",
        "pit_stops": "Pit stops",
        "race_time_sec": "Race time, sec",
        "monte_carlo_sec": "Monte Carlo, sec",
        "download_comparison": "📥 Download comparison CSV",
        "lap_pace": "Lap pace",
        "strategy_timeline": "Strategy timeline",
        "tyres_and_stops": "Tyres and pit stops during the race",
        "gap_evolution": "Gap evolution",
        "cumulative_gap_title": "Cumulative time difference: D1 minus D2",
        "gap_sec": "Gap, sec",
        "gap_caption": "A positive value means the first driver is losing time. A negative value means he is ahead.",
        "race_time_spread": "Race time spread",
        "distribution_title": "Race time distribution over 300 runs",
        "race_time_sec_x": "Final time, sec",
        "runs_count": "Number of runs",
        "winner_forecast": "🏆 Race winner prediction",
        "qualifying_forecast": "⏱️ Qualifying prediction",
        "pos": "Pos.",
        "driver": "Driver",
        "team": "Team",
        "quali_time_sec": "Qualifying time, sec",
        "gap_sec": "Gap, sec",
        "download_quali": "📥 Download qualifying CSV",
        "quali_gap_title": "Gap to pole in qualifying",
        "pole": "Pole",
        "best_strategy": "Best strategy",
        "pit": "pit",
        "race_time": "Race time",
        "points": "Points",
        "expected_points": "Expected points",
        "download_prediction": "📥 Download prediction CSV",
        "championship": "🏁 Drivers' championship",
        "add_result": "➕ Add race result to championship",
        "reset_champ": "🗑️ Reset championship",
        "result_added": "Race result added to the championship.",
        "champ_reset": "Championship reset.",
        "champ_empty": "No saved races yet. Click 'Add race result to championship'.",
        "champ_title": "Drivers' championship — season",
        "points_x": "Points",
        "auto_strategy": "🤖 Auto strategy finder",
        "start_position": "Grid position:",
        "max_stops": "Maximum pit stops:",
        "pace_best_strategy": "Best strategy pace",
        "lap": "Lap",
        "lap_time_sec": "Lap time, sec",
        "strategy_segments": "Best strategy by stints",
        "mc_mean": "Monte Carlo average",
        "spread": "Spread",
        "whatif_mode": "🔀 What-if mode",
        "tyre_seg1": "Tyres, stint 1:",
        "tyre_seg2": "Tyres, stint 2:",
        "baseline_pit": "Baseline pit lap:",
        "alt_pit": "Alternative pit lap:",
        "baseline": "Baseline",
        "alternative": "Alternative",
        "difference": "Difference",
        "data_load_error": "Failed to load data. Check access to api.jolpi.ca.",
        "no_season_drivers": "The API returned no drivers for {season}. Showing all loaded drivers.",
        "caption_model": "The prediction is based on a simplified model. It does not include reliability, penalties or real team tactics.",
    },
    "zh": {
        "hero_kicker": "F1 策略实验室",
        "hero_title": "一级方程式策略模拟器",
        "hero_desc": "比较两位车手的策略，考虑天气、交通、发车位置，并预测 2000 至 2026 年各赛道的冠军。",
        "language": "语言 / Language / Язык",
        "general_settings": "🌍 通用设置",
        "season": "赛季：",
        "track_of_season": "赛季赛道：",
        "weather": "天气：",
        "sc_prob": "安全车概率（%）：",
        "traffic_penalty": "交通罚时，秒/圈：",
        "dnf_prob": "退赛概率（%）：",
        "weather_change": "比赛中天气变化",
        "change_lap": "天气变化圈数：",
        "weather_after": "变化后的天气：",
        "mode": "模式：",
        "save_scenario": "🔗 保存场景",
        "scenario_saved": "场景链接已更新。",
        "compare": "比较两位车手",
        "predict": "预测冠军",
        "auto": "自动寻找策略",
        "whatif": "如果这样",
        "pit_stops_count": "进站次数：",
        "driver1": "🏎️ 车手 1",
        "first_driver": "第一位车手：",
        "start_pos_1": "车手 1 发车位置：",
        "tyre_seg1_p1": "轮胎，第 1 段（车手 1）：",
        "tyre_seg2_p1": "轮胎，第 2 段（车手 1）：",
        "pit1_p1": "第 1 次进站（车手 1）：",
        "tyre_seg3_p1": "轮胎，第 3 段（车手 1）：",
        "pit2_p1": "第 2 次进站（车手 1）：",
        "driver2": "🏎️ 车手 2",
        "second_driver": "第二位车手：",
        "start_pos_2": "车手 2 发车位置：",
        "tyre_seg1_p2": "轮胎，第 1 段（车手 2）：",
        "tyre_seg2_p2": "轮胎，第 2 段（车手 2）：",
        "pit1_p2": "第 1 次进站（车手 2）：",
        "tyre_seg3_p2": "轮胎，第 3 段（车手 2）：",
        "pit2_p2": "第 2 次进站（车手 2）：",
        "comparison_result": "比较结果",
        "faster_sim": "模拟中更快",
        "strategy": "策略",
        "pit_stops": "进站",
        "race_time_sec": "比赛时间，秒",
        "monte_carlo_sec": "蒙特卡洛，秒",
        "download_comparison": "📥 下载比较 CSV",
        "lap_pace": "圈速",
        "strategy_timeline": "策略时间线",
        "tyres_and_stops": "比赛中的轮胎与进站",
        "gap_evolution": "差距变化",
        "cumulative_gap_title": "累计时间差：车手 1 减车手 2",
        "gap_sec": "差距，秒",
        "gap_caption": "正值表示第一位车手正在损失时间，负值表示他领先。",
        "race_time_spread": "比赛时间分布",
        "distribution_title": "300 次模拟的比赛时间分布",
        "race_time_sec_x": "最终时间，秒",
        "runs_count": "模拟次数",
        "winner_forecast": "🏆 比赛冠军预测",
        "qualifying_forecast": "⏱️ 排位赛预测",
        "pos": "名次",
        "driver": "车手",
        "team": "车队",
        "quali_time_sec": "排位时间，秒",
        "gap_sec": "差距，秒",
        "download_quali": "📥 下载排位赛 CSV",
        "quali_gap_title": "排位赛与杆位的差距",
        "pole": "杆位",
        "best_strategy": "最佳策略",
        "pit": "进站",
        "race_time": "比赛时间",
        "points": "积分",
        "expected_points": "预期积分",
        "download_prediction": "📥 下载预测 CSV",
        "championship": "🏁 车手积分榜",
        "add_result": "➕ 将比赛结果加入积分榜",
        "reset_champ": "🗑️ 重置积分榜",
        "result_added": "比赛结果已加入积分榜。",
        "champ_reset": "积分榜已重置。",
        "champ_empty": "还没有保存的比赛。点击“将比赛结果加入积分榜”。",
        "champ_title": "车手积分榜 — 赛季",
        "points_x": "积分",
        "auto_strategy": "🤖 自动寻找策略",
        "start_position": "发车位置：",
        "max_stops": "最多进站次数：",
        "pace_best_strategy": "最佳策略圈速",
        "lap": "圈",
        "lap_time_sec": "圈速，秒",
        "strategy_segments": "最佳策略分段",
        "mc_mean": "蒙特卡洛平均时间",
        "spread": "波动",
        "whatif_mode": "🔀 “如果这样”模式",
        "tyre_seg1": "轮胎，第 1 段：",
        "tyre_seg2": "轮胎，第 2 段：",
        "baseline_pit": "基准进站圈：",
        "alt_pit": "替代进站圈：",
        "baseline": "基准方案",
        "alternative": "替代方案",
        "difference": "差异",
        "data_load_error": "无法加载数据。请检查 api.jolpi.ca 的访问。",
        "no_season_drivers": "API 未返回 {season} 赛季车手。显示所有已加载车手。",
        "caption_model": "预测基于简化模型，不考虑可靠性、罚时和真实车队战术。",
    },
}


def tr(key):
    lang = st.session_state.get("lang", "ru")
    return TRANSLATIONS.get(lang, TRANSLATIONS["ru"]).get(key, key)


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

POINTS_SYSTEM = {
    1: 25,
    2: 18,
    3: 15,
    4: 12,
    5: 10,
    6: 8,
    7: 6,
    8: 4,
    9: 2,
    10: 1,
}


def inject_css():
    css = """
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
    """

    st.markdown(textwrap.dedent(css), unsafe_allow_html=True)


def render_hero():
    hero_html = f"""
    <div class="hero">
        <div class="hero-kicker">{tr("hero_kicker")}</div>
        <h1>{tr("hero_title")}</h1>
        <p>{tr("hero_desc")}</p>
    </div>
    """

    st.markdown(textwrap.dedent(hero_html), unsafe_allow_html=True)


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


@st.cache_data(ttl=86400, show_spinner=False)
def load_season_circuits(year):
    try:
        response = requests.get(
            f"{API_BASE}/{year}/races.json?limit=100",
            timeout=20,
        )
        response.raise_for_status()
        payload = response.json()

        circuits = []

        for race in payload["MRData"]["RaceTable"]["Races"]:
            circuits.append(race["Circuit"]["circuitId"])

        return circuits
    except Exception:
        return []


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
                "Driver": driver_name,
                "Team": team_name or "—",
                "QualiTime": round(quali_time, 3),
            }
        )

    rows.sort(key=lambda item: item["QualiTime"])

    leader_time = rows[0]["QualiTime"]

    for position, row in enumerate(rows, start=1):
        row["Pos"] = position
        row["Gap"] = round(row["QualiTime"] - leader_time, 3)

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
    dnf_lap=None,
):
    total_laps = track["laps"]
    lap_times = []
    current_lap = 1

    for stint_index, (compound, stint_length) in enumerate(stints):
        for age in range(1, stint_length + 1):
            if dnf_lap is not None and current_lap >= dnf_lap:
                return lap_times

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
    dnf_prob=0.0,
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

        dnf_lap = (
            int(rng.integers(1, total_laps))
            if rng.random() < dnf_prob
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
            dnf_lap=dnf_lap,
        )

        if dnf_lap is not None:
            times.append(np.nan)
        else:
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
    dnf_prob=0.0,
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
        dnf_prob=dnf_prob,
    )

    return {
        "laps": laps,
        "total_time": sum(laps),
        "mc_mean": float(np.nanmean(mc_times)),
        "mc_std": float(np.nanstd(mc_times)),
        "mc_times": mc_times,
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
    allowed_stops=(1, 2),
):
    total_laps = track["laps"]
    best_result = None

    for compounds in STRATEGY_TEMPLATES:
        stop_count = len(compounds) - 1

        if stop_count not in allowed_stops:
            continue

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
    dnf_prob=0.0,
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
            dnf_prob=dnf_prob,
        )
        item["mc_mean"] = float(np.nanmean(mc_times))
        item["mc_std"] = float(np.nanstd(mc_times))

    for item in predictions[mc_top_n:]:
        item["mc_mean"] = None
        item["mc_std"] = None

    return predictions


def render_strategy_timeline(stints_by_driver, total_laps, title):
    colors = {
        "SOFT": "#ff4b45",
        "MEDIUM": "#ffd166",
        "HARD": "#e8e8e8",
        "INTERMEDIATE": "#2ecc71",
        "WET": "#3498db",
    }

    fig = go.Figure()
    seen_compounds = set()

    for driver_name, stints in stints_by_driver.items():
        current_lap = 1

        for compound, stint_length in stints:
            end_lap = current_lap + stint_length - 1
            show_legend = compound not in seen_compounds
            seen_compounds.add(compound)

            fig.add_trace(
                go.Bar(
                    y=[driver_name],
                    x=[stint_length],
                    base=[current_lap - 1],
                    orientation="h",
                    marker_color=colors.get(compound, "#999999"),
                    name=compound,
                    showlegend=show_legend,
                    text=compound,
                    textposition="inside",
                    hovertemplate=(
                        f"{driver_name}<br>"
                        f"{compound}: {current_lap}–{end_lap}"
                        "<extra></extra>"
                    ),
                )
            )

            current_lap = end_lap + 1

    fig.update_layout(
        template="plotly_dark",
        title=title,
        barmode="stack",
        xaxis_title=tr("lap"),
        yaxis_title="",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=260 + 55 * max(1, len(stints_by_driver)),
        margin=dict(l=20, r=20, t=60, b=20),
    )

    fig.update_xaxes(range=[1, total_laps + 1])
    st.plotly_chart(fig, use_container_width=True)


def render_comparison(
    track,
    drivers,
    tyre_specs_by_weather,
    weather_name,
    weather_change,
    sc_prob,
    traffic_penalty,
    dnf_prob,
    track_name,
):
    total_laps = track["laps"]
    compounds = list(TYRE_BASE.keys())

    stop_count = st.sidebar.radio(
        tr("pit_stops_count"),
        [1, 2],
        horizontal=True,
    )

    st.sidebar.header(tr("driver1"))
    driver_1_name = st.sidebar.selectbox(
        tr("first_driver"),
        list(drivers.keys()),
        index=0,
        key="driver_1",
    )
    start_1 = st.sidebar.slider(
        tr("start_pos_1"),
        1,
        20,
        1,
        key="start_1",
    )
    tyre_1a = st.sidebar.selectbox(
        tr("tyre_seg1_p1"),
        compounds,
        index=compounds.index("MEDIUM"),
        key="tyre_1a",
    )
    tyre_1b = st.sidebar.selectbox(
        tr("tyre_seg2_p1"),
        compounds,
        index=compounds.index("HARD"),
        key="tyre_1b",
    )

    pit_1a = st.sidebar.slider(
        tr("pit1_p1"),
        5,
        total_laps - 10,
        total_laps // 2,
        key="pit_1a",
    )

    if stop_count == 2:
        tyre_1c = st.sidebar.selectbox(
            tr("tyre_seg3_p1"),
            compounds,
            index=compounds.index("SOFT"),
            key="tyre_1c",
        )
        pit_1b = st.sidebar.slider(
            tr("pit2_p1"),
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

    st.sidebar.header(tr("driver2"))
    driver_2_name = st.sidebar.selectbox(
        tr("second_driver"),
        list(drivers.keys()),
        index=1 if len(drivers) > 1 else 0,
        key="driver_2",
    )
    start_2 = st.sidebar.slider(
        tr("start_pos_2"),
        1,
        20,
        2,
        key="start_2",
    )
    tyre_2a = st.sidebar.selectbox(
        tr("tyre_seg1_p2"),
        compounds,
        index=compounds.index("SOFT"),
        key="tyre_2a",
    )
    tyre_2b = st.sidebar.selectbox(
        tr("tyre_seg2_p2"),
        compounds,
        index=compounds.index("MEDIUM"),
        key="tyre_2b",
    )

    pit_2a = st.sidebar.slider(
        tr("pit1_p2"),
        5,
        total_laps - 10,
        max(5, total_laps // 2 + 5),
        key="pit_2a",
    )

    if stop_count == 2:
        tyre_2c = st.sidebar.selectbox(
            tr("tyre_seg3_p2"),
            compounds,
            index=compounds.index("HARD"),
            key="tyre_2c",
        )
        pit_2b = st.sidebar.slider(
            tr("pit2_p2"),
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
        dnf_prob=dnf_prob,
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
        dnf_prob=dnf_prob,
    )

    delta = result_1["total_time"] - result_2["total_time"]
    winner = driver_1_name if delta < 0 else driver_2_name

    st.subheader(tr("comparison_result"))

    col1, col2, col3 = st.columns(3)
    col1.metric(
        driver_1_name,
        f"{result_1['total_time']:.2f} sec",
        f"{delta:+.2f} sec",
        delta_color="inverse",
    )
    col2.metric(
        driver_2_name,
        f"{result_2['total_time']:.2f} sec",
        f"{-delta:+.2f} sec",
        delta_color="inverse",
    )
    col3.metric(
        tr("faster_sim"),
        winner.split(" (")[0],
        f"{abs(delta):.2f} sec",
    )

    comparison_df = pd.DataFrame(
        [
            {
                "Driver": driver_1_name,
                "Grid": start_1,
                "Strategy": " → ".join(c for c, _ in stints_1),
                "PitStops": (
                    ", ".join(str(p) for p in (pit_1a, pit_1b))
                    if stop_count == 2
                    else str(pit_1a)
                ),
                "RaceTime": round(result_1["total_time"], 2),
                "MonteCarlo": round(result_1["mc_mean"], 2),
            },
            {
                "Driver": driver_2_name,
                "Grid": start_2,
                "Strategy": " → ".join(c for c, _ in stints_2),
                "PitStops": (
                    ", ".join(str(p) for p in (pit_2a, pit_2b))
                    if stop_count == 2
                    else str(pit_2a)
                ),
                "RaceTime": round(result_2["total_time"], 2),
                "MonteCarlo": round(result_2["mc_mean"], 2),
            },
        ]
    )

    display_df = comparison_df.rename(
        columns={
            "Driver": tr("driver"),
            "Grid": tr("start_position"),
            "Strategy": tr("strategy"),
            "PitStops": tr("pit_stops"),
            "RaceTime": tr("race_time_sec"),
            "MonteCarlo": tr("monte_carlo_sec"),
        }
    )

    st.dataframe(display_df, use_container_width=True, hide_index=True)

    st.download_button(
        tr("download_comparison"),
        comparison_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="f1_comparison.csv",
        mime="text/csv",
    )

    st.subheader(tr("lap_pace"))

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
        title=tr("lap_pace"),
        xaxis_title=tr("lap"),
        yaxis_title=tr("lap_time_sec"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        height=520,
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader(tr("strategy_timeline"))

    render_strategy_timeline(
        {
            driver_1_name: stints_1,
            driver_2_name: stints_2,
        },
        total_laps,
        tr("tyres_and_stops"),
    )

    st.subheader(tr("gap_evolution"))

    cumulative_1 = np.cumsum(result_1["laps"])
    cumulative_2 = np.cumsum(result_2["laps"])
    gap = cumulative_1 - cumulative_2

    gap_fig = go.Figure()

    gap_fig.add_trace(
        go.Scatter(
            x=lap_numbers,
            y=gap,
            mode="lines",
            name=tr("gap_sec"),
            line=dict(width=3, color="#ff4b45"),
            fill="tozeroy",
            fillcolor="rgba(255, 75, 69, 0.16)",
        )
    )

    gap_fig.add_hline(
        y=0,
        line_dash="dash",
        line_color="rgba(255,255,255,0.35)",
    )

    gap_fig.update_layout(
        template="plotly_dark",
        title=tr("cumulative_gap_title"),
        xaxis_title=tr("lap"),
        yaxis_title=tr("gap_sec"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        height=420,
    )

    st.plotly_chart(gap_fig, use_container_width=True)
    st.caption(tr("gap_caption"))

    st.subheader(tr("race_time_spread"))

    mc_fig = go.Figure()

    mc_fig.add_trace(
        go.Histogram(
            x=result_1["mc_times"][np.isfinite(result_1["mc_times"])],
            name=driver_1_name,
            opacity=0.65,
            marker_color="#ff4b45",
            nbinsx=30,
        )
    )

    mc_fig.add_trace(
        go.Histogram(
            x=result_2["mc_times"][np.isfinite(result_2["mc_times"])],
            name=driver_2_name,
            opacity=0.65,
            marker_color="#4da3ff",
            nbinsx=30,
        )
    )

    mc_fig.update_layout(
        template="plotly_dark",
        title=tr("distribution_title"),
        xaxis_title=tr("race_time_sec_x"),
        yaxis_title=tr("runs_count"),
        barmode="overlay",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=420,
    )

    st.plotly_chart(mc_fig, use_container_width=True)


def render_winner_predictor(
    track,
    drivers,
    tyre_specs_by_weather,
    weather_name,
    weather_change,
    sc_prob,
    traffic_penalty,
    dnf_prob,
    track_name,
    season,
):
    st.subheader(tr("winner_forecast"))

    qualifying = predict_qualifying(
        track=track,
        drivers=drivers,
        weather_name=weather_name,
    )

    st.subheader(tr("qualifying_forecast"))

    quali_df = pd.DataFrame(qualifying)
    quali_display = quali_df.rename(
        columns={
            "Pos": tr("pos"),
            "Driver": tr("driver"),
            "Team": tr("team"),
            "QualiTime": tr("quali_time_sec"),
            "Gap": tr("gap_sec"),
        }
    )

    st.dataframe(quali_display, use_container_width=True, hide_index=True)

    st.download_button(
        tr("download_quali"),
        quali_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="f1_qualifying.csv",
        mime="text/csv",
    )

    quali_top = quali_df.head(10).iloc[::-1]

    quali_fig = go.Figure(
        go.Bar(
            x=quali_top["Gap"],
            y=quali_top["Driver"],
            orientation="h",
            marker=dict(
                color=quali_top["Gap"],
                colorscale=[[0.0, "#ff4b45"], [1.0, "#5a0a08"]],
            ),
            text=[
                tr("pole") if gap == 0 else f"+{gap:.3f} sec"
                for gap in quali_top["Gap"]
            ],
            textposition="outside",
        )
    )

    quali_fig.update_layout(
        template="plotly_dark",
        title=tr("quali_gap_title"),
        xaxis_title=tr("gap_sec"),
        yaxis_title="",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=460,
        showlegend=False,
    )

    st.plotly_chart(quali_fig, use_container_width=True)

    grid_order = quali_df["Driver"].tolist()

    with st.spinner("..."):
        predictions = predict_winner(
            track=track,
            drivers=drivers,
            tyre_specs_by_weather=tyre_specs_by_weather,
            weather_name=weather_name,
            weather_change=weather_change,
            sc_prob=sc_prob,
            traffic_penalty=traffic_penalty,
            grid_order=grid_order,
            dnf_prob=dnf_prob,
        )

    winner = predictions[0]

    col1, col2, col3 = st.columns(3)
    col1.metric(
        tr("winner_forecast"),
        winner["driver"].split(" (")[0],
        f"P{winner['grid']}",
    )
    col2.metric(
        tr("best_strategy"),
        " → ".join(winner["compounds"]),
        f"{tr('pit')}: {', '.join(map(str, winner['pit_laps']))}",
    )
    col3.metric(
        tr("race_time"),
        f"{winner['total_time']:.2f} sec",
    )

    top_n = min(10, len(predictions))
    leader_time = predictions[0]["total_time"]
    rows = []

    for position, item in enumerate(predictions[:top_n], start=1):
        points = POINTS_SYSTEM.get(position, 0)
        expected_points = points * (1 - dnf_prob)

        rows.append(
            {
                "Pos": position,
                "Driver": item["driver"],
                "Team": item.get("team", "—"),
                "Grid": item["grid"],
                "Strategy": " → ".join(item["compounds"]),
                "PitStops": ", ".join(map(str, item["pit_laps"])),
                "Time": round(item["total_time"], 2),
                "Gap": round(item["total_time"] - leader_time, 2),
                "Points": points,
                "ExpectedPoints": round(expected_points, 1),
                "MonteCarlo": (
                    round(item["mc_mean"], 2)
                    if item["mc_mean"] is not None
                    else "—"
                ),
            }
        )

    pred_df = pd.DataFrame(rows)

    pred_display = pred_df.rename(
        columns={
            "Pos": tr("pos"),
            "Driver": tr("driver"),
            "Team": tr("team"),
            "Grid": tr("start_position"),
            "Strategy": tr("strategy"),
            "PitStops": tr("pit_stops"),
            "Time": tr("race_time_sec"),
            "Gap": tr("gap_sec"),
            "Points": tr("points"),
            "ExpectedPoints": tr("expected_points"),
            "MonteCarlo": tr("monte_carlo_sec"),
        }
    )

    st.dataframe(pred_display, use_container_width=True, hide_index=True)

    st.download_button(
        tr("download_prediction"),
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
            text=[f"+{gap:.2f} sec" for gap in gaps[::-1]],
            textposition="outside",
        )
    )

    fig.update_layout(
        template="plotly_dark",
        title=tr("race_time_spread"),
        xaxis_title=tr("gap_sec"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=520,
        showlegend=False,
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader(tr("championship"))

    championship_key = f"championship_{season}"

    if championship_key not in st.session_state:
        st.session_state[championship_key] = {}

    championship = st.session_state[championship_key]

    col_add, col_reset = st.columns(2)

    with col_add:
        add_result = st.button(
            tr("add_result"),
            key=f"add_points_{season}",
        )

    with col_reset:
        reset_championship = st.button(
            tr("reset_champ"),
            key=f"reset_champ_{season}",
        )

    if add_result:
        for _, row in pred_df.iterrows():
            driver_name = row["Driver"]
            points = int(row["Points"])
            championship[driver_name] = (
                championship.get(driver_name, 0) + points
            )

        st.session_state[championship_key] = championship
        st.success(tr("result_added"))

    if reset_championship:
        st.session_state[championship_key] = {}
        championship = {}
        st.success(tr("champ_reset"))

    if championship:
        championship_rows = [
            {"Driver": driver_name, "Points": points}
            for driver_name, points in championship.items()
        ]

        championship_df = pd.DataFrame(championship_rows)
        championship_df = championship_df.sort_values(
            "Points",
            ascending=False,
        ).reset_index(drop=True)

        championship_df.insert(
            0,
            "Pos",
            range(1, len(championship_df) + 1),
        )

        champ_display = championship_df.rename(
            columns={
                "Pos": tr("pos"),
                "Driver": tr("driver"),
                "Points": tr("points"),
            }
        )

        st.dataframe(
            champ_display,
            use_container_width=True,
            hide_index=True,
        )

        champ_fig = go.Figure(
            go.Bar(
                x=championship_df["Points"],
                y=championship_df["Driver"],
                orientation="h",
                marker_color="#ff4b45",
                text=championship_df["Points"],
                textposition="outside",
            )
        )

        champ_fig.update_layout(
            template="plotly_dark",
            title=f"{tr('champ_title')} {season}",
            xaxis_title=tr("points_x"),
            yaxis_title="",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=420,
            showlegend=False,
        )

        st.plotly_chart(champ_fig, use_container_width=True)
    else:
        st.info(tr("champ_empty"))

    st.caption(tr("caption_model"))


def render_auto_strategy(
    track,
    drivers,
    tyre_specs_by_weather,
    weather_name,
    weather_change,
    sc_prob,
    traffic_penalty,
    dnf_prob,
    track_name,
):
    st.subheader(tr("auto_strategy"))

    driver_name = st.selectbox(
        tr("driver"),
        list(drivers.keys()),
        key="auto_driver",
    )
    start_position = st.slider(
        tr("start_position"),
        1,
        20,
        1,
        key="auto_start",
    )
    max_stops = st.radio(
        tr("max_stops"),
        [1, 2],
        horizontal=True,
        key="auto_stops",
    )

    driver_profile, team_profile, team_name = get_strategy_profile(driver_name)

    with st.spinner("..."):
        best = find_best_strategy(
            track=track,
            driver_bonus=drivers[driver_name],
            tyre_specs_by_weather=tyre_specs_by_weather,
            weather_name=weather_name,
            weather_change=weather_change,
            start_position=start_position,
            traffic_penalty=traffic_penalty,
            tyre_mgmt=driver_profile["tyre_mgmt"],
            pit_loss_mod=team_profile["pit_skill"],
            pit_bias=team_profile["pit_bias"],
            allowed_stops=(1, 2) if max_stops == 2 else (1,),
        )

    col1, col2, col3 = st.columns(3)
    col1.metric(tr("driver"), driver_name.split(" (")[0], team_name or "—")
    col2.metric(
        tr("best_strategy"),
        " → ".join(best["compounds"]),
        f"{tr('pit')}: {', '.join(map(str, best['pit_laps']))}",
    )
    col3.metric(tr("race_time"), f"{best['total_time']:.2f} sec")

    pace_fig = go.Figure(
        go.Scatter(
            x=list(range(1, track["laps"] + 1)),
            y=best["laps"],
            mode="lines",
            line=dict(width=3, color="#ff4b45"),
        )
    )

    pace_fig.update_layout(
        template="plotly_dark",
        title=tr("pace_best_strategy"),
        xaxis_title=tr("lap"),
        yaxis_title=tr("lap_time_sec"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=460,
    )

    st.plotly_chart(pace_fig, use_container_width=True)

    render_strategy_timeline(
        {driver_name: best["stints"]},
        track["laps"],
        tr("strategy_segments"),
    )

    mc_times = run_monte_carlo(
        track=track,
        driver_bonus=drivers[driver_name],
        tyre_specs_by_weather=tyre_specs_by_weather,
        stints=best["stints"],
        weather_name=weather_name,
        sc_prob=sc_prob,
        weather_change=weather_change,
        tyre_mgmt=driver_profile["tyre_mgmt"],
        pit_loss_mod=team_profile["pit_skill"],
        start_position=start_position,
        traffic_penalty=traffic_penalty,
        dnf_prob=dnf_prob,
    )

    finite_times = mc_times[np.isfinite(mc_times)]

    col1, col2 = st.columns(2)
    col1.metric(tr("mc_mean"), f"{np.mean(finite_times):.2f} sec")
    col2.metric(tr("spread"), f"{np.std(finite_times):.2f} sec")


def render_what_if(
    track,
    drivers,
    tyre_specs_by_weather,
    weather_name,
    weather_change,
    sc_prob,
    traffic_penalty,
    track_name,
):
    st.subheader(tr("whatif_mode"))

    driver_name = st.selectbox(
        tr("driver"),
        list(drivers.keys()),
        key="whatif_driver",
    )
    compounds = list(TYRE_BASE.keys())

    tyre_a = st.selectbox(
        tr("tyre_seg1"),
        compounds,
        index=compounds.index("MEDIUM"),
        key="whatif_tyre_a",
    )
    tyre_b = st.selectbox(
        tr("tyre_seg2"),
        compounds,
        index=compounds.index("HARD"),
        key="whatif_tyre_b",
    )

    baseline_pit = st.slider(
        tr("baseline_pit"),
        5,
        track["laps"] - 5,
        track["laps"] // 2,
        key="whatif_baseline_pit",
    )
    alternative_pit = st.slider(
        tr("alt_pit"),
        5,
        track["laps"] - 5,
        min(track["laps"] - 5, track["laps"] // 2 + 5),
        key="whatif_alt_pit",
    )

    baseline_stints = make_stints(
        (tyre_a, tyre_b),
        (baseline_pit,),
        track["laps"],
    )
    alternative_stints = make_stints(
        (tyre_a, tyre_b),
        (alternative_pit,),
        track["laps"],
    )

    baseline = evaluate_strategy(
        track=track,
        driver_bonus=drivers[driver_name],
        tyre_specs_by_weather=tyre_specs_by_weather,
        stints=baseline_stints,
        weather_name=weather_name,
        sc_prob=sc_prob,
        weather_change=weather_change,
        start_position=1,
        traffic_penalty=traffic_penalty,
    )

    alternative = evaluate_strategy(
        track=track,
        driver_bonus=drivers[driver_name],
        tyre_specs_by_weather=tyre_specs_by_weather,
        stints=alternative_stints,
        weather_name=weather_name,
        sc_prob=sc_prob,
        weather_change=weather_change,
        start_position=1,
        traffic_penalty=traffic_penalty,
    )

    delta = alternative["total_time"] - baseline["total_time"]

    col1, col2, col3 = st.columns(3)
    col1.metric(tr("baseline"), f"{baseline['total_time']:.2f} sec")
    col2.metric(tr("alternative"), f"{alternative['total_time']:.2f} sec")
    col3.metric(tr("difference"), f"{delta:+.2f} sec", delta_color="inverse")

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=list(range(1, track["laps"] + 1)),
            y=baseline["laps"],
            mode="lines",
            name=f"{tr('pit')} {baseline_pit}",
            line=dict(width=3, color="#ff4b45"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=list(range(1, track["laps"] + 1)),
            y=alternative["laps"],
            mode="lines",
            name=f"{tr('pit')} {alternative_pit}",
            line=dict(width=3, color="#4da3ff"),
        )
    )

    fig.update_layout(
        template="plotly_dark",
        title=tr("whatif_mode"),
        xaxis_title=tr("lap"),
        yaxis_title=tr("lap_time_sec"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        height=480,
    )

    st.plotly_chart(fig, use_container_width=True)


def main():
    inject_css()

    if "lang" not in st.session_state:
        st.session_state["lang"] = "ru"

    current_lang_label = next(
        (
            label
            for label, code in LANG_OPTIONS.items()
            if code == st.session_state["lang"]
        ),
        "Русский",
    )

    language_label = st.sidebar.selectbox(
        "Язык / Language / 语言",
        list(LANG_OPTIONS.keys()),
        index=list(LANG_OPTIONS.keys()).index(current_lang_label),
        key="lang_selector",
    )

    st.session_state["lang"] = LANG_OPTIONS[language_label]

    render_hero()

    scenario = {}

    raw_scenario = st.query_params.get("scenario")

    if raw_scenario:
        try:
            scenario = json.loads(raw_scenario)
        except Exception:
            scenario = {}

    with st.spinner("..."):
        tracks_raw, drivers_raw, drivers_by_season = load_all_f1_data()

    if not tracks_raw or not drivers_raw:
        st.error(tr("data_load_error"))
        st.stop()

    st.sidebar.header(tr("general_settings"))

    available_seasons = list(range(2026, 1999, -1))
    default_season = scenario.get("season", 2026)

    season_index = (
        available_seasons.index(default_season)
        if default_season in available_seasons
        else 0
    )

    season = st.sidebar.selectbox(
        tr("season"),
        available_seasons,
        index=season_index,
        key="selected_season",
    )

    season_circuit_ids = load_season_circuits(season)

    filtered_tracks_raw = tracks_raw

    if season_circuit_ids:
        filtered_tracks_raw = {
            circuit_id: display_name
            for circuit_id, display_name in tracks_raw.items()
            if circuit_id in season_circuit_ids
        }

    if not filtered_tracks_raw:
        filtered_tracks_raw = tracks_raw

    tracks = build_track_config(filtered_tracks_raw)

    default_track = scenario.get("track")
    track_index = 0

    if default_track in tracks:
        track_index = list(tracks.keys()).index(default_track)

    selected_track_name = st.sidebar.selectbox(
        tr("track_of_season"),
        list(tracks.keys()),
        index=track_index,
    )

    default_weather = scenario.get("weather", "Сухо")
    weather_index = (
        list(WEATHER.keys()).index(default_weather)
        if default_weather in WEATHER
        else 0
    )

    weather_name = st.sidebar.selectbox(
        tr("weather"),
        list(WEATHER.keys()),
        index=weather_index,
    )

    track = tracks[selected_track_name]
    total_laps = track["laps"]

    sc_prob = st.sidebar.slider(
        tr("sc_prob"),
        0,
        100,
        60,
    ) / 100.0

    traffic_penalty = st.sidebar.slider(
        tr("traffic_penalty"),
        0.0,
        0.5,
        0.10,
        0.01,
    )

    dnf_prob = st.sidebar.slider(
        tr("dnf_prob"),
        0,
        20,
        5,
    ) / 100.0

    weather_change = None
    change_weather = st.sidebar.checkbox(tr("weather_change"))

    if change_weather:
        change_lap = st.sidebar.slider(
            tr("change_lap"),
            5,
            total_laps - 5,
            total_laps // 2,
        )
        weather_after = st.sidebar.selectbox(
            tr("weather_after"),
            [w for w in WEATHER if w != weather_name],
        )
        weather_change = {"lap": change_lap, "weather": weather_after}

    mode_keys = ["compare", "predict", "auto", "whatif"]
    mode_labels = [tr(key) for key in mode_keys]

    default_mode_key = scenario.get("mode", "compare")
    mode_default_index = (
        mode_keys.index(default_mode_key)
        if default_mode_key in mode_keys
        else 0
    )

    selected_mode_label = st.sidebar.radio(
        tr("mode"),
        mode_labels,
        index=mode_default_index,
    )

    mode_key = mode_keys[mode_labels.index(selected_mode_label)]

    if st.sidebar.button(tr("save_scenario")):
        scenario_data = {
            "season": season,
            "track": selected_track_name,
            "weather": weather_name,
            "mode": mode_key,
        }
        st.query_params["scenario"] = json.dumps(scenario_data)
        st.sidebar.success(tr("scenario_saved"))

    drivers = build_driver_config(drivers_raw)
    drivers.update(CURRENT_GRID_2026)
    drivers_by_season[2026] = CURRENT_GRID_2026

    selected_grid = load_season_drivers(season)

    if not selected_grid:
        selected_grid = dict(
            sorted(drivers_by_season.get(season, {}).items())
        )

    if not selected_grid and season == 2026:
        selected_grid = CURRENT_GRID_2026

    if not selected_grid:
        st.info(tr("no_season_drivers").format(season=season))
        selected_grid = drivers

    tyre_specs_by_weather = get_all_tyre_specs(track)

    if mode_key == "predict":
        render_winner_predictor(
            track=track,
            drivers=selected_grid,
            tyre_specs_by_weather=tyre_specs_by_weather,
            weather_name=weather_name,
            weather_change=weather_change,
            sc_prob=sc_prob,
            traffic_penalty=traffic_penalty,
            dnf_prob=dnf_prob,
            track_name=f"{selected_track_name} • {season}",
            season=season,
        )
    elif mode_key == "auto":
        render_auto_strategy(
            track=track,
            drivers=selected_grid,
            tyre_specs_by_weather=tyre_specs_by_weather,
            weather_name=weather_name,
            weather_change=weather_change,
            sc_prob=sc_prob,
            traffic_penalty=traffic_penalty,
            dnf_prob=dnf_prob,
            track_name=f"{selected_track_name} • {season}",
        )
    elif mode_key == "whatif":
        render_what_if(
            track=track,
            drivers=selected_grid,
            tyre_specs_by_weather=tyre_specs_by_weather,
            weather_name=weather_name,
            weather_change=weather_change,
            sc_prob=sc_prob,
            traffic_penalty=traffic_penalty,
            track_name=f"{selected_track_name} • {season}",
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
            dnf_prob=dnf_prob,
            track_name=f"{selected_track_name} • {season}",
        )


if __name__ == "__main__":
    main()
