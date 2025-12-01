import streamlit as st
import plotly.graph_objects as go

# ==============================
# 1️⃣  Main Clinical Insight Card
# ==============================

def show_recommendation_card(result):
    """
    Render the PGx recommendation card using custom HTML/CSS.
    """

    conf_color = {
        "High": "#2EA043",
        "Moderate": "#F2CC60",
        "Low": "#F85149",
        "Unknown": "#6E7681"
    }
    badge_color = conf_color.get(result.get("confidence", "Unknown"), "#6E7681")

    card_html = f"""
    <div class="rec-card">

        <div class="rec-header">
            <div class="rec-title">{result['drug']} — {result['gene']}</div>
            <div class="rec-badge" style="background-color:{badge_color};">{result['confidence']}</div>
        </div>

        <div class="rec-grid">
            <div class="rec-item"><b>Detected genotype:</b> {result['genotype']}</div>
            <div class="rec-item"><b>Allele Frequency:</b> {result.get('allele_freq', 'Unknown')}</div>
            <div class="rec-item"><b>Clinical Action:</b> {result['recommendation']}</div>
            <div class="rec-item"><b>Confidence Level:</b> {result['confidence']}</div>
        </div>

        <div class="divider"></div>

        <div class="rec-subtext">
            <b>Why this matters:</b> {result['reason']}
        </div>

        <div class="divider"></div>

        <div class="rec-subtext">
            <b>Evidence Sources:</b> CPIC v2024.1, PharmGKB, FDA PGx Table
        </div>

    </div>
    """

    # 🚑 THE MAGIC LINE: RENDER THE HTML INSTEAD OF PRINTING IT
    st.markdown(card_html, unsafe_allow_html=True)


# ==============================
# 2️⃣  Confidence Gauge
# ==============================
def confidence_gauge(confidence, key=None):
    import streamlit as st
    import plotly.graph_objects as go

    # example gauge creation
    value = 0
    if isinstance(confidence, str):
        value = {"Low": 30, "Moderate": 60, "High": 90}.get(confidence, 50)
    elif isinstance(confidence, (int, float)):
        value = confidence

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            title={"text": "Confidence Level"},
            gauge={"axis": {"range": [0, 100]}, "bar": {"color": "#4CAF50"}},
        )
    )

    # ✅ Add a unique key to avoid duplicate-element conflicts
    st.plotly_chart(fig, use_container_width=True, key=key or f"conf_gauge_{id(confidence)}")


# ==============================
# 3️⃣  Expandable Evidence Section
# ==============================
def show_evidence_section(result):
    """
    Optional: shows additional background data inside an expander.
    """
    with st.expander("📊 See Evidence Details"):
        st.markdown(f"""
        **Ancestry:** {result.get('ancestry', 'N/A')}  
        **Allele Frequency:** {result.get('allele_freq', 'N/A')}  
        **Data Sources:** CPIC, PharmGKB, gnomAD  
        **Mechanistic Explanation:** {result.get('reason', 'No description available.')}  
        """)
