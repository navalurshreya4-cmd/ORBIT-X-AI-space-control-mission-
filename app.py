import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv

import os
import json
import random
import time
import io
from datetime import datetime

import pandas as pd
import numpy as np
import plotly.express as px


# ============================================================
# ORBIT-X
# AI SPACE MISSION CONTROL & SIMULATION SYSTEM
# ============================================================


# ============================================================
# CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="ORBIT-X Mission Control",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# LOAD ENVIRONMENT
# ============================================================

load_dotenv()

API_KEY = os.getenv("GOOGLE_API_KEY")


# ============================================================
# GEMINI CONFIGURATION
# ============================================================

if API_KEY:
    try:
        genai.configure(api_key=API_KEY)
        model = genai.GenerativeModel("gemini-2.5-flash")
    except Exception:
        model = None
else:
    model = None


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    .main {
        background-color: #050816;
    }

    .stApp {
        background:
        radial-gradient(circle at top right,
        rgba(25,45,100,0.30),
        transparent 35%),
        #050816;
    }

    .orbit-title {
        font-size: 46px;
        font-weight: 900;
        text-align: center;
        letter-spacing: 4px;
        margin-bottom: 0px;
    }

    .orbit-subtitle {
        text-align: center;
        font-size: 17px;
        opacity: 0.75;
        margin-bottom: 30px;
    }

    .metric-card {
        padding: 18px;
        border-radius: 15px;
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.10);
        text-align: center;
    }

    .status-online {
        color: #00ff99;
        font-weight: bold;
    }

    .status-warning {
        color: #ffaa00;
        font-weight: bold;
    }

    .status-danger {
        color: #ff4444;
        font-weight: bold;
    }

    .feature-card {
        padding: 20px;
        border-radius: 15px;
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        margin-bottom: 15px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# DATA
# ============================================================

PLANETS = {
    "Mercury": {
        "type": "Terrestrial",
        "gravity": 3.7,
        "temperature": "167°C average",
        "moons": 0,
        "distance": "57.9 million km",
        "description": "The smallest planet and the closest planet to the Sun."
    },
    "Venus": {
        "type": "Terrestrial",
        "gravity": 8.87,
        "temperature": "464°C average",
        "moons": 0,
        "distance": "108.2 million km",
        "description": "A hot terrestrial planet with a dense carbon dioxide atmosphere."
    },
    "Earth": {
        "type": "Terrestrial",
        "gravity": 9.81,
        "temperature": "15°C average",
        "moons": 1,
        "distance": "149.6 million km",
        "description": "Our home planet and the only known world supporting life."
    },
    "Mars": {
        "type": "Terrestrial",
        "gravity": 3.71,
        "temperature": "-63°C average",
        "moons": 2,
        "distance": "227.9 million km",
        "description": "The Red Planet and a major target for robotic and human exploration."
    },
    "Jupiter": {
        "type": "Gas Giant",
        "gravity": 24.79,
        "temperature": "-110°C average",
        "moons": 95,
        "distance": "778.5 million km",
        "description": "The largest planet in the Solar System."
    },
    "Saturn": {
        "type": "Gas Giant",
        "gravity": 10.44,
        "temperature": "-140°C average",
        "moons": 146,
        "distance": "1.43 billion km",
        "description": "A gas giant famous for its spectacular ring system."
    },
    "Uranus": {
        "type": "Ice Giant",
        "gravity": 8.69,
        "temperature": "-195°C average",
        "moons": 28,
        "distance": "2.87 billion km",
        "description": "An ice giant rotating with an extreme axial tilt."
    },
    "Neptune": {
        "type": "Ice Giant",
        "gravity": 11.15,
        "temperature": "-200°C average",
        "moons": 16,
        "distance": "4.5 billion km",
        "description": "The most distant major planet in the Solar System."
    }
}


SPACECRAFT = {
    "ORBIT-X Explorer": {
        "type": "Deep Space Probe",
        "mass": "2,400 kg",
        "power": "8.5 kW",
        "communication": "Deep Space Network",
        "mission": "Planetary exploration"
    },
    "AURORA-1": {
        "type": "Orbital Research Vehicle",
        "mass": "4,800 kg",
        "power": "12 kW",
        "communication": "High Gain Antenna",
        "mission": "Scientific research"
    },
    "NOVA-R": {
        "type": "Mars Reconnaissance Vehicle",
        "mass": "3,100 kg",
        "power": "9.2 kW",
        "communication": "X-Band",
        "mission": "Mars observation"
    }
}


# ============================================================
# SESSION STATE
# ============================================================

DEFAULTS = {
    "messages": [],
    "mission_active": False,
    "mission_name": "ORBIT-X Demonstration Mission",
    "destination": "Mars",
    "mission_duration": 180,
    "mission_progress": 0,
    "fuel": 87,
    "signal": 96,
    "health": 94,
    "velocity": 24500,
    "altitude": 420000,
    "temperature": 23,
    "radiation": 18,
    "objectives": [
        {"name": "Launch verification", "done": True},
        {"name": "Navigation check", "done": True},
        {"name": "Deep-space communication", "done": False},
        {"name": "Destination observation", "done": False},
        {"name": "Mission report", "done": False}
    ],
    "timeline": [],
    "telemetry": [],
    "chat_history": [],
    "mission_log": [],
    "quiz_score": 0,
    "quiz_attempts": 0
}


for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# UTILITY FUNCTIONS
# ============================================================

def ai_generate(prompt):

    if model is None:
        return (
            "Gemini API is not configured. Add GOOGLE_API_KEY to your "
            ".env file to activate the AI engine."
        )

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"AI engine error: {str(e)}"


def add_log(message):

    timestamp = datetime.now().strftime("%H:%M:%S")

    st.session_state.mission_log.append(
        f"[{timestamp}] {message}"
    )


def generate_telemetry():

    telemetry = {
        "Time": datetime.now().strftime("%H:%M:%S"),
        "Velocity": max(
            0,
            st.session_state.velocity + random.randint(-250, 250)
        ),
        "Altitude": max(
            0,
            st.session_state.altitude + random.randint(-5000, 5000)
        ),
        "Fuel": max(
            0,
            min(100, st.session_state.fuel + random.uniform(-1.5, 0.2))
        ),
        "Signal": max(
            0,
            min(100, st.session_state.signal + random.uniform(-3, 2))
        ),
        "Temperature": st.session_state.temperature + random.uniform(-2, 2),
        "Radiation": max(
            0,
            st.session_state.radiation + random.uniform(-2, 3)
        )
    }

    st.session_state.telemetry.append(telemetry)

    if len(st.session_state.telemetry) > 100:
        st.session_state.telemetry.pop(0)

    return telemetry


def detect_anomalies(data):

    anomalies = []

    if data["Temperature"] > 35:
        anomalies.append("High spacecraft temperature detected.")

    if data["Signal"] < 40:
        anomalies.append("Communication signal degradation detected.")

    if data["Fuel"] < 20:
        anomalies.append("Critical fuel level detected.")

    if data["Radiation"] > 70:
        anomalies.append("High radiation exposure detected.")

    if data["Velocity"] > 30000:
        anomalies.append("Velocity exceeds nominal simulation range.")

    return anomalies


def calculate_health():

    fuel_score = st.session_state.fuel
    signal_score = st.session_state.signal
    health = (
        fuel_score * 0.35 +
        signal_score * 0.30 +
        (100 - min(st.session_state.radiation, 100)) * 0.20 +
        90 * 0.15
    )

    return round(max(0, min(100, health)), 1)


def reset_mission():

    st.session_state.mission_active = False
    st.session_state.mission_progress = 0
    st.session_state.fuel = 87
    st.session_state.signal = 96
    st.session_state.health = 94
    st.session_state.velocity = 24500
    st.session_state.altitude = 420000
    st.session_state.temperature = 23
    st.session_state.radiation = 18
    st.session_state.telemetry = []
    st.session_state.timeline = []
    st.session_state.mission_log = []

    for objective in st.session_state.objectives:
        if objective["name"] in [
            "Launch verification",
            "Navigation check"
        ]:
            objective["done"] = True
        else:
            objective["done"] = False


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("## 🛰️ ORBIT-X")

    st.caption("AI Space Mission Control")

    st.divider()

    page = st.radio(
        "MISSION SYSTEM",
        [
            "🏠 Mission Control",
            "🤖 AI Chatbot",
            "🚀 Mission Simulator",
            "🌍 Planet Explorer",
            "🛰️ Spacecraft Database",
            "📡 Telemetry",
            "⚠️ Anomaly Detection",
            "🧠 AI Mission Advisor",
            "📊 Mission Analytics",
            "🎯 Objectives",
            "📅 Mission Timeline",
            "🔧 Diagnostics",
            "🌌 Solar System",
            "📄 Mission Report",
            "📝 AI Notes",
            "🎓 Space Learning",
            "🧩 Space Quiz",
            "📷 Image Analysis",
            "🎙️ Voice Assistant",
            "💬 Chat History"
        ]
    )

    st.divider()

    if API_KEY:
        st.success("AI ENGINE: ONLINE")
    else:
        st.warning("AI ENGINE: API KEY REQUIRED")

    st.caption(
        "ORBIT-X v1.0\n"
        "Educational simulation system"
    )


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="orbit-title">🛰️ ORBIT-X</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="orbit-subtitle">'
    'AI-POWERED SPACE MISSION CONTROL & SIMULATION SYSTEM'
    '</div>',
    unsafe_allow_html=True
)


