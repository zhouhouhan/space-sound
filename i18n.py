"""Internationalization — Chinese / English translation dictionary."""

import streamlit as st

LANG = {
    "zh": {
        # App
        "app.title": "🌌 太空环境声音模拟器",
        "app.subtitle": "聆听太阳系 —— 将真实 NASA 科学数据转化为声音",
        "tab.library": "🔊 声音库",
        "tab.generator": "🎛 实时生成",
        "tab.about": "ℹ 关于",

        # Sound Library
        "lib.header": "🔊 星体声音库",
        "lib.subtitle": "每一个行星都拥有独特的声音 —— 由磁场、大气和太阳风共同塑造",
        "lib.generating": "正在生成天体声音...",
        "lib.generating_n": "正在生成 {emoji} {name}...",
        "lib.download": "⬇ 下载 WAV",
        "lib.regenerate": "🔄 重新生成所有声音",

        # Live Generator
        "gen.header": "🎛 实时声音生成器",
        "gen.subtitle": "从 NASA 卫星获取实时太阳风数据，将其转化为声音",
        "gen.start_date": "开始日期",
        "gen.end_date": "结束日期",
        "gen.body": "天体",
        "gen.params": "声音参数",
        "gen.min_pitch": "最低音高 (Hz)",
        "gen.max_pitch": "最高音高 (Hz)",
        "gen.speed": "播放速度",
        "gen.brightness": "明亮度",
        "gen.reverb": "混响",
        "gen.duration": "时长 (秒)",
        "gen.fetch": "🚀 获取并生成",
        "gen.fetching": "正在从 NASA 卫星获取数据...",
        "gen.connecting": "📡 连接 NASA CDAWeb HAPI 服务器...",
        "gen.cache_hit": "✅ 从缓存加载",
        "gen.querying": "📡 查询 {ds_id}...",
        "gen.downloaded": "✅ 下载了 {n} 条数据",
        "gen.api_error": "⚠ NASA API 不可用: {e}",
        "gen.synthetic": "🔄 使用合成太阳风数据（NASA API 不可用）",
        "gen.sonifying": "🎵 正在生成音频...",
        "gen.done": "✅ 完成！",
        "gen.download_wav": "⬇ 下载 WAV",
        "gen.hint": "选择日期范围后按「获取并生成」，从真实 NASA 数据创造声音。",
        "gen.warn_dates": "请同时选择开始和结束日期。",
        "gen.data_count": "显示 {n} 条数据点",
        "gen.fetch_data": "获取数据",

        # About
        "about.header": "ℹ 关于太空声音模拟器",
        "about.intro": "本项目将 NASA 和 ESA 任务的真实科学数据转化为可听的声音 —— 这种技术称为**声音化**（Sonification）。",
        "about.science_title": "🔬 科学原理",
        "about.science_p1": "太空并非寂静无声——它充满了等离子体波、磁场和带电粒子。",
        "about.science_p2": '这些现象的振荡频率远低于（或高于）人类听觉范围。通过**频移**和**参数映射**将这些数据转换到可听范围，我们可以"听见"太空中原本不可见的动力学过程。',
        "about.data_sources": "数据来源",
        "about.data_table": "| 来源 | 数据内容 | 时间范围 |\n|---|---|---|\n| **OMNI 太阳风** (NASA/GSFC) | 太阳风速度、密度、磁场 | 1974–至今 |\n| **CDAWeb HAPI** | 统一日球物理数据 API | 多任务 |",
        "about.techniques": "声音化技术",
        "about.tech_param": "**参数映射** — 太阳风速度控制音高，密度控制音量，磁场强度控制亮度，DST 指数（地磁暴）控制失真",
        "about.tech_ambient": "**氛围合成** — 基于每个行星已知特性（大气、磁场、成分）程序化生成音频纹理",
        "about.tech_future": "**直接听化** — （未来）对旅行者号、卡西尼号和朱诺号的等离子体波录音进行直接频移",
        "about.planet_table_title": "🪐 各行星的声音",
        "about.planet_table": "| 天体 | 声音特征 | 原因 |\n|---|---|---|\n| ☀️ **太阳** | 狂暴、动态 | 太阳风主导；音高随风速升高 |\n| ☿️ **水星** | 纤细、金属感 | 无大气；太阳风直接击打岩石 |\n| ♀️ **金星** | 深沉、隆隆 | 浓密 CO₂ 大气创造次低频轰鸣 |\n| 🌍 **地球** | 复杂、层次丰富 | 磁层 + 电离层合声 |\n| ♂️ **火星** | 空洞、荒凉 | 稀薄大气，弱磁场 |\n| 🪐 **木星** | 宏大、暴风雨 | 强大无线电辐射，强磁场 |\n| 🪐 **土星** | 空灵、鸣响 | 千米波辐射，复杂环系统 |\n| 🪐 **天王星** | 轻盈、寒冷 | 倾斜的磁场，稀薄大气 |\n| 🌊 **海王星** | 多风、遥远 | 太阳系最快风速 |\n| 💫 **冥王星** | 微弱低语 | 遥远，微弱的太阳风交互 |",
        "about.tech_stack": "🛠 技术栈",
        "about.refs": "📚 参考链接",
        "about.credits": "### Credits\n使用 NASA/GSFC 空间物理数据设施的真实数据构建。",
    },
    "en": {
        # App
        "app.title": "🌌 Space Sound Simulator",
        "app.subtitle": "Listen to the solar system — real NASA data transformed into sound",
        "tab.library": "🔊 Sound Library",
        "tab.generator": "🎛 Live Generator",
        "tab.about": "ℹ About",

        # Sound Library
        "lib.header": "🔊 Celestial Sound Library",
        "lib.subtitle": "Every planet has a unique voice — shaped by its magnetic field, atmosphere, and solar wind interaction.",
        "lib.generating": "Generating celestial sounds...",
        "lib.generating_n": "Generating {emoji} {name}...",
        "lib.download": "⬇ Download WAV",
        "lib.regenerate": "🔄 Regenerate All Sounds",

        # Live Generator
        "gen.header": "🎛 Live Sonification Generator",
        "gen.subtitle": "Fetch real solar wind data from NASA satellites and turn it into sound.",
        "gen.start_date": "Start Date",
        "gen.end_date": "End Date",
        "gen.body": "Celestial Body",
        "gen.params": "Sonification Parameters",
        "gen.min_pitch": "Min Pitch (Hz)",
        "gen.max_pitch": "Max Pitch (Hz)",
        "gen.speed": "Playback Speed",
        "gen.brightness": "Brightness",
        "gen.reverb": "Reverb",
        "gen.duration": "Duration (seconds)",
        "gen.fetch": "🚀 Fetch & Sonify",
        "gen.fetching": "Fetching data from NASA satellites...",
        "gen.connecting": "📡 Connecting to NASA CDAWeb HAPI server...",
        "gen.cache_hit": "✅ Loaded from cache",
        "gen.querying": "📡 Querying {ds_id}...",
        "gen.downloaded": "✅ Downloaded {n} data points",
        "gen.api_error": "⚠ NASA API unavailable: {e}",
        "gen.synthetic": "🔄 Using synthetic solar wind data (NASA API unavailable)",
        "gen.sonifying": "🎵 Generating audio...",
        "gen.done": "✅ Done!",
        "gen.download_wav": "⬇ Download WAV",
        "gen.hint": "Select a date range and press 'Fetch & Sonify' to generate sounds from real NASA data.",
        "gen.warn_dates": "Please select both start and end dates.",
        "gen.data_count": "Displaying {n} data points",
        "gen.fetch_data": "Fetch Data",

        # About
        "about.header": "ℹ About the Space Sound Simulator",
        "about.intro": "This project transforms real scientific data from NASA and ESA missions into audible sound — a technique called **sonification**.",
        "about.science_title": "🔬 The Science",
        "about.science_p1": "Space isn't silent — it's filled with plasma waves, magnetic fields, and charged particles.",
        "about.science_p2": "These phenomena oscillate at frequencies far below (or above) human hearing. By **frequency-shifting** and **parameter-mapping** this data into the audible range, we can \"hear\" the otherwise invisible dynamics of space.",
        "about.data_sources": "Data Sources",
        "about.data_table": "| Source | Data | Period |\n|---|---|---|\n| **OMNI Solar Wind** (NASA/GSFC) | Solar wind speed, density, magnetic field | 1974–present |\n| **CDAWeb HAPI** | Unified heliophysics data API | Multiple missions |",
        "about.techniques": "Sonification Techniques",
        "about.tech_param": "**Parameter Mapping** — Solar wind speed controls pitch, density controls volume, magnetic field strength controls brightness, DST index (geomagnetic storms) controls distortion",
        "about.tech_ambient": "**Ambient Synthesis** — Procedurally generated audio textures based on each planet's known characteristics (atmosphere, magnetic field, composition)",
        "about.tech_future": "**Direct Audification** — (Future) Direct frequency-shifting of plasma wave recordings from Voyager, Cassini, and Juno",
        "about.planet_table_title": "🪐 What Each Planet Sounds Like",
        "about.planet_table": "| Body | Sonic Character | Why |\n|---|---|---|\n| ☀️ **Sun** | Roaring, dynamic | Solar wind dominates; pitch rises with speed |\n| ☿️ **Mercury** | Thin, metallic | No atmosphere; solar wind hits bare rock |\n| ♀️ **Venus** | Deep, rumbling | Dense CO₂ atmosphere creates sub-bass drone |\n| 🌍 **Earth** | Complex, layered | Magnetosphere + ionosphere chorus |\n| ♂️ **Mars** | Hollow, desolate | Thin atmosphere, weak magnetic field |\n| 🪐 **Jupiter** | Grand, stormy | Powerful radio emissions, strong magnetic field |\n| 🪐 **Saturn** | Ethereal, ringing | Kilometric radiation, complex ring system |\n| 🪐 **Uranus** | Wispy, cold | Tilted magnetic field, thin atmosphere |\n| 🌊 **Neptune** | Windy, distant | Fastest winds in solar system |\n| 💫 **Pluto** | Faint whisper | Distant, faint solar wind interaction |",
        "about.tech_stack": "🛠 Technical Stack",
        "about.refs": "📚 References",
        "about.credits": "### Credits\nBuilt with real data from NASA/GSFC Space Physics Data Facility.",
    },
}


def _(key: str, **kwargs) -> str:
    """Translate key to current language, with optional format params."""
    lang = st.session_state.get("lang", "en")
    text = LANG.get(lang, {}).get(key, LANG["en"].get(key, key))
    if kwargs:
        text = text.format(**kwargs)
    return text


def toggle_lang():
    """Toggle between zh and en in session state."""
    current = st.session_state.get("lang", "en")
    st.session_state.lang = "zh" if current == "en" else "en"


def lang_button() -> str:
    """Return the label for the language toggle button."""
    current = st.session_state.get("lang", "en")
    return "🇨🇳 中文" if current == "en" else "🇬🇧 English"
