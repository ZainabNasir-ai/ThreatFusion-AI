
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import math
from html import escape

# ============================================================
# CONFIGURATION
# ============================================================

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="ThreatFusion AI | Intelligence Center",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# THEME AND CSS
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --background: #0b0b18;
    --surface: #141428;
    --surface2: #1c1b36;
    --purple: #9b7cff;
    --cyan: #55d6e8;
    --text: #f1efff;
    --muted: #a09dbb;
}

.stApp {
    background:
        radial-gradient(ellipse at 80% 0%, #28204c 0%, transparent 38%),
        #0b0b18;
    color: var(--text);
    font-family: 'Inter', sans-serif;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111126, #17152e);
    border-right: 1px solid #302b50;
}

[data-testid="stSidebar"] * {
    font-family: 'Inter', sans-serif;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

h1, h2, h3 {
    color: #f5f2ff !important;
    font-weight: 750 !important;
}

p, label, .stMarkdown {
    color: #d5d1eb;
}

.brand {
    font-size: 25px;
    font-weight: 850;
    letter-spacing: 1.5px;
    color: #ffffff;
}

.brand span {
    color: #a78bfa;
}

.eyebrow {
    color: #a78bfa;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 3px;
    margin-bottom: 12px;
}

.hero {
    padding: 34px;
    border-radius: 22px;
    background:
        radial-gradient(circle at 85% 20%, #6242a5 0%, transparent 35%),
        linear-gradient(120deg, #211b42, #17172f 70%);
    border: 1px solid #4c3b75;
    margin-bottom: 28px;
    box-shadow: 0 15px 45px rgba(0,0,0,.25);
}

.hero h1 {
    font-size: 38px;
    margin-bottom: 8px;
}

.hero p {
    color: #c4bee5;
    font-size: 14px;
}

.metric-card {
    background: linear-gradient(145deg, #1c1b38, #131326);
    border: 1px solid #373154;
    border-radius: 17px;
    padding: 21px;
    min-height: 145px;
    box-shadow: 0 8px 25px rgba(0,0,0,.18);
    transition: all .2s ease;
}

.metric-card:hover {
    border-color: #9b7cff;
    transform: translateY(-3px);
}

.metric-label {
    color: #aaa5c8;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
}

.metric-value {
    color: white;
    font-size: 34px;
    font-weight: 850;
    margin-top: 12px;
}

.metric-icon {
    font-size: 24px;
}

.metric-note {
    color: #8e89ad;
    font-size: 11px;
    margin-top: 7px;
}

.panel {
    background: #15152b;
    border: 1px solid #302e4d;
    border-radius: 17px;
    padding: 22px;
    margin-bottom: 18px;
}

.panel-title {
    color: #f3efff;
    font-size: 17px;
    font-weight: 750;
    margin-bottom: 5px;
}

.panel-subtitle {
    color: #928eae;
    font-size: 12px;
    margin-bottom: 18px;
}

.status-online {
    display: inline-block;
    padding: 7px 13px;
    border-radius: 20px;
    background: #123b32;
    border: 1px solid #267b65;
    color: #7ef0c5;
    font-size: 12px;
    font-weight: 700;
}

.status-offline {
    display: inline-block;
    padding: 7px 13px;
    border-radius: 20px;
    background: #421f2b;
    border: 1px solid #9c425b;
    color: #ff9daf;
    font-size: 12px;
    font-weight: 700;
}

.correlation-card {
    background: linear-gradient(145deg, #211c40, #15152b);
    border: 1px solid #594781;
    border-radius: 15px;
    padding: 19px;
    margin: 12px 0;
}

.correlation-score {
    color: #b69cff;
    font-size: 27px;
    font-weight: 850;
}

.indicator-tag {
    display: inline-block;
    background: #292448;
    border: 1px solid #554779;
    color: #d5c7ff;
    padding: 5px 10px;
    margin: 4px;
    border-radius: 8px;
    font-size: 11px;
}

div.stButton > button {
    background: linear-gradient(100deg, #7654d8, #a078fa);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 750;
    min-height: 42px;
    transition: all .2s ease;
}

div.stButton > button:hover {
    border: 1px solid #c7b5ff;
    box-shadow: 0 5px 20px #7654d855;
    color: white;
}

.stTextInput input, .stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background-color: #1c1b35 !important;
    color: white !important;
    border-color: #413b60 !important;
}

[data-testid="stMetric"] {
    background: #19182f;
    border: 1px solid #373154;
    padding: 15px;
    border-radius: 13px;
}

[data-testid="stMetricValue"] {
    color: white;
}

[data-testid="stDataFrame"] {
    border: 1px solid #383451;
    border-radius: 12px;
}

hr {
    border-color: #302e4d;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# ============================================================
# API HELPERS
# ============================================================

def api_get(endpoint, params=None):
    try:
        response = requests.get(
            f"{API_URL}{endpoint}",
            params=params,
            timeout=15
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None


def api_post(endpoint, payload):
    try:
        response = requests.post(
            f"{API_URL}{endpoint}",
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        return response.json(), None
    except requests.exceptions.HTTPError as error:
        try:
            detail = error.response.json()
        except Exception:
            detail = error.response.text
        return None, str(detail)
    except requests.exceptions.RequestException as error:
        return None, str(error)


def get_data():
    health = api_get("/health")
    threats_response = api_get("/threats")
    analyses_response = api_get("/analyses")

    threats = (
        threats_response.get("threats", [])
        if isinstance(threats_response, dict)
        else []
    )

    analyses = (
        analyses_response.get("analyses", [])
        if isinstance(analyses_response, dict)
        else []
    )

    return health, threats, analyses


# ============================================================
# LOAD LIVE DATA
# ============================================================

health, threats, analyses = get_data()

connected = (
    isinstance(health, dict)
    and health.get("status") == "healthy"
    and health.get("database") == "connected"
)

# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        '<div class="brand">🛡 THREAT<span>FUSION</span></div>',
        unsafe_allow_html=True
    )

    st.caption("AI CYBER INTELLIGENCE")
    st.divider()

    st.markdown("#### WORKSPACE")

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "AI Threat Analysis",
            "Threat Database",
            "Threat Investigation",
            "Analysis History",
            "System Status"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("#### PLATFORM STATUS")

    if connected:
        st.markdown(
            '<span class="status-online">● SYSTEM ONLINE</span>',
            unsafe_allow_html=True
        )
        st.caption("FastAPI · MongoDB · AI Engine")
    else:
        st.markdown(
            '<span class="status-offline">● CONNECTION ISSUE</span>',
            unsafe_allow_html=True
        )
        st.caption("Check backend and database.")

    st.divider()
    st.caption("ThreatFusion AI · v1.0.0")
    st.caption("INTELLIGENCE · DETECTION · INVESTIGATION")


# ============================================================
# REUSABLE UI
# ============================================================

def metric_card(label, value, icon, note):
    st.markdown(f"""
    <div class="metric-card">
        <div style="display:flex;justify-content:space-between;">
            <span class="metric-label">{escape(str(label))}</span>
            <span class="metric-icon">{icon}</span>
        </div>
        <div class="metric-value">{escape(str(value))}</div>
        <div class="metric-note">{escape(str(note))}</div>
    </div>
    """, unsafe_allow_html=True)


def section_heading(title, subtitle):
    st.markdown(f"""
    <div style="margin:28px 0 18px 0;">
        <div style="font-size:21px;font-weight:800;color:#f3efff;">
            {escape(title)}
        </div>
        <div style="font-size:12px;color:#9994b5;margin-top:5px;">
            {escape(subtitle)}
        </div>
    </div>
    """, unsafe_allow_html=True)


def clean_dataframe(records):
    if not records:
        return pd.DataFrame()
    return pd.DataFrame(records)


# ============================================================
# THREAT RELATIONSHIP NETWORK
# ============================================================

def render_threat_network(target_name, related):

    st.markdown("### 🕸️ Threat Relationship Network")

    st.caption(
        "Explore potential relationships between the selected "
        "threat and other intelligence reports."
    )

    if not related:
        st.info("No relationships available to visualize.")
        return

    # Central node: selected threat.
    node_x = [0.0]
    node_y = [0.0]

    node_labels = [
        target_name if len(target_name) <= 22
        else target_name[:19] + "..."
    ]

    node_colors = ["#b69cff"]
    node_sizes = [42]

    node_hover = [
        f"Selected Threat: {target_name}"
    ]

    edge_x = []
    edge_y = []

    total = len(related)

    for index, item in enumerate(related):

        angle = (
            (2 * math.pi * index / total)
            - math.pi / 2
        )

        radius = 2.5

        x = radius * math.cos(angle)
        y = radius * math.sin(angle)

        name = str(
            item.get("threat_name", "Unknown")
        )

        score = float(
            item.get("similarity_score", 0)
        )

        # Add the related threat node.
        node_x.append(x)
        node_y.append(y)

        node_labels.append(
            name if len(name) <= 22
            else name[:19] + "..."
        )

        node_colors.append("#55d6e8")
        node_sizes.append(28)

        node_hover.append(
            f"Threat: {name}<br>"
            f"Text Similarity: {score * 100:.1f}%<br>"
            f"Severity: {item.get('severity', 'Unknown')}<br>"
            f"Threat Type: {item.get('threat_type', 'Unknown')}"
        )

        # Connect every related report to the central threat.
        edge_x.extend([0, x, None])
        edge_y.extend([0, y, None])

    fig = go.Figure()

    # Relationship edges.
    fig.add_trace(
        go.Scatter(
            x=edge_x,
            y=edge_y,
            mode="lines",
            line=dict(
                color="#7965b5",
                width=2
            ),
            hoverinfo="skip",
            showlegend=False
        )
    )

    # Threat nodes.
    fig.add_trace(
        go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers+text",
            text=node_labels,
            textposition="bottom center",
            textfont=dict(
                color="#e8e3ff",
                size=10
            ),
            marker=dict(
                size=node_sizes,
                color=node_colors,
                line=dict(
                    color="#ffffff",
                    width=1
                )
            ),
            hovertext=node_hover,
            hoverinfo="text",
            showlegend=False
        )
    )

    fig.update_layout(
        height=530,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e8e3ff"),
        margin=dict(
            l=35,
            r=35,
            t=35,
            b=35
        ),
        xaxis=dict(
            visible=False,
            range=[-3.5, 3.5]
        ),
        yaxis=dict(
            visible=False,
            range=[-3.5, 3.5],
            scaleanchor="x",
            scaleratio=1
        ),
        showlegend=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": True,
            "scrollZoom": True
        }
    )

    # Network legend.
    legend_a, legend_b = st.columns(2)

    with legend_a:
        st.markdown(
            '<span style="color:#b69cff;">●</span> Selected threat',
            unsafe_allow_html=True
        )

    with legend_b:
        st.markdown(
            '<span style="color:#55d6e8;">●</span> Related reports',
            unsafe_allow_html=True
        )

    st.caption(
        "Lines indicate potential relationships returned by "
        "the correlation engine. They do not prove a shared campaign."
    )


# ============================================================
# THREAT CORRELATION RESULTS
# ============================================================

def render_correlations(target_id, target_name):

    st.markdown("### 🧬 Related Threat Intelligence")

    st.caption(
        "Discover potentially related reports through text similarity "
        "and shared observable indicators."
    )

    if st.button(
        "🔗 Find Related Threats",
        key=f"correlate_{target_id}",
        use_container_width=True
    ):

        with st.spinner(
            "Analyzing threat relationships..."
        ):

            result = api_get(
                f"/threats/{target_id}/related"
            )

        if result is None:

            st.error(
                "Correlation request failed. Check that the backend "
                "is running and the correlation endpoint is available."
            )

        else:

            st.session_state["correlation_result"] = result
            st.session_state["correlation_target"] = target_id

    result = st.session_state.get(
        "correlation_result"
    )

    previous_target = st.session_state.get(
        "correlation_target"
    )

    # Never display one threat's results under another threat.
    if previous_target != target_id:
        result = None

    if result is not None:

        related = result.get(
            "related_threats", []
        )

        st.markdown("---")

        st.markdown(
            f"**{result.get('total_related_threats', 0)} "
            "potentially related reports found.**"
        )

        if not related:

            st.info(
                "No related reports were found above the current "
                "similarity threshold, and no shared indicators matched."
            )

            return

        # ----------------------------------------------------
        # NETWORK VISUALIZATION
        # ----------------------------------------------------

        render_threat_network(
            target_name,
            related
        )

        st.divider()

        st.markdown("### 📋 Correlation Details")

        # ----------------------------------------------------
        # INDIVIDUAL CORRELATION CARDS
        # ----------------------------------------------------

        for index, item in enumerate(
            related,
            start=1
        ):

            score = float(
                item.get("similarity_score", 0)
            )

            percentage = max(
                0.0,
                min(score * 100, 100.0)
            )

            threat_name = str(
                item.get("threat_name", "Unnamed threat")
            )

            st.markdown(
                f"""
                <div class="correlation-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;">
                        <div style="font-size:16px;font-weight:800;color:#f5f2ff;">
                            {index}. {escape(threat_name)}
                        </div>
                        <div class="correlation-score">
                            {percentage:.1f}%
                        </div>
                    </div>
                    <div style="color:#a9a2c9;font-size:11px;margin-top:7px;">
                        Text similarity score · Potential relationship
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            a, b = st.columns(2)

            with a:

                st.write(
                    "**Threat Type:**",
                    item.get("threat_type", "Unknown")
                )

                st.write(
                    "**Severity:**",
                    item.get("severity", "Unknown")
                )

            with b:

                st.write("**Threat ID:**")

                st.code(
                    item.get("threat_id", "N/A")
                )

            st.progress(
                percentage / 100
            )

            # Matching reasons.
            reasons = item.get(
                "match_reasons", []
            )

            if reasons:

                st.write("**Match Reasons**")

                for reason in reasons:
                    st.caption(f"• {reason}")

            # Shared indicators.
            shared = item.get(
                "shared_indicators", {}
            )

            st.write("**Shared Indicators**")

            if shared:

                for category, values in shared.items():

                    st.markdown(
                        f"**{escape(str(category.replace('_', ' ').title()))}**"
                    )

                    for value in values:

                        st.markdown(
                            f'<span class="indicator-tag">{escape(str(value))}</span>',
                            unsafe_allow_html=True
                        )

            else:

                st.caption(
                    "No shared indicators. This report was matched "
                    "through text similarity."
                )

            st.divider()


# ============================================================
# OVERVIEW
# ============================================================

if page == "Overview":

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">INTELLIGENCE · DETECTION · INVESTIGATION</div>
        <h1>ThreatFusion AI 🛡️</h1>
        <p>Your intelligent command center for cyber threat intelligence.</p>
        <p>Monitor security activity, analyze suspicious reports and explore threat patterns.</p>
    </div>
    """, unsafe_allow_html=True)

    if connected:

        st.markdown(
            '<span class="status-online">● Backend connected · Database reachable</span>',
            unsafe_allow_html=True
        )

    else:

        st.error(
            "Backend or database connection is unavailable."
        )

    section_heading(
        "Security Overview",
        "Live intelligence from your ThreatFusion MongoDB database."
    )

    total_threats = len(threats)
    total_analyses = len(analyses)

    high_severity = sum(
        1 for t in threats
        if str(t.get("severity", "")).lower() == "high"
    )

    phishing = sum(
        1 for t in threats
        if "phishing" in str(
            t.get("threat_type", "")
        ).lower()
    )

    columns = st.columns(4)

    metrics = [
        (
            "Total Threats",
            total_threats,
            "🛡️",
            "Live database data"
        ),
        (
            "AI Analyses",
            total_analyses,
            "🧠",
            "Live database data"
        ),
        (
            "High Severity",
            high_severity,
            "⚠️",
            "High severity records"
        ),
        (
            "Phishing Threats",
            phishing,
            "🎣",
            "Detected phishing records"
        )
    ]

    for col, metric in zip(columns, metrics):

        with col:
            metric_card(*metric)

    section_heading(
        "Threat Intelligence Analytics",
        "Explore threat categories and severity distribution."
    )

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.markdown(
                "**Threat Category Distribution**"
            )

            if threats:

                category_data = pd.DataFrame([
                    {
                        "Category": str(
                            t.get("threat_type", "Unknown")
                        )
                    }
                    for t in threats
                ])

                category_counts = (
                    category_data["Category"]
                    .value_counts()
                    .reset_index()
                )

                category_counts.columns = [
                    "Category",
                    "Count"
                ]

                fig = px.pie(
                    category_counts,
                    names="Category",
                    values="Count",
                    hole=0.62,
                    color_discrete_sequence=[
                        "#9b7cff",
                        "#55d6e8",
                        "#f6bd60",
                        "#f28482",
                        "#72d6a0"
                    ]
                )

                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#e8e3ff",
                    margin=dict(
                        t=15,
                        b=15,
                        l=10,
                        r=10
                    ),
                    legend=dict(
                        font=dict(
                            color="#d7d1ed"
                        )
                    )
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:

                st.info(
                    "No threat records available yet."
                )

    with right:

        with st.container(border=True):

            st.markdown(
                "**Severity Breakdown**"
            )

            if threats:

                severity_data = pd.DataFrame([
                    {
                        "Severity": str(
                            t.get("severity", "Unknown")
                        )
                    }
                    for t in threats
                ])

                severity_counts = (
                    severity_data["Severity"]
                    .value_counts()
                    .reset_index()
                )

                severity_counts.columns = [
                    "Severity",
                    "Count"
                ]

                fig = px.bar(
                    severity_counts,
                    x="Severity",
                    y="Count",
                    color="Severity",
                    text="Count",
                    color_discrete_sequence=[
                        "#9b7cff",
                        "#55d6e8",
                        "#f6bd60",
                        "#f28482"
                    ]
                )

                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#e8e3ff",
                    showlegend=False,
                    margin=dict(
                        t=15,
                        b=15,
                        l=10,
                        r=10
                    ),
                    xaxis=dict(
                        gridcolor="#302e4d"
                    ),
                    yaxis=dict(
                        gridcolor="#302e4d"
                    )
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:

                st.info(
                    "No severity records available."
                )

    section_heading(
        "Recent Threat Activity",
        "Latest records stored in your threat intelligence database."
    )

    if threats:

        recent = threats[:5]

        recent_df = pd.DataFrame([
            {
                "Threat": t.get(
                    "threat_name", "Unnamed"
                ),
                "Type": t.get(
                    "threat_type", "Unknown"
                ),
                "Severity": t.get(
                    "severity", "Unknown"
                ),
                "Status": t.get(
                    "status", "Unknown"
                ),
                "Source": t.get(
                    "source", "Unknown"
                )
            }
            for t in recent
        ])

        st.dataframe(
            recent_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No recent threats found."
        )


# ============================================================
# AI THREAT ANALYSIS
# ============================================================

elif page == "AI Threat Analysis":

    st.markdown(
        '<div class="eyebrow">INTELLIGENCE ENGINE</div>',
        unsafe_allow_html=True
    )

    st.title("🧠 AI Threat Analysis")

    st.write(
        "Submit a suspicious security report and let the ThreatFusion "
        "AI engine analyze its content."
    )

    st.markdown(
        '<div class="panel">',
        unsafe_allow_html=True
    )

    st.markdown(
        "### Submit a threat report"
    )

    st.caption(
        "The submitted report will be analyzed and stored."
    )

    with st.form("threat_analysis_form"):

        threat_name = st.text_input(
            "Threat Name",
            placeholder="e.g. Suspicious Banking Email"
        )

        severity = st.selectbox(
            "Reported Severity",
            [
                "Low",
                "Medium",
                "High",
                "Critical"
            ]
        )

        description = st.text_area(
            "Threat Description",
            placeholder=(
                "Describe the suspicious message, activity or report..."
            ),
            height=180
        )

        source = st.text_input(
            "Source",
            placeholder="e.g. Manual Investigation"
        )

        submitted = st.form_submit_button(
            "🛡️ Analyze Threat with AI",
            use_container_width=True
        )

    st.markdown(
        '</div>',
        unsafe_allow_html=True
    )

    if submitted:

        if (
            not threat_name.strip()
            or not description.strip()
            or not source.strip()
        ):

            st.warning(
                "Please complete all fields before submitting."
            )

        else:

            payload = {
                "threat_name": threat_name.strip(),
                "severity": severity,
                "description": description.strip(),
                "source": source.strip(),
                "status": "Under Analysis"
            }

            with st.spinner(
                "AI engine is analyzing your report..."
            ):

                result, error = api_post(
                    "/threats/analyze",
                    payload
                )

            if error:

                st.error(
                    f"Analysis failed: {error}"
                )

            elif result:

                st.success(
                    "Threat analysis completed successfully!"
                )

                st.markdown(
                    "### 🛡️ Intelligence Report"
                )

                c1, c2, c3 = st.columns(3)

                with c1:

                    st.metric(
                        "Predicted Threat",
                        result.get(
                            "predicted_type",
                            "Unknown"
                        )
                    )

                with c2:

                    st.metric(
                        "Reported Severity",
                        result.get(
                            "severity",
                            severity
                        )
                    )

                with c3:

                    confidence = float(
                        result.get("confidence", 0)
                    )

                    st.metric(
                        "AI Confidence",
                        f"{confidence * 100:.2f}%"
                    )

                st.progress(
                    min(
                        max(confidence, 0.0),
                        1.0
                    ),
                    text="Model confidence"
                )

                st.markdown(
                    "#### Investigation identifiers"
                )

                st.code(
                    f"Threat ID: {result.get('threat_id', 'N/A')}\n"
                    f"Analysis ID: {result.get('analysis_id', 'N/A')}"
                )

                st.info(
                    "The analysis result has been returned by your "
                    "ThreatFusion backend."
                )

                st.balloons()


# ============================================================
# THREAT DATABASE
# ============================================================

elif page == "Threat Database":

    st.markdown(
        '<div class="eyebrow">INTELLIGENCE REPOSITORY</div>',
        unsafe_allow_html=True
    )

    st.title("🗄️ Threat Database")

    st.write(
        "Explore and filter records stored in MongoDB."
    )

    if threats:

        search = st.text_input(
            "🔎 Search threats",
            placeholder=(
                "Search by threat name, description or source..."
            )
        )

        col1, col2 = st.columns(2)

        with col1:

            types = sorted(set(
                str(t.get("threat_type", "Unknown"))
                for t in threats
            ))

            selected_type = st.selectbox(
                "Threat Type",
                ["All"] + types
            )

        with col2:

            severities = sorted(set(
                str(t.get("severity", "Unknown"))
                for t in threats
            ))

            selected_severity = st.selectbox(
                "Severity",
                ["All"] + severities
            )

        filtered = threats.copy()

        if search:

            filtered = [
                t for t in filtered
                if search.lower() in str(t).lower()
            ]

        if selected_type != "All":

            filtered = [
                t for t in filtered
                if str(
                    t.get("threat_type", "Unknown")
                ) == selected_type
            ]

        if selected_severity != "All":

            filtered = [
                t for t in filtered
                if str(
                    t.get("severity", "Unknown")
                ) == selected_severity
            ]

        st.caption(
            f"Showing {len(filtered)} of {len(threats)} records."
        )

        if filtered:

            display_data = []

            for t in filtered:

                display_data.append({
                    "Threat": t.get(
                        "threat_name", "Unnamed"
                    ),
                    "Type": t.get(
                        "threat_type", "Unknown"
                    ),
                    "Severity": t.get(
                        "severity", "Unknown"
                    ),
                    "Status": t.get(
                        "status", "Unknown"
                    ),
                    "Source": t.get(
                        "source", "Unknown"
                    )
                })

            st.dataframe(
                pd.DataFrame(display_data),
                use_container_width=True,
                hide_index=True
            )

            st.markdown(
                "### Threat Details"
            )

            selected_index = st.selectbox(
                "Select a record",
                range(len(filtered)),
                format_func=lambda i: filtered[i].get(
                    "threat_name", "Unnamed"
                )
            )

            selected = filtered[selected_index]

            with st.container(border=True):

                st.subheader(
                    selected.get(
                        "threat_name", "Unnamed"
                    )
                )

                st.write(
                    selected.get(
                        "description",
                        "No description available."
                    )
                )

                st.write(
                    f"**Type:** {selected.get('threat_type', 'Unknown')}"
                )

                st.write(
                    f"**Severity:** {selected.get('severity', 'Unknown')}"
                )

                st.write(
                    f"**Status:** {selected.get('status', 'Unknown')}"
                )

                st.write(
                    f"**Source:** {selected.get('source', 'Unknown')}"
                )

                if selected.get("_id"):

                    st.caption(
                        f"Record ID: {selected['_id']}"
                    )

        else:

            st.warning(
                "No records match these filters."
            )

    else:

        st.info(
            "No threat records are currently available."
        )


# ============================================================
# THREAT INVESTIGATION
# ============================================================

elif page == "Threat Investigation":

    st.markdown(
        '<div class="eyebrow">CORRELATION WORKSPACE</div>',
        unsafe_allow_html=True
    )

    st.title("🔍 Threat Investigation")

    st.write(
        "Explore individual threats, their AI analyses and "
        "potential relationships with other reports."
    )

    if not threats:

        st.info(
            "No threats available for investigation."
        )

    else:

        selected_index = st.selectbox(
            "Choose a threat to investigate",
            range(len(threats)),
            format_func=lambda i: threats[i].get(
                "threat_name", "Unnamed"
            ),
            key="investigation_threat_selector"
        )

        selected = threats[selected_index]

        threat_id = str(
            selected.get("_id", "")
        )

        st.markdown(
            "### Investigation Overview"
        )

        with st.container(border=True):

            st.subheader(
                selected.get(
                    "threat_name", "Unnamed"
                )
            )

            st.write(
                selected.get(
                    "description",
                    "No description available."
                )
            )

            a, b, c = st.columns(3)

            a.metric(
                "Threat Type",
                selected.get(
                    "threat_type", "Unknown"
                )
            )

            b.metric(
                "Severity",
                selected.get(
                    "severity", "Unknown"
                )
            )

            c.metric(
                "Status",
                selected.get(
                    "status", "Unknown"
                )
            )

            st.caption(
                f"Threat ID: {threat_id}"
            )

        # ----------------------------------------------------
        # LINKED AI ANALYSES
        # ----------------------------------------------------

        st.markdown(
            "### 🧠 Related AI Analyses"
        )

        related_analyses = [
            analysis for analysis in analyses
            if str(
                analysis.get("threat_id", "")
            ) == threat_id
        ]

        if related_analyses:

            for index, analysis in enumerate(
                related_analyses,
                start=1
            ):

                with st.expander(
                    f"AI Analysis #{index}",
                    expanded=True
                ):

                    st.write(
                        "**Predicted Type:**",
                        analysis.get(
                            "predicted_type", "Unknown"
                        )
                    )

                    confidence = float(
                        analysis.get("confidence", 0)
                    )

                    st.write(
                        f"**Confidence:** {confidence * 100:.2f}%"
                    )

                    st.progress(
                        min(
                            max(confidence, 0.0),
                            1.0
                        )
                    )

                    st.write(
                        "**Prediction Source:**",
                        analysis.get(
                            "prediction_source", "Unknown"
                        )
                    )

                    st.caption(
                        f"Analysis ID: {analysis.get('_id', 'N/A')}"
                    )

        else:

            st.info(
                "No linked AI analysis was found for this threat. "
                "Some manually created records may not have an analysis."
            )

        # ----------------------------------------------------
        # THREAT CORRELATION AND NETWORK
        # ----------------------------------------------------

        st.divider()

        render_correlations(
            threat_id,
            selected.get("threat_name", "Selected Threat")
        )


# ============================================================
# ANALYSIS HISTORY
# ============================================================

elif page == "Analysis History":

    st.markdown(
        '<div class="eyebrow">AI INTELLIGENCE LOG</div>',
        unsafe_allow_html=True
    )

    st.title("📚 Analysis History")

    st.write(
        "Review previous AI predictions stored in your database."
    )

    if analyses:

        st.metric(
            "Total AI Analyses",
            len(analyses)
        )

        history = []

        for item in analyses:

            history.append({
                "Predicted Type": item.get(
                    "predicted_type", "Unknown"
                ),
                "Confidence": (
                    f"{float(item.get('confidence', 0)) * 100:.2f}%"
                ),
                "Prediction Source": item.get(
                    "prediction_source", "Unknown"
                ),
                "Threat ID": item.get(
                    "threat_id", "N/A"
                ),
                "Created At": item.get(
                    "created_at", "N/A"
                )
            })

        st.dataframe(
            pd.DataFrame(history),
            use_container_width=True,
            hide_index=True
        )

        st.markdown(
            "### Prediction Distribution"
        )

        prediction_counts = pd.DataFrame([
            {
                "Type": str(
                    a.get("predicted_type", "Unknown")
                )
            }
            for a in analyses
        ])

        counts = (
            prediction_counts["Type"]
            .value_counts()
            .reset_index()
        )

        counts.columns = [
            "Type",
            "Count"
        ]

        fig = px.bar(
            counts,
            x="Type",
            y="Count",
            text="Count",
            color="Type",
            color_discrete_sequence=[
                "#9b7cff",
                "#55d6e8",
                "#f6bd60",
                "#f28482"
            ]
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#e8e3ff",
            showlegend=False,
            xaxis=dict(
                gridcolor="#302e4d"
            ),
            yaxis=dict(
                gridcolor="#302e4d"
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info(
            "No AI analysis records are available yet."
        )


# ============================================================
# SYSTEM STATUS
# ============================================================

elif page == "System Status":

    st.markdown(
        '<div class="eyebrow">INFRASTRUCTURE MONITORING</div>',
        unsafe_allow_html=True
    )

    st.title("⚙️ System Status")

    st.write(
        "Monitor the connectivity of your ThreatFusion components."
    )

    if connected:

        st.success(
            "ThreatFusion backend is healthy."
        )

    else:

        st.error(
            "Backend or database connection failed."
        )

    st.markdown(
        "### Component Status"
    )

    components = [
        ("FastAPI Backend", connected),
        ("MongoDB Database", connected),
        ("AI Analysis API", connected)
    ]

    for name, status in components:

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            with col1:

                st.write(
                    f"**{name}**"
                )

            with col2:

                if status:

                    st.success("ONLINE")

                else:

                    st.error("OFFLINE")

    st.markdown(
        "### Database Summary"
    )

    x, y = st.columns(2)

    with x:

        st.metric(
            "Threat Records",
            len(threats)
        )

    with y:

        st.metric(
            "Analysis Records",
            len(analyses)
        )

    st.markdown(
        "### Application Information"
    )

    st.code(
        "Platform: ThreatFusion AI\n"
        "Version: 1.0.0\n"
        "Frontend: Streamlit\n"
        "Backend: FastAPI\n"
        "Database: MongoDB\n"
        "AI Engine: Scikit-learn\n"
        "Correlation: TF-IDF + Cosine Similarity\n"
        "Visualization: Plotly Network Graph"
    )

    if st.button(
        "↻ Refresh System Information"
    ):

        st.rerun()


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.markdown("""
<div style="text-align:center;padding:18px;color:#85809f;">
    <div style="font-weight:800;letter-spacing:2px;color:#c7b5ff;">
        THREATFUSION AI
    </div>
    <div style="font-size:12px;margin-top:6px;">
        Intelligent Cyber Threat Intelligence & Investigation Platform
    </div>
    <div style="font-size:11px;margin-top:8px;">
        Developed with Python · FastAPI · Streamlit · MongoDB · Scikit-learn
    </div>
</div>
""", unsafe_allow_html=True)