# ============================================================
# 1. MISSION CONTROL DASHBOARD
# ============================================================

if page == "🏠 Mission Control":

    st.header("🎛️ Mission Control Dashboard")

    health = calculate_health()

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "MISSION",
        "ACTIVE" if st.session_state.mission_active else "STANDBY"
    )

    col2.metric(
        "DESTINATION",
        st.session_state.destination
    )

    col3.metric(
        "FUEL",
        f"{st.session_state.fuel:.1f}%"
    )

    col4.metric(
        "SIGNAL",
        f"{st.session_state.signal:.1f}%"
    )

    col5.metric(
        "HEALTH",
        f"{health}%"
    )

    st.divider()

    st.subheader("📡 Mission Status")

    status_col1, status_col2 = st.columns(2)

    with status_col1:

        progress = st.session_state.mission_progress

        st.progress(
            progress / 100
        )

        st.write(
            f"Mission Progress: **{progress}%**"
        )

        st.write(
            f"🚀 Velocity: **{st.session_state.velocity:,} km/h**"
        )

        st.write(
            f"📍 Altitude: **{st.session_state.altitude:,} km**"
        )

    with status_col2:

        st.write(
            f"🌡️ Temperature: **{st.session_state.temperature:.1f}°C**"
        )

        st.write(
            f"☢️ Radiation: **{st.session_state.radiation:.1f}%**"
        )

        st.write(
            f"📡 Signal Strength: **{st.session_state.signal:.1f}%**"
        )

        st.write(
            f"⛽ Fuel Remaining: **{st.session_state.fuel:.1f}%**"
        )

    st.divider()

    st.subheader("🧠 AI Mission Status")

    if health >= 80:
        st.success(
            "Mission systems are operating within the nominal "
            "simulation parameters."
        )
    elif health >= 50:
        st.warning(
            "Mission systems require monitoring."
        )
    else:
        st.error(
            "Mission health is critically degraded."
        )

    st.divider()

    st.subheader("⚡ Quick Actions")

    q1, q2, q3, q4 = st.columns(4)

    with q1:
        if st.button("🚀 Start Mission"):
            st.session_state.mission_active = True
            add_log("Mission activated.")
            st.rerun()

    with q2:
        if st.button("📡 Update Telemetry"):
            data = generate_telemetry()
            st.session_state.health = calculate_health()
            add_log("Telemetry updated.")
            st.success("Telemetry updated.")

    with q3:
        if st.button("⚠️ Run Diagnostics"):
            data = generate_telemetry()
            anomalies = detect_anomalies(data)

            if anomalies:
                st.warning(
                    f"{len(anomalies)} potential issue(s) detected."
                )
            else:
                st.success("No simulated anomalies detected.")

    with q4:
        if st.button("🔄 Reset Mission"):
            reset_mission()
            st.rerun()


