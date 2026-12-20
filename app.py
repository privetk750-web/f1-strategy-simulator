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
        "theme": "Тема",
        "theme_dark": "🌙 Тёмная",
        "theme_light": "☀️ Светлая",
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
        "season_forecast": "📅 Прогноз сезона",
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
        "track_map": "🗺️ Карта трассы",
        "play_race": "▶️ Проиграть заезд",
        "start_finish": "Старт / финиш",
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
        "include_reserves": "Резервные пилоты участвуют в квалификации",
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
        "constructors_championship": "🏆 Кубок конструкторов",
        "add_result": "➕ Добавить результат гонки в чемпионат",
        "reset_champ": "🗑️ Сбросить чемпионат",
        "result_added": "Результат гонки добавлен в личный зачёт.",
        "champ_reset": "Личный зачёт сброшен.",
        "champ_empty": "Пока нет сохранённых гонок. Нажми «Добавить результат гонки в чемпионат».",
        "constructors_empty": "Пока нет данных Кубка конструкторов.",
        "champ_title": "Личный зачёт — сезон",
        "points_x": "Очки",
        "import_export": "💾 Экспорт и импорт турнира",
        "export_drivers": "📥 Экспорт личного зачёта",
        "export_constructors": "📥 Экспорт Кубка конструкторов",
        "import_championship": "📤 Импорт таблиц турнира",
        "import_drivers": "Импорт личного зачёта CSV",
        "import_constructors": "Импорт Кубка конструкторов CSV",
        "import_button": "Применить импорт",
        "import_success": "Таблица успешно импортирована.",
        "import_error": "Не удалось прочитать CSV. Проверь колонки.",
        "import_columns_error": "В файле должны быть колонки Driver и Points или Team и Points.",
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
        "season_forecast_desc": "Приложение проведёт все гонки сезона и построит итоговый зачёт.",
        "simulate_season": "🚀 Симулировать сезон",
        "season_drivers": "Личный зачёт по итогам сезона",
        "season_constructors": "Кубок конструкторов по итогам сезона",
        "season_winners": "Победители этапов",
        "season_done": "Сезон симулирован.",
        "race": "Этап",
        "winner": "Победитель",
        "sprint_count": "Количество спринтов в сезоне:",
        "season_sprints": "Спринты сезона",
        "expected_dnf": "Ожидаемые сходы",
        "data_load_error": "Не удалось загрузить данные. Проверьте доступ к api.jolpi.ca.",
        "no_season_drivers": "Для сезона {season} API не вернул состав. Показываю всех загруженных пилотов.",
        "caption_model": "Прогноз основан на упрощённой модели. Он не учитывает штрафы и реальную тактику команд.",
    },
    "en": {
        "hero_kicker": "F1 Strategy Lab",
        "hero_title": "Formula 1 Strategy Simulator",
        "hero_desc": "Compare two drivers, account for weather, traffic, grid positions and predict the winner for circuits from 2000 to 2026.",
        "language": "Language / Язык / 语言",
        "theme": "Theme",
        "theme_dark": "🌙 Dark",
        "theme_light": "☀️ Light",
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
        "season_forecast": "📅 Season forecast",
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
        "track_map": "🗺️ Track map",
        "play_race": "▶️ Play race",
        "start_finish": "Start / finish",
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
        "include_reserves": "Reserve drivers participate in qualifying",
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
        "constructors_championship": "🏆 Constructors' Championship",
        "add_result": "➕ Add race result to championship",
        "reset_champ": "🗑️ Reset championship",
        "result_added": "Race result added to the championship.",
        "champ_reset": "Championship reset.",
        "champ_empty": "No saved races yet. Click 'Add race result to championship'.",
        "constructors_empty": "No constructors' championship data yet.",
        "champ_title": "Drivers' championship — season",
        "points_x": "Points",
        "import_export": "💾 Tournament export and import",
        "export_drivers": "📥 Export drivers' standings",
        "export_constructors": "📥 Export constructors' standings",
        "import_championship": "📤 Import tournament tables",
        "import_drivers": "Import drivers' standings CSV",
        "import_constructors": "Import constructors' standings CSV",
        "import_button": "Apply import",
        "import_success": "Table imported successfully.",
        "import_error": "Could not read the CSV. Check the columns.",
        "import_columns_error": "The file must contain Driver and Points or Team and Points columns.",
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
        "season_forecast_desc": "The app will simulate every race of the season and build the final standings.",
        "simulate_season": "🚀 Simulate season",
        "season_drivers": "Drivers' standings after the season",
        "season_constructors": "Constructors' standings after the season",
        "season_winners": "Race winners",
        "season_done": "Season simulated.",
        "race": "Race",
        "winner": "Winner",
        "sprint_count": "Number of sprint weekends:",
        "season_sprints": "Season sprints",
        "expected_dnf": "Expected DNFs",
        "data_load_error": "Failed to load data. Check access to api.jolpi.ca.",
        "no_season_drivers": "The API returned no drivers for {season}. Showing all loaded drivers.",
        "caption_model": "The prediction is based on a simplified model. It does not include penalties or real team tactics.",
    },
    "zh": {
        "hero_kicker": "F1 策略实验室",
        "hero_title": "一级方程式策略模拟器",
        "hero_desc": "比较两位车手的策略，考虑天气、交通、发车位置，并预测 2000 至 2026 年各赛道的冠军。",
        "language": "语言 / Language / Язык",
        "theme": "主题",
        "theme_dark": "🌙 深色",
        "theme_light": "☀️ 浅色",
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
        "season_forecast": "📅 赛季预测",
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
        "track_map": "🗺️ 赛道地图",
        "play_race": "▶️ 播放比赛",
        "start_finish": "起点 / 终点",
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
        "include_reserves": "后备车手参加排位赛",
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
        "constructors_championship": "🏆 车队积分榜",
        "add_result": "➕ 将比赛结果加入积分榜",
        "reset_champ": "🗑️ 重置积分榜",
        "result_added": "比赛结果已加入积分榜。",
        "champ_reset": "积分榜已重置。",
        "champ_empty": "还没有保存的比赛。点击“将比赛结果加入积分榜”。",
        "constructors_empty": "还没有车队积分榜数据。",
        "champ_title": "车手积分榜 — 赛季",
        "points_x": "积分",
        "import_export": "💾 锦标赛导入与导出",
        "export_drivers": "📥 导出车手积分榜",
        "export_constructors": "📥 导出国队积分榜",
        "import_championship": "📤 导入锦标赛表格",
        "import_drivers": "导入车手积分榜 CSV",
        "import_constructors": "导入车队积分榜 CSV",
        "import_button": "应用导入",
        "import_success": "表格导入成功。",
        "import_error": "无法读取 CSV。请检查列名。",
        "import_columns_error": "文件必须包含 Driver 和 Points 或 Team 和 Points 列。",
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
        "season_forecast_desc": "应用将模拟整个赛季的所有比赛，并生成最终积分榜。",
        "simulate_season": "🚀 模拟赛季",
        "season_drivers": "赛季车手积分榜",
        "season_constructors": "赛季车队积分榜",
        "season_winners": "各站冠军",
        "season_done": "赛季模拟完成。",
        "race": "分站",
        "winner": "冠军",
        "sprint_count": "赛季冲刺赛数量：",
        "season_sprints": "赛季冲刺赛",
        "expected_dnf": "预计退赛次数",
        "data_load_error": "无法加载数据。请检查 api.jolpi.ca 的访问。",
        "no_season_drivers": "API 未返回 {season} 赛季车手。显示所有已加载车手。",
        "caption_model": "预测基于简化模型，不考虑罚时和真实车队战术。",
    },
}


def tr(key):
    lang = st.session_state.get("lang", "ru")
    return TRANSLATIONS.get(lang, TRANSLATIONS["ru"]).get(key, key)


DEFAULT_TRACK = {"laps": 50, "base": 90.0, "deg_mult": 1.0, "pit_loss": 21.0}