# ============================================================
# 2. AI CHATBOT
# ============================================================

elif page == "🤖 AI Chatbot":

    st.header("🤖 ORBIT-X AI Space Assistant")

    st.write(
        "Ask the AI about spacecraft, planets, missions, "
        "space science, astronomy and mission operations."
    )

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_prompt = st.chat_input(
        "Ask ORBIT-X anything about space..."
    )

    if user_prompt:

        st.session_state.messages.append(
            {
                "role": "user",
                "content": user_prompt
            }
        )

        with st.chat_message("user"):
            st.markdown(user_prompt)

        system_prompt = f"""
You are ORBIT-X, an intelligent AI Space Mission Assistant.

You specialize in:

- Space missions
- Astronomy
- Planetary science
- Spacecraft
- Satellite systems
- Orbital mechanics
- Space exploration
- Mission planning
- Space communication
- Space telemetry
- Space engineering

Current simulated mission:

Destination: {st.session_state.destination}
Fuel: {st.session_state.fuel:.1f}%
Signal: {st.session_state.signal:.1f}%
Mission Progress: {st.session_state.mission_progress}%
Velocity: {st.session_state.velocity} km/h
Altitude: {st.session_state.altitude} km

Give accurate, educational and understandable answers.

User question:
{user_prompt}
"""

        answer = ai_generate(system_prompt)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer
            }
        )

        with st.chat_message("assistant"):
            st.markdown(answer)

        st.session_state.chat_history.append(
            {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "question": user_prompt,
                "answer": answer
            }
        )


# ============================================================
# 3. MISSION SIMULATOR
# ============================================================

elif page == "🚀 Mission Simulator":

    st.header("🚀 Mission Simulator")

    mission_name = st.text_input(
        "Mission Name",
        value=st.session_state.mission_name
    )

    destination = st.selectbox(
        "Destination",
        list(PLANETS.keys()),
        index=list(PLANETS.keys()).index(
            st.session_state.destination
        )
    )

    duration = st.slider(
        "Mission Duration (simulation days)",
        10,
        1000,
        st.session_state.mission_duration
    )

    st.session_state.mission_name = mission_name
    st.session_state.destination = destination
    st.session_state.mission_duration = duration

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Mission Parameters")

        st.write(f"**Mission:** {mission_name}")
        st.write(f"**Destination:** {destination}")
        st.write(f"**Duration:** {duration} days")
        st.write(
            f"**Distance:** "
            f"{PLANETS[destination]['distance']}"
        )

    with col2:

        st.subheader("Simulation")

        if st.button("▶️ Run Simulation"):

            st.session_state.mission_active = True

            progress_bar = st.progress(0)

            status = st.empty()

            for i in range(0, 101, 5):

                st.session_state.mission_progress = i

                st.session_state.fuel = max(
                    0,
                    87 - i * 0.45
                )

                st.session_state.signal = max(
                    20,
                    96 - random.uniform(0, i * 0.15)
                )

                st.session_state.velocity = (
                    24500 + random.randint(-1000, 1000)
                )

                st.session_state.altitude = (
                    420000 + i * 15000
                )

                data = generate_telemetry()

                progress_bar.progress(i)

                status.info(
                    f"Simulation progress: {i}%"
                )

                time.sleep(0.05)

            add_log(
                f"Simulation completed for {destination}."
            )

            st.success(
                "Mission simulation completed."
            )

    if st.button("⏹️ End Mission"):

        st.session_state.mission_active = False

        add_log("Mission ended.")

        st.warning("Mission ended.")


# ============================================================
# 4. PLANET EXPLORER
# ============================================================

elif page == "🌍 Planet Explorer":

    st.header("🌍 Planet Explorer")

    planet = st.selectbox(
        "Select Planet",
        list(PLANETS.keys())
    )

    info = PLANETS[planet]

    st.subheader(f"🪐 {planet}")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Type", info["type"])
    c2.metric("Gravity", f"{info['gravity']} m/s²")
    c3.metric("Moons", info["moons"])
    c4.metric("Distance", info["distance"])

    st.info(info["description"])

    st.write(
        f"**Average Temperature:** {info['temperature']}"
    )


# ============================================================
# 5. SPACECRAFT DATABASE
# ============================================================

elif page == "🛰️ Spacecraft Database":

    st.header("🛰️ Spacecraft Database")

    craft_name = st.selectbox(
        "Select Spacecraft",
        list(SPACECRAFT.keys())
    )

    craft = SPACECRAFT[craft_name]

    st.subheader(craft_name)

    c1, c2, c3 = st.columns(3)

    c1.metric("Type", craft["type"])
    c2.metric("Mass", craft["mass"])
    c3.metric("Power", craft["power"])

    st.write(
        f"📡 **Communication:** {craft['communication']}"
    )

    st.write(
        f"🎯 **Mission:** {craft['mission']}"
    )