TRACK_OVERRIDES = {
    "albert_park": {"laps": 58, "base": 80.5, "deg_mult": 1.0, "pit_loss": 20.0},
    "sepang": {"laps": 56, "base": 94.8, "deg_mult": 1.2, "pit_loss": 21.5},
    "bahrain": {"laps": 57, "base": 92.0, "deg_mult": 1.4, "pit_loss": 21.0},
    "jeddah": {"laps": 50, "base": 89.0, "deg_mult": 1.1, "pit_loss": 20.0},
    "shanghai": {"laps": 56, "base": 94.8, "deg_mult": 1.2, "pit_loss": 21.5},
    "suzuka": {"laps": 53, "base": 91.0, "deg_mult": 1.2, "pit_loss": 21.0},
    "miami": {"laps": 57, "base": 90.0, "deg_mult": 1.1, "pit_loss": 20.5},
    "imola": {"laps": 63, "base": 76.0, "deg_mult": 1.0, "pit_loss": 20.0},
    "monaco": {"laps": 78, "base": 73.4, "deg_mult": 0.5, "pit_loss": 19.0},
    "catalunya": {"laps": 66, "base": 78.0, "deg_mult": 1.3, "pit_loss": 20.5},
    "villeneuve": {"laps": 70, "base": 74.0, "deg_mult": 1.0, "pit_loss": 19.5},
    "red_bull_ring": {"laps": 71, "base": 67.0, "deg_mult": 1.0, "pit_loss": 19.0},
    "silverstone": {"laps": 52, "base": 88.2, "deg_mult": 1.3, "pit_loss": 20.5},
    "hungaroring": {"laps": 70, "base": 78.0, "deg_mult": 1.1, "pit_loss": 20.0},
    "spa": {"laps": 44, "base": 106.0, "deg_mult": 1.2, "pit_loss": 21.5},
    "zandvoort": {"laps": 72, "base": 72.0, "deg_mult": 1.1, "pit_loss": 20.0},
    "monza": {"laps": 53, "base": 81.5, "deg_mult": 0.9, "pit_loss": 22.0},
    "baku": {"laps": 51, "base": 104.0, "deg_mult": 0.9, "pit_loss": 20.0},
    "marina_bay": {"laps": 62, "base": 95.0, "deg_mult": 0.9, "pit_loss": 21.0},
    "americas": {"laps": 56, "base": 98.0, "deg_mult": 1.1, "pit_loss": 20.5},
    "rodriguez": {"laps": 71, "base": 79.0, "deg_mult": 1.0, "pit_loss": 20.0},
    "interlagos": {"laps": 71, "base": 72.0, "deg_mult": 1.1, "pit_loss": 20.0},
    "vegas": {"laps": 50, "base": 95.0, "deg_mult": 0.8, "pit_loss": 20.0},
    "lusail": {"laps": 57, "base": 84.0, "deg_mult": 1.3, "pit_loss": 21.0},
    "yas_marina": {"laps": 58, "base": 86.0, "deg_mult": 1.0, "pit_loss": 20.5},
    "madring": {"laps": 57, "base": 92.0, "deg_mult": 1.1, "pit_loss": 21.0},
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
    "McLaren": {"pit_bias": 0, "pit_skill": 0.97},
    "Mercedes": {"pit_bias": 1, "pit_skill": 0.98},
    "Red Bull": {"pit_bias": -1, "pit_skill": 0.97},
    "Ferrari": {"pit_bias": -1, "pit_skill": 0.98},
    "Williams": {"pit_bias": 0, "pit_skill": 1.01},
    "Racing Bulls": {"pit_bias": -1, "pit_skill": 1.00},
    "Aston Martin": {"pit_bias": 2, "pit_skill": 1.02},
    "Haas": {"pit_bias": 1, "pit_skill": 1.01},
    "Audi": {"pit_bias": 0, "pit_skill": 1.00},
    "Cadillac": {"pit_bias": 2, "pit_skill": 1.02},
    "Alpine": {"pit_bias": 0, "pit_skill": 1.01},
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
    "SOFT": {"offset": -0.6, "deg": 0.085, "cliff": 20, "cliff_pen": 0.045},
    "MEDIUM": {"offset": 0.0, "deg": 0.050, "cliff": 30, "cliff_pen": 0.025},
    "HARD": {"offset": 0.6, "deg": 0.028, "cliff": 45, "cliff_pen": 0.015},
    "INTERMEDIATE": {"offset": 2.0, "deg": 0.060, "cliff": 30, "cliff_pen": 0.020},
    "WET": {"offset": 3.5, "deg": 0.045, "cliff": 35, "cliff_pen": 0.015},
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

POINTS_SYSTEM = {1: 25, 2: 18, 3: 15, 4: 12, 5: 10, 6: 8, 7: 6, 8: 4, 9: 2, 10: 1}
SPRINT_POINTS = {1: 8, 2: 7, 3: 6, 4: 5, 5: 4, 6: 3, 7: 2, 8: 1}
TEAM_RELIABILITY = {
    "McLaren": 0.85,
    "Mercedes": 0.85,
    "Red Bull": 0.90,
    "Ferrari": 0.95,
    "Williams": 1.05,
    "Racing Bulls": 1.00,
    "Aston Martin": 1.15,
    "Haas": 1.05,
    "Audi": 1.10,
    "Cadillac": 1.25,
    "Alpine": 1.15,
}


def get_chart_template():
    return "plotly_white" if st.session_state.get("theme") == "light" else "plotly_dark"


def inject_css():
    if st.session_state.get("theme") == "light":
        palette = {
            "bg": "linear-gradient(180deg, #f7f8fb 0%, #eef1f6 100%)",
            "text": "#15171c",
            "muted": "#5b6170",
            "sidebar": "#ffffff",
            "border": "rgba(0, 0, 0, 0.08)",
            "card": "rgba(255, 255, 255, 0.82)",
            "card_border": "rgba(0, 0, 0, 0.08)",
            "metric": "#111318",
            "hero_border": "rgba(0, 0, 0, 0.08)",
            "team": "#6b7280",
            "strategy": "#4b5563",
            "time": "#111318",
            "gap": "#374151",
        }
    else:
        palette = {
            "bg": "radial-gradient(circle at 15% 0%, rgba(225, 6, 0, 0.18), transparent 28%), radial-gradient(circle at 85% 10%, rgba(0, 120, 255, 0.10), transparent 26%), linear-gradient(180deg, #08090d 0%, #0d0f14 45%, #08090d 100%)",
            "text": "#f5f5f5",
            "muted": "#b8bcc7",
            "sidebar": "linear-gradient(180deg, #101218 0%, #0b0c10 100%)",
            "border": "rgba(255, 255, 255, 0.08)",
            "card": "rgba(255, 255, 255, 0.045)",
            "card_border": "rgba(255, 255, 255, 0.09)",
            "metric": "#ffffff",
            "hero_border": "rgba(255, 255, 255, 0.10)",
            "team": "#8f95a3",
            "strategy": "#aeb3bf",
            "time": "#ffffff",
            "gap": "#d7dae1",
        }

    css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp { background: __BG__; color: __TEXT__; }
    section[data-testid="stSidebar"] { background: __SIDEBAR__; border-right: 1px solid __BORDER__; }
    .block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1280px; }
    .hero { padding: 2.2rem 2.4rem; margin-bottom: 1.6rem; border-radius: 24px; background: __CARD__; border: 1px solid __HERO_BORDER__; box-shadow: 0 24px 70px rgba(0,0,0,0.12); }
    .hero-kicker { font-size: 0.78rem; font-weight: 700; letter-spacing: 0.18em; text-transform: uppercase; color: #ff4b45; margin-bottom: 0.7rem; }
    .hero h1 { margin: 0; font-size: clamp(2rem, 4vw, 3.2rem); font-weight: 800; letter-spacing: -0.04em; color: __TEXT__; }
    .hero p { margin: 0.8rem 0 0 0; max-width: 760px; color: __MUTED__; line-height: 1.6; }
    div[data-testid="stMetric"] { background: __CARD__; border: 1px solid __CARD_BORDER__; border-radius: 18px; padding: 1rem 1.1rem; box-shadow: 0 12px 35px rgba(0,0,0,0.08); }
    div[data-testid="stMetricValue"] { color: __METRIC__; font-weight: 800; }
    .podium-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1rem; margin: 1.2rem 0 1.6rem 0; }
    .podium-card { display: flex; flex-direction: column; min-height: 210px; padding: 1.35rem 1.25rem; border-radius: 20px; background: __CARD__; border: 1px solid __CARD_BORDER__; box-shadow: 0 18px 45px rgba(0,0,0,0.10); }
    .podium-card.winner { background: linear-gradient(145deg, rgba(225,6,0,0.18), rgba(225,6,0,0.02) 62%), __CARD__; border-color: rgba(225,6,0,0.45); }
    .podium-top { display: flex; justify-content: space-between; gap: 0.6rem; margin-bottom: 0.8rem; }
    .podium-position { padding: 0.3rem 0.6rem; border-radius: 999px; background: rgba(225,6,0,0.12); border: 1px solid rgba(225,6,0,0.24); font-size: 0.75rem; font-weight: 800; color: #d94a44; }
    .podium-team { font-size: 0.73rem; font-weight: 700; color: __TEAM__; text-align: right; }
    .podium-name { font-size: 1.08rem; font-weight: 800; color: __TEXT__; margin-bottom: 0.45rem; }
    .podium-strategy { font-size: 0.82rem; color: __STRATEGY__; margin-bottom: 1rem; }
    .podium-bottom { display: flex; justify-content: space-between; align-items: flex-end; gap: 0.7rem; margin-top: auto; }
    .podium-time { font-size: 1.8rem; font-weight: 800; color: __TIME__; }
    .podium-time span { font-size: 0.78rem; color: __MUTED__; }
    .podium-gap { font-size: 0.8rem; font-weight: 800; color: __GAP__; }
    .f1-logo { display: flex; align-items: center; justify-content: center; width: 54px; height: 38px; margin-top: 2px; border-radius: 10px; background: linear-gradient(135deg, #e10600, #8f0300); color: #ffffff; font-family: 'Inter', sans-serif; font-size: 1.15rem; font-weight: 900; font-style: italic; letter-spacing: -0.06em; box-shadow: 0 8px 22px rgba(225,6,0,0.28); border: 1px solid rgba(255,255,255,0.18); user-select: none; }
    .f1-logo span { transform: skewX(-8deg); }
    @media (max-width: 1024px) { .podium-grid { grid-template-columns: repeat(2, minmax(0,1fr)); } .podium-card.winner { grid-column: 1 / -1; } }
    @media (max-width: 640px) { .podium-grid { grid-template-columns: 1fr; } .podium-card, .podium-card.winner { grid-column: auto; min-height: auto; padding: 1.1rem 1rem; } }
    </style>
    """

    css = (
        css.replace("__BG__", palette["bg"])
        .replace("__TEXT__", palette["text"])
        .replace("__MUTED__", palette["muted"])
        .replace("__SIDEBAR__", palette["sidebar"])
        .replace("__BORDER__", palette["border"])
        .replace("__CARD__", palette["card"])
        .replace("__CARD_BORDER__", palette["card_border"])
        .replace("__METRIC__", palette["metric"])
        .replace("__HERO_BORDER__", palette["hero_border"])
        .replace("__TEAM__", palette["team"])
        .replace("__STRATEGY__", palette["strategy"])
        .replace("__TIME__", palette["time"])
        .replace("__GAP__", palette["gap"])
    )

    st.markdown(css, unsafe_allow_html=True)


def render_logo():
    logo_html = """
    <div class="f1-logo"><span>F1</span></div>
    """
    st.markdown(textwrap.dedent(logo_html), unsafe_allow_html=True)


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
            tracks[circuit["circuitId"]] = f"{circuit['circuitName']} ({location['locality']}, {location['country']})"
    except Exception:
        pass

    try:
        response = requests.get(f"{API_BASE}/drivers.json?limit=1000", timeout=20)
        response.raise_for_status()
        payload = response.json()
        for driver in payload["MRData"]["DriverTable"]["Drivers"]:
            code = driver.get("code", driver["familyName"][:3].upper())
            drivers[driver["driverId"]] = f"{driver['givenName']} {driver['familyName']} ({code})"
    except Exception:
        pass

    return tracks, drivers, {}


@st.cache_data(ttl=86400, show_spinner=False)
def load_season_drivers(year):
    try:
        response = requests.get(f"{API_BASE}/{year}/drivers.json?limit=100", timeout=20)
        response.raise_for_status()
        payload = response.json()
        season_drivers = {}
        for driver in payload["MRData"]["DriverTable"]["Drivers"]:
            driver_id = driver["driverId"]
            code = driver.get("code", driver["familyName"][:3].upper())
            display_name = f"{driver['givenName']} {driver['familyName']} ({code})"
            season_drivers[display_name] = DRIVER_BONUS_OVERRIDES.get(driver_id, 0.0)
        return dict(sorted(season_drivers.items()))
    except Exception:
        return {}


@st.cache_data(ttl=86400, show_spinner=False)
def load_season_circuits(year):
    try:
        response = requests.get(f"{API_BASE}/{year}/races.json?limit=100", timeout=20)
        response.raise_for_status()
        payload = response.json()
        return [race["Circuit"]["circuitId"] for race in payload["MRData"]["RaceTable"]["Races"]]
    except Exception:
        return []


@st.cache_data(ttl=86400, show_spinner=False)
def load_season_driver_teams(year):
    try:
        response = requests.get(f"{API_BASE}/{year}/driverStandings.json?limit=100", timeout=20)
        response.raise_for_status()
        payload = response.json()
        standings = payload["MRData"]["StandingsTable"]["StandingsLists"]
        if not standings:
            return {}
        teams = {}
        for standing in standings[0]["DriverStandings"]:
            driver = standing["Driver"]
            code = driver.get("code", driver["familyName"][:3].upper())
            display_name = f"{driver['givenName']} {driver['familyName']} ({code})"
            constructors = standing.get("Constructors", [])
            if constructors:
                teams[display_name] = constructors[-1]["name"]
        return teams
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
        quali_time = track["base"] + weather["base_delta"] + driver_bonus + soft["offset"] - 0.4
        rows.append({"Driver": driver_name, "Team": team_name or "—", "QualiTime": round(quali_time, 3)})

    rows.sort(key=lambda item: item["QualiTime"])
    leader_time = rows[0]["QualiTime"]

    for position, row in enumerate(rows, start=1):
        row["Pos"] = position
        row["Gap"] = round(row["QualiTime"] - leader_time, 3)

    return rows


def make_stints(compounds, pit_laps, total_laps):
    points = [0] + list(pit_laps) + [total_laps]
    lengths = [points[index + 1] - points[index] for index in range(len(points) - 1)]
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

            lap_time = track["base"] + weather["base_delta"] + driver_bonus + spec["offset"] + fuel_effect + wear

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
        sc_lap = int(rng.integers(10, total_laps - 5)) if rng.random() < effective_sc_prob else None
        dnf_lap = int(rng.integers(1, total_laps)) if rng.random() < dnf_prob else None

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

        times.append(np.nan if dnf_lap is not None else sum(lap_times))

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
            pit_options = [(pit,) for pit in range(max(8, center - 12), min(total_laps - 7, center + 13), 4)]
        else:
            center1 = total_laps // 3 + pit_bias
            center2 = 2 * total_laps // 3 + pit_bias
            pit_options = []
            for pit1 in range(max(8, center1 - 8), min(total_laps - 20, center1 + 9), 6):
                for pit2 in range(max(pit1 + 8, center2 - 8), min(total_laps - 7, center2 + 9), 6):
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
        sorted_drivers = [(name, drivers[name]) for name in grid_order if name in drivers]
    else:
        sorted_drivers = sorted(drivers.items(), key=lambda item: item[1])

    predictions = []

    for grid_position, (driver_name, driver_bonus) in enumerate(sorted_drivers, start=1):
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

        predictions.append({
            "driver": driver_name,
            "team": team_name or "—",
            "grid": grid_position,
            "bonus": driver_bonus,
            "tyre_mgmt": driver_profile["tyre_mgmt"],
            "pit_skill": team_profile["pit_skill"],
            **best,
        })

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


def build_track_shape(track_name, points=220):
    seed = sum(ord(char) for char in track_name)
    rng = np.random.default_rng(seed)
    theta = np.linspace(0, 2 * np.pi, points)
    radius = 1.0 + 0.16 * np.sin(3 * theta + seed % 7) + 0.10 * np.cos(5 * theta + seed % 5) + 0.05 * np.sin(7 * theta + rng.uniform(0, 2 * np.pi))
    return radius * np.cos(theta), radius * np.sin(theta) * 0.68


def render_track_map(track_name, total_laps, result_1, result_2, driver_1_name, driver_2_name):
    x, y = build_track_shape(track_name)
    points = len(x)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=y, mode="lines", line=dict(color="rgba(255,255,255,0.45)", width=6), name=tr("track_map"), hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=[x[0]], y=[y[0]], mode="markers", marker=dict(size=16, color="#ff4b45", line=dict(width=2, color="#ffffff")), name=driver_1_name))
    fig.add_trace(go.Scatter(x=[x[0]], y=[y[0]], mode="markers", marker=dict(size=16, color="#4da3ff", line=dict(width=2, color="#ffffff")), name=driver_2_name))
    fig.add_trace(go.Scatter(x=[x[0]], y=[y[0]], mode="markers", marker=dict(size=18, color="#ffffff", symbol="square"), name=tr("start_finish"), hoverinfo="skip"))

    frames = []
    for lap in range(1, total_laps + 1):
        progress = lap / total_laps
        index_1 = int(progress * (points - 1))
        index_2 = int(min(points - 1, max(0, progress * (points - 1) + 4 * (result_1["total_time"] - result_2["total_time"]) / max(1, result_1["total_time"]))))

        frames.append(go.Frame(
            data=[
                go.Scatter(x=[x[index_1]], y=[y[index_1]], mode="markers", marker=dict(size=16, color="#ff4b45", line=dict(width=2, color="#ffffff"))),
                go.Scatter(x=[x[index_2]], y=[y[index_2]], mode="markers", marker=dict(size=16, color="#4da3ff", line=dict(width=2, color="#ffffff"))),
            ],
            traces=[1, 2],
            name=str(lap),
        ))

    fig.frames = frames

    fig.update_layout(
        template=get_chart_template(),
        title=f"{tr('track_map')}: {track_name.split(' (')[0]}",
        xaxis=dict(visible=False),
        yaxis=dict(visible=False, scaleanchor="x", scaleratio=1),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=560,
        margin=dict(l=20, r=20, t=60, b=20),
        updatemenus=[dict(type="buttons", showactive=False, buttons=[dict(label=tr("play_race"), method="animate", args=[None, dict(frame=dict(duration=90, redraw=True), transition=dict(duration=0), fromcurrent=True)])])],
    )

    st.plotly_chart(fig, use_container_width=True)
    st.caption("Схема трассы стилизованная.")


def render_strategy_timeline(stints_by_driver, total_laps, title):
    colors = {"SOFT": "#ff4b45", "MEDIUM": "#ffd166", "HARD": "#e8e8e8", "INTERMEDIATE": "#2ecc71", "WET": "#3498db"}
    fig = go.Figure()
    seen_compounds = set()

    for driver_name, stints in stints_by_driver.items():
        current_lap = 1
        for compound, stint_length in stints:
            end_lap = current_lap + stint_length - 1
            show_legend = compound not in seen_compounds
            seen_compounds.add(compound)

            fig.add_trace(go.Bar(
                y=[driver_name],
                x=[stint_length],
                base=[current_lap - 1],
                orientation="h",
                marker_color=colors.get(compound, "#999999"),
                name=compound,
                showlegend=show_legend,
                text=compound,
                textposition="inside",
                hovertemplate=f"{driver_name}<br>{compound}: {current_lap}–{end_lap}<extra></extra>",
            ))
            current_lap = end_lap + 1

    fig.update_layout(
        template=get_chart_template(),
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


def render_comparison(track, drivers, tyre_specs_by_weather, weather_name, weather_change, sc_prob, traffic_penalty, dnf_prob, track_name):
    total_laps = track["laps"]
    compounds = list(TYRE_BASE.keys())

    stop_count = st.sidebar.radio(tr("pit_stops_count"), [1, 2], horizontal=True)

    st.sidebar.header(tr("driver1"))
    driver_1_name = st.sidebar.selectbox(tr("first_driver"), list(drivers.keys()), index=0, key="driver_1")
    start_1 = st.sidebar.slider(tr("start_pos_1"), 1, 20, 1, key="start_1")
    tyre_1a = st.sidebar.selectbox(tr("tyre_seg1_p1"), compounds, index=compounds.index("MEDIUM"), key="tyre_1a")
    tyre_1b = st.sidebar.selectbox(tr("tyre_seg2_p1"), compounds, index=compounds.index("HARD"), key="tyre_1b")
    pit_1a = st.sidebar.slider(tr("pit1_p1"), 5, total_laps - 10, total_laps // 2, key="pit_1a")

    if stop_count == 2:
        tyre_1c = st.sidebar.selectbox(tr("tyre_seg3_p1"), compounds, index=compounds.index("SOFT"), key="tyre_1c")
        pit_1b = st.sidebar.slider(tr("pit2_p1"), pit_1a + 5, total_laps - 5, min(total_laps - 5, pit_1a + 15), key="pit_1b")
        stints_1 = make_stints((tyre_1a, tyre_1b, tyre_1c), (pit_1a, pit_1b), total_laps)
    else:
        stints_1 = make_stints((tyre_1a, tyre_1b), (pit_1a,), total_laps)

    st.sidebar.header(tr("driver2"))
    driver_2_name = st.sidebar.selectbox(tr("second_driver"), list(drivers.keys()), index=1 if len(drivers) > 1 else 0, key="driver_2")
    start_2 = st.sidebar.slider(tr("start_pos_2"), 1, 20, 2, key="start_2")
    tyre_2a = st.sidebar.selectbox(tr("tyre_seg1_p2"), compounds, index=compounds.index("SOFT"), key="tyre_2a")
    tyre_2b = st.sidebar.selectbox(tr("tyre_seg2_p2"), compounds, index=compounds.index("MEDIUM"), key="tyre_2b")
    pit_2a = st.sidebar.slider(tr("pit1_p2"), 5, total_laps - 10, max(5, total_laps // 2 + 5), key="pit_2a")

    if stop_count == 2:
        tyre_2c = st.sidebar.selectbox(tr("tyre_seg3_p2"), compounds, index=compounds.index("HARD"), key="tyre_2c")
        pit_2b = st.sidebar.slider(tr("pit2_p2"), pit_2a + 5, total_laps - 5, min(total_laps - 5, pit_2a + 15), key="pit_2b")
        stints_2 = make_stints((tyre_2a, tyre_2b, tyre_2c), (pit_2a, pit_2b), total_laps)
    else:
        stints_2 = make_stints((tyre_2a, tyre_2b), (pit_2a,), total_laps)

    result_1 = evaluate_strategy(track, drivers[driver_1_name], tyre_specs_by_weather, stints_1, weather_name, sc_prob, weather_change, start_1, traffic_penalty, dnf_prob)
    result_2 = evaluate_strategy(track, drivers[driver_2_name], tyre_specs_by_weather, stints_2, weather_name, sc_prob, weather_change, start_2, traffic_penalty, dnf_prob)

    delta = result_1["total_time"] - result_2["total_time"]
    winner = driver_1_name if delta < 0 else driver_2_name

    st.subheader(tr("comparison_result"))

    col1, col2, col3 = st.columns(3)
    col1.metric(driver_1_name, f"{result_1['total_time']:.2f} sec", f"{delta:+.2f} sec", delta_color="inverse")
    col2.metric(driver_2_name, f"{result_2['total_time']:.2f} sec", f"{-delta:+.2f} sec", delta_color="inverse")
    col3.metric(tr("faster_sim"), winner.split(" (")[0], f"{abs(delta):.2f} sec")

    comparison_df = pd.DataFrame([
        {"Driver": driver_1_name, "Grid": start_1, "Strategy": " → ".join(c for c, _ in stints_1), "PitStops": ", ".join(map(str, (pit_1a, pit_1b))) if stop_count == 2 else str(pit_1a), "RaceTime": round(result_1["total_time"], 2), "MonteCarlo": round(result_1["mc_mean"], 2)},
        {"Driver": driver_2_name, "Grid": start_2, "Strategy": " → ".join(c for c, _ in stints_2), "PitStops": ", ".join(map(str, (pit_2a, pit_2b))) if stop_count == 2 else str(pit_2a), "RaceTime": round(result_2["total_time"], 2), "MonteCarlo": round(result_2["mc_mean"], 2)},
    ])

    display_df = comparison_df.rename(columns={"Driver": tr("driver"), "Grid": tr("start_position"), "Strategy": tr("strategy"), "PitStops": tr("pit_stops"), "RaceTime": tr("race_time_sec"), "MonteCarlo": tr("monte_carlo_sec")})
    st.dataframe(display_df, use_container_width=True, hide_index=True)
    st.download_button(tr("download_comparison"), comparison_df.to_csv(index=False).encode("utf-8-sig"), file_name="f1_comparison.csv", mime="text/csv")

    st.subheader(tr("lap_pace"))
    lap_numbers = list(range(1, total_laps + 1))
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=lap_numbers, y=result_1["laps"], mode="lines", name=driver_1_name, line=dict(width=3)))
    fig.add_trace(go.Scatter(x=lap_numbers, y=result_2["laps"], mode="lines", name=driver_2_name, line=dict(width=3)))

    for pit in [p for p in (pit_1a, pit_1b if stop_count == 2 else None) if p]:
        fig.add_vline(x=pit, line_dash="dash", line_color="#ff4b45")
    for pit in [p for p in (pit_2a, pit_2b if stop_count == 2 else None) if p]:
        fig.add_vline(x=pit, line_dash="dot", line_color="#4da3ff")

    fig.update_layout(template=get_chart_template(), title=tr("lap_pace"), xaxis_title=tr("lap"), yaxis_title=tr("lap_time_sec"), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", hovermode="x unified", height=520)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader(tr("track_map"))
    render_track_map(track_name, total_laps, result_1, result_2, driver_1_name, driver_2_name)

    st.subheader(tr("strategy_timeline"))
    render_strategy_timeline({driver_1_name: stints_1, driver_2_name: stints_2}, total_laps, tr("tyres_and_stops"))

    st.subheader(tr("gap_evolution"))
    cumulative_1 = np.cumsum(result_1["laps"])
    cumulative_2 = np.cumsum(result_2["laps"])
    gap = cumulative_1 - cumulative_2

    gap_fig = go.Figure()
    gap_fig.add_trace(go.Scatter(x=lap_numbers, y=gap, mode="lines", name=tr("gap_sec"), line=dict(width=3, color="#ff4b45"), fill="tozeroy", fillcolor="rgba(255,75,69,0.16)"))
    gap_fig.add_hline(y=0, line_dash="dash", line_color="rgba(255,255,255,0.35)")
    gap_fig.update_layout(template=get_chart_template(), title=tr("cumulative_gap_title"), xaxis_title=tr("lap"), yaxis_title=tr("gap_sec"), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", hovermode="x unified", height=420)
    st.plotly_chart(gap_fig, use_container_width=True)
    st.caption(tr("gap_caption"))

    st.subheader(tr("race_time_spread"))
    mc_fig = go.Figure()
    mc_fig.add_trace(go.Histogram(x=result_1["mc_times"][np.isfinite(result_1["mc_times"])], name=driver_1_name, opacity=0.65, marker_color="#ff4b45", nbinsx=30))
    mc_fig.add_trace(go.Histogram(x=result_2["mc_times"][np.isfinite(result_2["mc_times"])], name=driver_2_name, opacity=0.65, marker_color="#4da3ff", nbinsx=30))
    mc_fig.update_layout(template=get_chart_template(), title=tr("distribution_title"), xaxis_title=tr("race_time_sec_x"), yaxis_title=tr("runs_count"), barmode="overlay", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=420)
    st.plotly_chart(mc_fig, use_container_width=True)


def render_winner_predictor(track, drivers, tyre_specs_by_weather, weather_name, weather_change, sc_prob, traffic_penalty, dnf_prob, track_name, season):
    st.subheader(tr("winner_forecast"))

    include_reserves = st.checkbox(tr("include_reserves"), value=False)
    qualifying_drivers = {driver_name: bonus for driver_name, bonus in drivers.items() if include_reserves or get_strategy_profile(driver_name)[2]}
    if not qualifying_drivers:
        qualifying_drivers = drivers

    qualifying = predict_qualifying(track, qualifying_drivers, weather_name)

    st.subheader(tr("qualifying_forecast"))
    quali_df = pd.DataFrame(qualifying)
    quali_display = quali_df.rename(columns={"Pos": tr("pos"), "Driver": tr("driver"), "Team": tr("team"), "QualiTime": tr("quali_time_sec"), "Gap": tr("gap_sec")})
    st.dataframe(quali_display, use_container_width=True, hide_index=True)
    st.download_button(tr("download_quali"), quali_df.to_csv(index=False).encode("utf-8-sig"), file_name="f1_qualifying.csv", mime="text/csv")

    quali_top = quali_df.head(10).iloc[::-1]
    quali_fig = go.Figure(go.Bar(x=quali_top["Gap"], y=quali_top["Driver"], orientation="h", marker=dict(color=quali_top["Gap"], colorscale=[[0.0, "#ff4b45"], [1.0, "#5a0a08"]]), text=[tr("pole") if gap == 0 else f"+{gap:.3f} sec" for gap in quali_top["Gap"]], textposition="outside"))
    quali_fig.update_layout(template=get_chart_template(), title=tr("quali_gap_title"), xaxis_title=tr("gap_sec"), yaxis_title="", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=460, showlegend=False)
    st.plotly_chart(quali_fig, use_container_width=True)

    grid_order = quali_df["Driver"].tolist()

    with st.spinner("..."):
        predictions = predict_winner(track, qualifying_drivers, tyre_specs_by_weather, weather_name, weather_change, sc_prob, traffic_penalty, grid_order=grid_order, dnf_prob=dnf_prob)

    winner = predictions[0]

    col1, col2, col3 = st.columns(3)
    col1.metric(tr("winner_forecast"), winner["driver"].split(" (")[0], f"P{winner['grid']}")
    col2.metric(tr("best_strategy"), " → ".join(winner["compounds"]), f"{tr('pit')}: {', '.join(map(str, winner['pit_laps']))}")
    col3.metric(tr("race_time"), f"{winner['total_time']:.2f} sec")

    top_n = min(10, len(predictions))
    leader_time = predictions[0]["total_time"]
    rows = []

    for position, item in enumerate(predictions[:top_n], start=1):
        points = POINTS_SYSTEM.get(position, 0)
        rows.append({
            "Pos": position,
            "Driver": item["driver"],
            "Team": item.get("team", "—"),
            "Grid": item["grid"],
            "Strategy": " → ".join(item["compounds"]),
            "PitStops": ", ".join(map(str, item["pit_laps"])),
            "Time": round(item["total_time"], 2),
            "Gap": round(item["total_time"] - leader_time, 2),
            "Points": points,
            "ExpectedPoints": round(points * (1 - dnf_prob), 1),
            "MonteCarlo": round(item["mc_mean"], 2) if item["mc_mean"] is not None else "—",
        })

    pred_df = pd.DataFrame(rows)
    pred_display = pred_df.rename(columns={"Pos": tr("pos"), "Driver": tr("driver"), "Team": tr("team"), "Grid": tr("start_position"), "Strategy": tr("strategy"), "PitStops": tr("pit_stops"), "Time": tr("race_time_sec"), "Gap": tr("gap_sec"), "Points": tr("points"), "ExpectedPoints": tr("expected_points"), "MonteCarlo": tr("monte_carlo_sec")})
    st.dataframe(pred_display, use_container_width=True, hide_index=True)
    st.download_button(tr("download_prediction"), pred_df.to_csv(index=False).encode("utf-8-sig"), file_name="f1_prediction.csv", mime="text/csv")

    names = [item["driver"].split(" (")[0] for item in predictions[:top_n]]
    gaps = [item["total_time"] - leader_time for item in predictions[:top_n]]
    fig = go.Figure(go.Bar(x=gaps[::-1], y=names[::-1], orientation="h", marker=dict(color=gaps[::-1], colorscale=[[0.0, "#ff4b45"], [1.0, "#5a0a08"]]), text=[f"+{gap:.2f} sec" for gap in gaps[::-1]], textposition="outside"))
    fig.update_layout(template=get_chart_template(), title=tr("race_time_spread"), xaxis_title=tr("gap_sec"), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=520, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader(tr("championship"))
    championship_key = f"championship_{season}"
    constructors_key = f"constructors_{season}"

    if championship_key not in st.session_state:
        st.session_state[championship_key] = {}
    if constructors_key not in st.session_state:
        st.session_state[constructors_key] = {}

    championship = st.session_state[championship_key]
    constructors = st.session_state[constructors_key]

    col_add, col_reset = st.columns(2)

    with col_add:
        add_result = st.button(tr("add_result"), key=f"add_points_{season}")
    with col_reset:
        reset_championship = st.button(tr("reset_champ"), key=f"reset_champ_{season}")

    if add_result:
        for _, row in pred_df.iterrows():
            driver_name = row["Driver"]
            team_name = row["Team"]
            points = int(row["Points"])
            championship[driver_name] = championship.get(driver_name, 0) + points
            if team_name and team_name != "—":
                constructors[team_name] = constructors.get(team_name, 0) + points

        st.session_state[championship_key] = championship
        st.session_state[constructors_key] = constructors
        st.success(tr("result_added"))

    if reset_championship:
        st.session_state[championship_key] = {}
        st.session_state[constructors_key] = {}
        championship = {}
        constructors = {}
        st.success(tr("champ_reset"))

    championship_df = None
    constructors_df = None

    if championship:
        championship_rows = [{"Driver": driver_name, "Points": points} for driver_name, points in championship.items()]
        championship_df = pd.DataFrame(championship_rows).sort_values("Points", ascending=False).reset_index(drop=True)
        championship_df.insert(0, "Pos", range(1, len(championship_df) + 1))
        champ_display = championship_df.rename(columns={"Pos": tr("pos"), "Driver": tr("driver"), "Points": tr("points")})
        st.dataframe(champ_display, use_container_width=True, hide_index=True)

        champ_fig = go.Figure(go.Bar(x=championship_df["Points"], y=championship_df["Driver"], orientation="h", marker_color="#ff4b45", text=championship_df["Points"], textposition="outside"))
        champ_fig.update_layout(template=get_chart_template(), title=f"{tr('champ_title')} {season}", xaxis_title=tr("points_x"), yaxis_title="", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=420, showlegend=False)
        st.plotly_chart(champ_fig, use_container_width=True)
    else:
        st.info(tr("champ_empty"))

    st.subheader(tr("constructors_championship"))

    if constructors:
        constructors_rows = [{"Team": team_name, "Points": points} for team_name, points in constructors.items()]
        constructors_df = pd.DataFrame(constructors_rows).sort_values("Points", ascending=False).reset_index(drop=True)
        constructors_df.insert(0, "Pos", range(1, len(constructors_df) + 1))
        constructors_display = constructors_df.rename(columns={"Pos": tr("pos"), "Team": tr("team"), "Points": tr("points")})
        st.dataframe(constructors_display, use_container_width=True, hide_index=True)

        constructors_fig = go.Figure(go.Bar(x=constructors_df["Points"], y=constructors_df["Team"], orientation="h", marker_color="#4da3ff", text=constructors_df["Points"], textposition="outside"))
        constructors_fig.update_layout(template=get_chart_template(), title=f"{tr('constructors_championship')} — {season}", xaxis_title=tr("points_x"), yaxis_title="", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=420, showlegend=False)
        st.plotly_chart(constructors_fig, use_container_width=True)
    else:
        st.info(tr("constructors_empty"))

    st.subheader(tr("import_export"))
    col_export_1, col_export_2 = st.columns(2)

    with col_export_1:
        if championship:
            st.download_button(tr("export_drivers"), championship_df.to_csv(index=False).encode("utf-8-sig"), file_name=f"f1_drivers_{season}.csv", mime="text/csv")

    with col_export_2:
        if constructors:
            st.download_button(tr("export_constructors"), constructors_df.to_csv(index=False).encode("utf-8-sig"), file_name=f"f1_constructors_{season}.csv", mime="text/csv")

    st.subheader(tr("import_championship"))

    uploaded_drivers = st.file_uploader(tr("import_drivers"), type=["csv"], key=f"import_drivers_{season}")

    if uploaded_drivers is not None:
        try:
            imported_drivers_df = pd.read_csv(uploaded_drivers)
            if {"Driver", "Points"}.issubset(imported_drivers_df.columns):
                if st.button(tr("import_button"), key=f"apply_drivers_{season}"):
                    st.session_state[championship_key] = {str(row["Driver"]): int(row["Points"]) for _, row in imported_drivers_df.iterrows()}
                    st.success(tr("import_success"))
                    st.rerun()
            else:
                st.error(tr("import_columns_error"))
        except Exception:
            st.error(tr("import_error"))

    uploaded_constructors = st.file_uploader(tr("import_constructors"), type=["csv"], key=f"import_constructors_{season}")

    if uploaded_constructors is not None:
        try:
            imported_constructors_df = pd.read_csv(uploaded_constructors)
            if {"Team", "Points"}.issubset(imported_constructors_df.columns):
                if st.button(tr("import_button"), key=f"apply_constructors_{season}"):
                    st.session_state[constructors_key] = {str(row["Team"]): int(row["Points"]) for _, row in imported_constructors_df.iterrows()}
                    st.success(tr("import_success"))
                    st.rerun()
            else:
                st.error(tr("import_columns_error"))
        except Exception:
            st.error(tr("import_error"))

    st.caption(tr("caption_model"))


def simulate_full_season(tracks, drivers, weather_name, sc_prob, traffic_penalty, dnf_prob, sprint_count=0):
    driver_points = {driver_name: 0.0 for driver_name in drivers}
    team_points = {}
    race_winners = []
    sprint_winners = []

    track_names = list(tracks.keys())
    sprint_tracks = set()

    if sprint_count > 0 and track_names:
        step = max(1, len(track_names) // sprint_count)
        sprint_tracks = set(track_names[::step][:sprint_count])

    total_races = len(tracks)
    progress = st.progress(0)
    status = st.empty()

    for index, (track_name, track) in enumerate(tracks.items(), start=1):
        status.info(f"{index}/{total_races}: {track_name}")
        tyre_specs = get_all_tyre_specs(track)
        qualifying = predict_qualifying(track, drivers, weather_name)
        grid_order = [row["Driver"] for row in qualifying]

        predictions = predict_winner(track, drivers, tyre_specs, weather_name, None, sc_prob, traffic_penalty, grid_order=grid_order, mc_top_n=0, dnf_prob=dnf_prob)

        for position, item in enumerate(predictions[:10], start=1):
            team_name = item.get("team", "—")
            reliability = TEAM_RELIABILITY.get(team_name, 1.0)
            effective_dnf = min(0.8, dnf_prob * reliability)
            points = POINTS_SYSTEM.get(position, 0) * (1 - effective_dnf)
            driver_points[item["driver"]] += points
            if team_name and team_name != "—":
                team_points[team_name] = team_points.get(team_name, 0.0) + points

        race_winners.append({"Race": track_name, "Winner": predictions[0]["driver"]})

        if track_name in sprint_tracks:
            sprint_laps = max(10, track["laps"] // 3)
            sprint_track = track.copy()
            sprint_track["laps"] = sprint_laps
            sprint_stints = [("SOFT", sprint_laps)]
            sprint_results = []

            for driver_name, driver_bonus in drivers.items():
                grid_position = grid_order.index(driver_name) + 1 if driver_name in grid_order else len(grid_order)
                sprint_laps_times = simulate_stints(sprint_track, driver_bonus, tyre_specs, sprint_stints, weather_name, None, start_position=grid_position, traffic_penalty=traffic_penalty)
                sprint_results.append({"Driver": driver_name, "Time": sum(sprint_laps_times)})

            sprint_results.sort(key=lambda item: item["Time"])

            for position, item in enumerate(sprint_results[:8], start=1):
                driver_name = item["Driver"]
                _, _, team_name = get_strategy_profile(driver_name)
                reliability = TEAM_RELIABILITY.get(team_name, 1.0)
                effective_dnf = min(0.8, dnf_prob * reliability)
                points = SPRINT_POINTS.get(position, 0) * (1 - effective_dnf)
                driver_points[driver_name] = driver_points.get(driver_name, 0.0) + points
                if team_name:
                    team_points[team_name] = team_points.get(team_name, 0.0) + points

            sprint_winners.append({"Race": track_name, "Winner": sprint_results[0]["Driver"]})

        progress.progress(index / total_races)

    progress.empty()
    status.empty()
    return driver_points, team_points, race_winners, sprint_winners


def render_season_forecast(tracks, drivers, weather_name, sc_prob, traffic_penalty, dnf_prob, season):
    st.subheader(tr("season_forecast"))
    st.write(tr("season_forecast_desc"))

    forecast_key = f"season_forecast_{season}"
    sprint_count = st.slider(tr("sprint_count"), 0, 6, 3, key=f"sprint_count_{season}")

    if st.button(tr("simulate_season"), key=f"simulate_season_{season}"):
        with st.spinner("..."):
            driver_points, team_points, race_winners, sprint_winners = simulate_full_season(tracks, drivers, weather_name, sc_prob, traffic_penalty, dnf_prob, sprint_count)

        st.session_state[forecast_key] = {
            "driver_points": driver_points,
            "team_points": team_points,
            "race_winners": race_winners,
            "sprint_winners": sprint_winners,
        }
        st.success(tr("season_done"))

    forecast = st.session_state.get(forecast_key)
    if not forecast:
        return

    driver_points = forecast["driver_points"]
    team_points = forecast["team_points"]
    race_winners = forecast["race_winners"]
    sprint_winners = forecast.get("sprint_winners", [])

    st.subheader(tr("season_drivers"))

    drivers_df = pd.DataFrame([
        {
            "Driver": driver_name,
            "Points": round(points, 1),
            "ExpectedDNF": round(len(tracks) * min(0.8, dnf_prob * TEAM_RELIABILITY.get(get_strategy_profile(driver_name)[2], 1.0)), 1),
        }
        for driver_name, points in driver_points.items()
    ])

    drivers_df = drivers_df.sort_values("Points", ascending=False).reset_index(drop=True)
    drivers_df.insert(0, "Pos", range(1, len(drivers_df) + 1))
    drivers_display = drivers_df.rename(columns={"Pos": tr("pos"), "Driver": tr("driver"), "Points": tr("points"), "ExpectedDNF": tr("expected_dnf")})
    st.dataframe(drivers_display, use_container_width=True, hide_index=True)

    drivers_fig = go.Figure(go.Bar(x=drivers_df["Points"].head(15), y=drivers_df["Driver"].head(15), orientation="h", marker_color="#ff4b45", text=drivers_df["Points"].head(15), textposition="outside"))
    drivers_fig.update_layout(template=get_chart_template(), title=f"{tr('season_drivers')} — {season}", xaxis_title=tr("points_x"), yaxis_title="", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=520, showlegend=False)
    st.plotly_chart(drivers_fig, use_container_width=True)

    st.subheader(tr("season_constructors"))
    teams_df = pd.DataFrame([{"Team": team_name, "Points": round(points, 1)} for team_name, points in team_points.items()])
    teams_df = teams_df.sort_values("Points", ascending=False).reset_index(drop=True)
    teams_df.insert(0, "Pos", range(1, len(teams_df) + 1))
    teams_display = teams_df.rename(columns={"Pos": tr("pos"), "Team": tr("team"), "Points": tr("points")})
    st.dataframe(teams_display, use_container_width=True, hide_index=True)

    teams_fig = go.Figure(go.Bar(x=teams_df["Points"], y=teams_df["Team"], orientation="h", marker_color="#4da3ff", text=teams_df["Points"], textposition="outside"))
    teams_fig.update_layout(template=get_chart_template(), title=f"{tr('season_constructors')} — {season}", xaxis_title=tr("points_x"), yaxis_title="", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=420, showlegend=False)
    st.plotly_chart(teams_fig, use_container_width=True)

    st.subheader(tr("season_winners"))
    winners_df = pd.DataFrame(race_winners).rename(columns={"Race": tr("race"), "Winner": tr("winner")})
    st.dataframe(winners_df, use_container_width=True, hide_index=True)

    if sprint_winners:
        st.subheader(tr("season_sprints"))
        sprint_df = pd.DataFrame(sprint_winners).rename(columns={"Race": tr("race"), "Winner": tr("winner")})
        st.dataframe(sprint_df, use_container_width=True, hide_index=True)


def render_auto_strategy(track, drivers, tyre_specs_by_weather, weather_name, weather_change, sc_prob, traffic_penalty, dnf_prob, track_name):
    st.subheader(tr("auto_strategy"))
    driver_name = st.selectbox(tr("driver"), list(drivers.keys()), key="auto_driver")
    start_position = st.slider(tr("start_position"), 1, 20, 1, key="auto_start")
    max_stops = st.radio(tr("max_stops"), [1, 2], horizontal=True, key="auto_stops")

    driver_profile, team_profile, team_name = get_strategy_profile(driver_name)

    with st.spinner("..."):
        best = find_best_strategy(track, drivers[driver_name], tyre_specs_by_weather, weather_name, weather_change, start_position, traffic_penalty, driver_profile["tyre_mgmt"], team_profile["pit_skill"], team_profile["pit_bias"], allowed_stops=(1, 2) if max_stops == 2 else (1,))

    col1, col2, col3 = st.columns(3)
    col1.metric(tr("driver"), driver_name.split(" (")[0], team_name or "—")
    col2.metric(tr("best_strategy"), " → ".join(best["compounds"]), f"{tr('pit')}: {', '.join(map(str, best['pit_laps']))}")
    col3.metric(tr("race_time"), f"{best['total_time']:.2f} sec")

    pace_fig = go.Figure(go.Scatter(x=list(range(1, track["laps"] + 1)), y=best["laps"], mode="lines", line=dict(width=3, color="#ff4b45")))
    pace_fig.update_layout(template=get_chart_template(), title=tr("pace_best_strategy"), xaxis_title=tr("lap"), yaxis_title=tr("lap_time_sec"), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=460)
    st.plotly_chart(pace_fig, use_container_width=True)

    render_strategy_timeline({driver_name: best["stints"]}, track["laps"], tr("strategy_segments"))

    mc_times = run_monte_carlo(track, drivers[driver_name], tyre_specs_by_weather, best["stints"], weather_name, sc_prob, weather_change, tyre_mgmt=driver_profile["tyre_mgmt"], pit_loss_mod=team_profile["pit_skill"], start_position=start_position, traffic_penalty=traffic_penalty, dnf_prob=dnf_prob)
    finite_times = mc_times[np.isfinite(mc_times)]

    col1, col2 = st.columns(2)
    col1.metric(tr("mc_mean"), f"{np.mean(finite_times):.2f} sec")
    col2.metric(tr("spread"), f"{np.std(finite_times):.2f} sec")


def render_what_if(track, drivers, tyre_specs_by_weather, weather_name, weather_change, sc_prob, traffic_penalty, track_name):
    st.subheader(tr("whatif_mode"))
    driver_name = st.selectbox(tr("driver"), list(drivers.keys()), key="whatif_driver")
    compounds = list(TYRE_BASE.keys())

    tyre_a = st.selectbox(tr("tyre_seg1"), compounds, index=compounds.index("MEDIUM"), key="whatif_tyre_a")
    tyre_b = st.selectbox(tr("tyre_seg2"), compounds, index=compounds.index("HARD"), key="whatif_tyre_b")
    baseline_pit = st.slider(tr("baseline_pit"), 5, track["laps"] - 5, track["laps"] // 2, key="whatif_baseline_pit")
    alternative_pit = st.slider(tr("alt_pit"), 5, track["laps"] - 5, min(track["laps"] - 5, track["laps"] // 2 + 5), key="whatif_alt_pit")

    baseline_stints = make_stints((tyre_a, tyre_b), (baseline_pit,), track["laps"])
    alternative_stints = make_stints((tyre_a, tyre_b), (alternative_pit,), track["laps"])

    baseline = evaluate_strategy(track, drivers[driver_name], tyre_specs_by_weather, baseline_stints, weather_name, sc_prob, weather_change, 1, traffic_penalty)
    alternative = evaluate_strategy(track, drivers[driver_name], tyre_specs_by_weather, alternative_stints, weather_name, sc_prob, weather_change, 1, traffic_penalty)

    delta = alternative["total_time"] - baseline["total_time"]

    col1, col2, col3 = st.columns(3)
    col1.metric(tr("baseline"), f"{baseline['total_time']:.2f} sec")
    col2.metric(tr("alternative"), f"{alternative['total_time']:.2f} sec")
    col3.metric(tr("difference"), f"{delta:+.2f} sec", delta_color="inverse")

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=list(range(1, track["laps"] + 1)), y=baseline["laps"], mode="lines", name=f"{tr('pit')} {baseline_pit}", line=dict(width=3, color="#ff4b45")))
    fig.add_trace(go.Scatter(x=list(range(1, track["laps"] + 1)), y=alternative["laps"], mode="lines", name=f"{tr('pit')} {alternative_pit}", line=dict(width=3, color="#4da3ff")))
    fig.update_layout(template=get_chart_template(), title=tr("whatif_mode"), xaxis_title=tr("lap"), yaxis_title=tr("lap_time_sec"), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", hovermode="x unified", height=480)
    st.plotly_chart(fig, use_container_width=True)


def main():
    if "theme" not in st.session_state:
        st.session_state["theme"] = "dark"

    if "lang" not in st.session_state:
        st.session_state["lang"] = "ru"

    inject_css()

    current_lang_label = next((label for label, code in LANG_OPTIONS.items() if code == st.session_state["lang"]), "Русский")

    top_left, top_right = st.columns([7, 3])

    with top_right:
        logo_col, lang_col, theme_col = st.columns([1, 2, 1])

        with logo_col:
            render_logo()

        with lang_col:
            language_label = st.selectbox(tr("language"), list(LANG_OPTIONS.keys()), index=list(LANG_OPTIONS.keys()).index(current_lang_label), key="lang_selector", label_visibility="collapsed")

        with theme_col:
            theme_label = st.selectbox(tr("theme"), [tr("theme_dark"), tr("theme_light")], index=0 if st.session_state["theme"] == "dark" else 1, key="theme_selector", label_visibility="collapsed")

    st.session_state["lang"] = LANG_OPTIONS[language_label]
    st.session_state["theme"] = "dark" if theme_label == tr("theme_dark") else "light"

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
    season_index = available_seasons.index(default_season) if default_season in available_seasons else 0
    season = st.sidebar.selectbox(tr("season"), available_seasons, index=season_index, key="selected_season")

    season_teams = load_season_driver_teams(season)
    DRIVER_TEAM.update(season_teams)

    season_circuit_ids = load_season_circuits(season)
    filtered_tracks_raw = tracks_raw

    if season_circuit_ids:
        filtered_tracks_raw = {circuit_id: display_name for circuit_id, display_name in tracks_raw.items() if circuit_id in season_circuit_ids}

    if not filtered_tracks_raw:
        filtered_tracks_raw = tracks_raw

    tracks = build_track_config(filtered_tracks_raw)

    default_track = scenario.get("track")
    track_index = list(tracks.keys()).index(default_track) if default_track in tracks else 0

    selected_track_name = st.sidebar.selectbox(tr("track_of_season"), list(tracks.keys()), index=track_index)
    default_weather = scenario.get("weather", "Сухо")
    weather_index = list(WEATHER.keys()).index(default_weather) if default_weather in WEATHER else 0
    weather_name = st.sidebar.selectbox(tr("weather"), list(WEATHER.keys()), index=weather_index)

    track = tracks[selected_track_name]
    total_laps = track["laps"]

    sc_prob = st.sidebar.slider(tr("sc_prob"), 0, 100, 60) / 100.0
    traffic_penalty = st.sidebar.slider(tr("traffic_penalty"), 0.0, 0.5, 0.10, 0.01)
    dnf_prob = st.sidebar.slider(tr("dnf_prob"), 0, 20, 5) / 100.0

    weather_change = None
    change_weather = st.sidebar.checkbox(tr("weather_change"))

    if change_weather:
        change_lap = st.sidebar.slider(tr("change_lap"), 5, total_laps - 5, total_laps // 2)
        weather_after = st.sidebar.selectbox(tr("weather_after"), [w for w in WEATHER if w != weather_name])
        weather_change = {"lap": change_lap, "weather": weather_after}

    mode_keys = ["compare", "predict", "season", "auto", "whatif"]
    mode_labels = [tr(key) for key in mode_keys]
    default_mode_key = scenario.get("mode", "compare")
    mode_default_index = mode_keys.index(default_mode_key) if default_mode_key in mode_keys else 0
    selected_mode_label = st.sidebar.radio(tr("mode"), mode_labels, index=mode_default_index)
    mode_key = mode_keys[mode_labels.index(selected_mode_label)]

    if st.sidebar.button(tr("save_scenario")):
        scenario_data = {"season": season, "track": selected_track_name, "weather": weather_name, "mode": mode_key}
        st.query_params["scenario"] = json.dumps(scenario_data)
        st.sidebar.success(tr("scenario_saved"))

    drivers = build_driver_config(drivers_raw)
    drivers.update(CURRENT_GRID_2026)
    drivers_by_season[2026] = CURRENT_GRID_2026

    selected_grid = load_season_drivers(season)

    if not selected_grid:
        selected_grid = dict(sorted(drivers_by_season.get(season, {}).items()))

    if not selected_grid and season == 2026:
        selected_grid = CURRENT_GRID_2026

    if not selected_grid:
        st.info(tr("no_season_drivers").format(season=season))
        selected_grid = drivers

    tyre_specs_by_weather = get_all_tyre_specs(track)

    if mode_key == "predict":
        render_winner_predictor(track, selected_grid, tyre_specs_by_weather, weather_name, weather_change, sc_prob, traffic_penalty, dnf_prob, f"{selected_track_name} • {season}", season)
    elif mode_key == "season":
        render_season_forecast(tracks, selected_grid, weather_name, sc_prob, traffic_penalty, dnf_prob, season)
    elif mode_key == "auto":
        render_auto_strategy(track, selected_grid, tyre_specs_by_weather, weather_name, weather_change, sc_prob, traffic_penalty, dnf_prob, f"{selected_track_name} • {season}")
    elif mode_key == "whatif":
        render_what_if(track, selected_grid, tyre_specs_by_weather, weather_name, weather_change, sc_prob, traffic_penalty, f"{selected_track_name} • {season}")
    else:
        render_comparison(track, selected_grid, tyre_specs_by_weather, weather_name, weather_change, sc_prob, traffic_penalty, dnf_prob, f"{selected_track_name} • {season}")


if __name__ == "__main__":
    main()