# ============================================================
# 6. TELEMETRY
# ============================================================

elif page == "📡 Telemetry":

    st.header("📡 Live Mission Telemetry")

    if st.button("Generate New Telemetry"):

        generate_telemetry()

    if not st.session_state.telemetry:

        st.info(
            "Generate telemetry data to display the dashboard."
        )

    else:

        df = pd.DataFrame(
            st.session_state.telemetry
        )

        st.dataframe(
            df,
            use_container_width=True
        )

        for column in [
            "Velocity",
            "Altitude",
            "Fuel",
            "Signal",
            "Temperature",
            "Radiation"
        ]:

            if column in df.columns:

                fig = px.line(
                    df,
                    y=column,
                    title=f"{column} Telemetry"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )


# ============================================================
# 7. ANOMALY DETECTION
# ============================================================

elif page == "⚠️ Anomaly Detection":

    st.header("⚠️ AI-Style Mission Anomaly Detection")

    data = generate_telemetry()

    st.subheader("Current Telemetry")

    st.json(data)

    anomalies = detect_anomalies(data)

    if anomalies:

        st.error(
            f"{len(anomalies)} anomaly/anomalies detected."
        )

        for anomaly in anomalies:
            st.warning(anomaly)

    else:

        st.success(
            "No anomalies detected in the current simulation."
        )

    st.caption(
        "This educational module evaluates simulated telemetry "
        "against predefined operating thresholds."
    )


# ============================================================
# 8. AI MISSION ADVISOR
# ============================================================

elif page == "🧠 AI Mission Advisor":

    st.header("🧠 AI Mission Advisor")

    situation = st.text_area(
        "Describe the mission situation",
        placeholder=(
            "Example: Signal strength is decreasing while "
            "the spacecraft approaches Mars."
        )
    )

    if st.button("Generate AI Recommendation"):

        if situation:

            prompt = f"""
You are ORBIT-X Mission Advisor.

Analyze this simulated mission situation:

{situation}

Current mission data:

Destination: {st.session_state.destination}
Fuel: {st.session_state.fuel:.1f}%
Signal: {st.session_state.signal:.1f}%
Velocity: {st.session_state.velocity}
Altitude: {st.session_state.altitude}
Temperature: {st.session_state.temperature:.1f}
Radiation: {st.session_state.radiation:.1f}

Provide:

1. Situation assessment
2. Possible causes
3. Recommended actions
4. Risk level
5. Expected mission impact

This is an educational simulation.
"""

            answer = ai_generate(prompt)

            st.markdown(answer)

            add_log("AI Mission Advisor generated recommendation.")

        else:

            st.warning("Enter a mission situation first.")


# ============================================================
# 9. MISSION ANALYTICS
# ============================================================

elif page == "📊 Mission Analytics":

    st.header("📊 Mission Analytics")

    if not st.session_state.telemetry:

        st.warning(
            "Generate telemetry data first."
        )

    else:

        df = pd.DataFrame(
            st.session_state.telemetry
        )

        st.subheader("Telemetry Statistics")

        st.dataframe(
            df.describe(),
            use_container_width=True
        )

        if "Fuel" in df:

            fig = px.area(
                df,
                y="Fuel",
                title="Fuel Consumption"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        if "Signal" in df:

            fig = px.line(
                df,
                y="Signal",
                title="Communication Signal"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )


# ============================================================
# 10. OBJECTIVES
# ============================================================

elif page == "🎯 Objectives":

    st.header("🎯 Mission Objectives")

    completed = 0

    for objective in st.session_state.objectives:

        checked = st.checkbox(
            objective["name"],
            value=objective["done"],
            key=objective["name"]
        )

        objective["done"] = checked

        if checked:
            completed += 1

    progress = completed / len(
        st.session_state.objectives
    )

    st.progress(progress)

    st.write(
        f"Completed: **{completed}/"
        f"{len(st.session_state.objectives)}**"
    )


# ============================================================
# 11. MISSION TIMELINE
# ============================================================

elif page == "📅 Mission Timeline":

    st.header("📅 Mission Timeline")

    events = [
        ("T-00:00", "Mission preparation"),
        ("T+00:10", "Launch sequence"),
        ("T+01:30", "Navigation verification"),
        ("T+04:00", "Communication check"),
        ("T+12:00", "Deep-space cruise"),
        ("T+24:00", "Scientific observation"),
        ("T+36:00", "Mission analysis"),
        ("T+48:00", "Return preparation")
    ]

    for time_label, event in events:

        st.markdown(
            f"""
            ### 🛰️ {time_label}
            **{event}**
            """
        )


# ============================================================
# 12. DIAGNOSTICS
# ============================================================

elif page == "🔧 Diagnostics":

    st.header("🔧 Spacecraft Diagnostics")

    systems = {
        "Power System": random.randint(80, 100),
        "Thermal System": random.randint(70, 100),
        "Navigation": random.randint(85, 100),
        "Communication": int(st.session_state.signal),
        "Propulsion": random.randint(80, 100),
        "Computing": random.randint(90, 100)
    }

    for system, score in systems.items():

        col1, col2 = st.columns([3, 1])

        with col1:
            st.write(system)
            st.progress(score / 100)

        with col2:

            if score >= 80:
                st.success(f"{score}%")
            elif score >= 50:
                st.warning(f"{score}%")
            else:
                st.error(f"{score}%")


# ============================================================
# 13. SOLAR SYSTEM
# ============================================================

elif page == "🌌 Solar System":

    st.header("🌌 Solar System Explorer")

    solar_data = []

    for name, info in PLANETS.items():

        solar_data.append(
            {
                "Planet": name,
                "Type": info["type"],
                "Gravity": info["gravity"],
                "Moons": info["moons"],
                "Distance": info["distance"]
            }
        )

    df = pd.DataFrame(solar_data)

    st.dataframe(
        df,
        use_container_width=True
    )

    selected = st.selectbox(
        "Explore",
        list(PLANETS.keys())
    )

    st.info(
        PLANETS[selected]["description"]
    )


# ============================================================
# 14. MISSION REPORT
# ============================================================

elif page == "📄 Mission Report":

    st.header("📄 AI Mission Report Generator")

    if st.button("Generate Mission Report"):

        prompt = f"""
Generate a professional educational space mission report
for the ORBIT-X simulation.

Mission Name:
{st.session_state.mission_name}

Destination:
{st.session_state.destination}

Mission Duration:
{st.session_state.mission_duration} days

Mission Progress:
{st.session_state.mission_progress}%

Fuel:
{st.session_state.fuel:.1f}%

Signal:
{st.session_state.signal:.1f}%

Spacecraft Health:
{calculate_health()}%

Velocity:
{st.session_state.velocity}

Altitude:
{st.session_state.altitude}

Include:

1. Executive summary
2. Mission objective
3. Spacecraft status
4. Telemetry overview
5. Mission progress
6. Detected anomalies
7. Risk analysis
8. Mission achievements
9. Recommendations
10. Conclusion

Clearly state that this is a simulated educational mission.
"""

        report = ai_generate(prompt)

        st.markdown(report)

        st.download_button(
            "⬇️ Download Mission Report",
            data=report,
            file_name="orbit_x_mission_report.txt",
            mime="text/plain"
        )


# ============================================================
# 15. AI NOTES
# ============================================================

elif page == "📝 AI Notes":

    st.header("📝 AI Space Notes Generator")

    topic = st.text_input(
        "Enter a space topic",
        placeholder="Example: Black holes"
    )

    if st.button("Generate Notes"):

        if topic:

            prompt = f"""
Create clear educational notes about:

{topic}

Structure the notes as:

- Definition
- Key concepts
- Important facts
- How it works
- Real-world examples
- Advantages or importance
- Interesting facts
- Short summary
"""

            notes = ai_generate(prompt)

            st.markdown(notes)

        else:

            st.warning(
                "Enter a topic."
            )


# ============================================================
# 16. SPACE LEARNING
# ============================================================

elif page == "🎓 Space Learning":

    st.header("🎓 Space Learning Mode")

    topic = st.selectbox(
        "Choose a topic",
        [
            "Orbital Mechanics",
            "Black Holes",
            "Planetary Science",
            "Spacecraft",
            "Rocket Propulsion",
            "Satellite Communication",
            "Astronautics",
            "Exoplanets",
            "Dark Matter",
            "Space Telescopes"
        ]
    )

    level = st.select_slider(
        "Learning Level",
        options=[
            "Beginner",
            "Intermediate",
            "Advanced"
        ]
    )

    if st.button("Teach Me"):

        prompt = f"""
You are a space science teacher.

Teach me about:

{topic}

Student level:
{level}

Explain using:

1. Simple introduction
2. Core concept
3. Step-by-step explanation
4. Example
5. Important facts
6. Common misconceptions
7. Quick revision summary
"""

        lesson = ai_generate(prompt)

        st.markdown(lesson)


# ============================================================
# 17. SPACE QUIZ
# ============================================================

elif page == "🧩 Space Quiz":

    st.header("🧩 AI Space Quiz Generator")

    quiz_topic = st.selectbox(
        "Quiz Topic",
        [
            "Solar System",
            "Spacecraft",
            "Astronomy",
            "Planets",
            "Black Holes",
            "Space Missions"
        ]
    )

    number = st.slider(
        "Number of Questions",
        3,
        10,
        5
    )

    if st.button("Generate Quiz"):

        prompt = f"""
Create a {number}-question multiple-choice quiz about
{quiz_topic}.

For each question provide:

Question
A
B
C
D
Correct answer
Short explanation

Keep the questions educational.
"""

        quiz = ai_generate(prompt)

        st.markdown(quiz)

        st.session_state.quiz_attempts += 1


# ============================================================
# 18. IMAGE ANALYSIS
# ============================================================

elif page == "📷 Image Analysis":

    st.header("📷 Space Image Analysis")

    uploaded_file = st.file_uploader(
        "Upload a space image",
        type=[
            "png",
            "jpg",
            "jpeg",
            "webp"
        ]
    )

    if uploaded_file:

        st.image(
            uploaded_file,
            caption="Uploaded Space Image",
            use_container_width=True
        )

        question = st.text_input(
            "What would you like to know about the image?",
            value=(
                "Analyze this image and identify any "
                "astronomical objects or features."
            )
        )

        if st.button("🔍 Analyze Image"):

            if model is None:

                st.warning(
                    "Configure GOOGLE_API_KEY for AI image analysis."
                )

            else:

                try:

                    image_bytes = uploaded_file.read()

                    response = model.generate_content(
                        [
                            question,
                            {
                                "mime_type":
                                    uploaded_file.type,
                                "data":
                                    image_bytes
                            }
                        ]
                    )

                    st.markdown(
                        response.text
                    )

                except Exception as e:

                    st.error(
                        f"Image analysis failed: {e}"
                    )


# ============================================================
# 19. VOICE ASSISTANT
# ============================================================

elif page == "🎙️ Voice Assistant":

    st.header("🎙️ Voice Interaction")

    st.info(
        "Use your browser's microphone capability to record "
        "voice input. Browser support may vary."
    )

    audio = st.audio_input(
        "Record your space question"
    )

    if audio:

        st.audio(
            audio
        )

        st.warning(
            "Voice recording is available. "
            "For full speech-to-text processing, connect "
            "a speech recognition service."
        )

        st.download_button(
            "⬇️ Save Voice Recording",
            data=audio.getvalue(),
            file_name="orbit_x_voice_question.wav",
            mime="audio/wav"
        )


# ============================================================
# 20. CHAT HISTORY
# ============================================================

elif page == "💬 Chat History":

    st.header("💬 Conversation History")

    if not st.session_state.chat_history:

        st.info(
            "No AI conversations have been recorded yet."
        )

    else:

        for item in reversed(
            st.session_state.chat_history
        ):

            st.markdown(
                f"### 🕐 {item['time']}"
            )

            st.write(
                f"**Question:** {item['question']}"
            )

            with st.expander(
                "View AI Response"
            ):

                st.markdown(
                    item["answer"]
                )

            st.divider()

        if st.button("🗑️ Clear Chat History"):

            st.session_state.chat_history = []

            st.success(
                "Chat history cleared."
            )

            st.rerun()


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; opacity:0.6;">
        🛰️ ORBIT-X | AI Space Mission Control & Simulation System
        <br>
        Built with Python • Streamlit • Gemini • Plotly
        <br>
        Educational Simulation Project
    </div>
    """,
    unsafe_allow_html=True
)