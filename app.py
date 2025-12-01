# -*- coding: utf-8 -*-
import streamlit as st
import textwrap
import re 
from backend import analyze_genome, pgx_engine
from backend import cpic_rules, allele_freqs, explanations   # make sure these exist
import plotly.express as px
import pandas as pd

def compute_population_risk(relevant_genes, detected, allele_freqs):
    pop_risk = {"AFR": 0, "AMR": 0, "EAS": 0, "EUR": 0, "SAS": 0}
    variant_name = None

    for gene in relevant_genes:
        if gene not in detected:
            continue
        allele_label = detected[gene][0]
        lookup_key = f"{gene}{allele_label}"
        variant_name = lookup_key  # <-- capture it!

        if lookup_key in allele_freqs:
            for pop, freq in allele_freqs[lookup_key].items():
                pop_risk[pop] += freq

    return pop_risk, variant_name



def show_population_map(drug, pop_risk, variant_name):

    # Map superpopulations → representative ISO-3 countries
    iso_map = {
        "AFR": "NGA",   # Nigeria
        "EAS": "CHN",   # China
        "EUR": "GBR",   # United Kingdom
        "SAS": "IND",   # India
        "AMR": "MEX"    # Mexico
    }

    df = pd.DataFrame({
        "superpop": list(pop_risk.keys()),
        "frequency": list(pop_risk.values()),
    })

    df["iso"] = df["superpop"].map(iso_map)

    fig = px.choropleth(
        df,
        locations="iso",
        color="frequency",
        hover_name="superpop",
        color_continuous_scale="Reds",
        range_color=(0, df["frequency"].max())
    )
    # Remove Plotly's internal title
    fig.update_layout(
    coloraxis_colorbar=dict(
        title=f"{variant_name} frequency"
    )
)


    # 🔥 Optimize layout so map fills the insight container width
    fig.update_layout(
        title=None,
        autosize=True,
        height=550,   # adjust height ONLY
        margin=dict(l=0, r=0, t=0, b=0),
        title_font=dict(size=22),
        paper_bgcolor="#11161C",
        plot_bgcolor="#325178"   # background behind the map
    ) 

    fig.update_geos(
        bgcolor="#11161C",
        lakecolor="#11161C",
        landcolor="#151C24",   # slightly lighter for contrast
        oceancolor="#263B56",
        showland=True,
        showocean=True
    )


    st.plotly_chart(fig, use_container_width=True)





# ============================
# Drug → Genes involved mapping
# ============================
drug_gene_map = {
    "Tamoxifen": ["CYP2D6"],
    "Clopidogrel": ["CYP2C19"],
    "Carbamazepine": ["HLA-B*15:02", "CYP3A5"],
    "Mercaptopurine": ["TPMT", "NUDT15"]
}


def bold_dosages(text):
    # Bold things like 40 mg, 40mg, 40 mg/day, 40mg/day
    return re.sub(r"(\b\d+\s*(?:mg|mcg|g)(?:\/day)?\b)", r"<b>\1</b>", text)

# ======================================================
# PAGE SETUP
# ======================================================
st.set_page_config(
    page_title="Pharmacogenomic Treatment Adjustment Portal",
    layout="wide",
)


# ======================================================
# DARK THEME + COMPONENT CSS
# ======================================================
st.markdown("""

<style>
/* change title size */

h1 {
    font-size: 70px !important;
    font-weight: 900 !important;
}
   


.treatment-group b {
    text-decoration: underline !important;
    font-size: 3.00em;
}
  

/* GLOBAL FONT SIZE UPGRADE */
html, body, [class*="css"], [data-testid="stAppViewContainer"] * {
    font-size: 30px !important;   /* increase entire app font size */
    line-height: 3 !important;
}


/* ===== Main Background ===== */
[data-testid="stAppViewContainer"],
[data-testid="stMainBlockContainer"] {
    background-color: #0C0F14 !important;
    color: #E6EDF3 !important;
}

/* ===== Sidebar ===== */
[data-testid="stSidebar"] {
    background-color: #11161C !important;
    border-right: 1px solid #30363D !important;
}
            
/* ===== Fix Sidebar Text Color ===== */
[data-testid="stSidebar"] * {
    color: #E6EDF3 !important;
}

/* Labels (e.g., "Patient Data Input", "Upload patient's genomic data") */
div[data-testid="stSidebar"] label {
    color: #E6EDF3 !important;
    font-weight: 600;
}

/* File uploader text ("Drag and drop file here", limit text, filename text) */
[data-testid="stFileUploader"] div {
    color: #E6EDF3 !important;
}

/* Dropzone text */
[data-testid="stFileUploaderDropzone"] {
    color: #E6EDF3 !important;
}

/* File uploader 'Limit 200MB...' text */
[data-testid="stFileUploader"] small {
    color: #E6EDF3 !important;
}


/* ===== Sidebar File Uploader ===== */
/* ===== Sidebar File Uploader ===== */
[data-testid="stFileUploader"] section {
    background-color: #1E232A !important;
    border-radius: 8px !important;
    border: 1px solid #30363D !important;
}

/* Browse Files Button (correct Streamlit selector) */
button[data-testid="stBaseButton-secondary"] {
    background-color: #1E232A !important;
    border: 1px solid #30363D !important;
    border-radius: 6px !important;
    color: white !important;   /* text color */
}

/* Remove hover styling */
button[data-testid="stBaseButton-secondary"]:hover {
    background-color: #1E232A !important;
    border-color: #30363D !important;
    color: white !important;
}

   



/* Uploaded file name */
[data-testid="stFileUploaderFileName"] {
    border: 1px solid white !important;
    border-radius: 8px !important;
    padding: 6px 10px !important;
}
[data-testid="stFileUploaderFileName"] span {
    color: white !important;
    font-weight: 600 !important;
}

/* ===== Multiselect Styling ===== */
[data-baseweb="select"] > div {
    background-color: #1E232A !important;
    color: #E6EDF3 !important;
}

/* Selected pills */
[data-baseweb="tag"] {
    background-color: #238636 !important;
    color: white !important;
}

/* Dropdown options */
ul[role="listbox"] {
    background-color: #1B1F24 !important;
    border: 1px solid #30363D !important;
}
ul[role="listbox"] li {
    color: #E6EDF3 !important;
}

/* ===== Analyze Button ===== */
div.stButton > button {
    background-color: #238636 !important;
    color: white !important;
    border-radius: 8px !important;
}

/* ===== Treatment Group Card ===== */
.treatment-group {
    background-color: #14191F;
    border: 1px solid #30363D;
    border-radius: 18px;
    padding: 18px;
    margin: 15px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.35);
}

.treatment-header {
    display: flex;
    justify-content: space-between;
    margin-bottom: 14px;
}
.treatment-name {
    font-size: 20px;
    font-weight: 800;
    color: white;
}
.treatment-tag {
    background-color: #238636;
    color: white;
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 12px;
}

/* Gene rows */
.gene-row {
    border-top: 1px solid #30363D;
    padding-top: 12px;
    margin-top: 12px;
}
.gene-header {
    display: flex;
    justify-content: space-between;
}
.gene-name {
    font-size: 15px;
    font-weight: 700;
}
.gene-badge {
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 11px;
    color: white;
}
.gene-line {
    color: #C9D1D9;
    font-size: 13px;
    margin-top: 4px;
}
.gene-line.small {
    font-size: 12px;
    color: #8B949E;
}
            
.stPlotlyChart {
    padding-left: 0 !important;
    padding-right: 0 !important;
}


</style>
""", unsafe_allow_html=True)


# ======================================================
# TITLE
# ======================================================
st.title("🧬 Pharmacogenomic Treatment Adjustment Portal")
st.write("Upload patient genomic data and select treatments to view personalized PGx insights.")


# ======================================================
# SIDEBAR INPUTS
# ======================================================
with st.sidebar:
    st.header("Patient Data Input")

    uploaded_file = st.file_uploader("Upload patient's genomic data", type=["csv", "vcf", "json"])

    selected_drugs = st.multiselect(
        "Select up to 3 treatments:",
        ["Tamoxifen", "Carbamazepine", "Clopidogrel", "Mercaptopurine"],
        max_selections=3,
    )

    analyze_btn = st.button("Analyze")


# ======================================================
# MAIN WORKFLOW
# ======================================================
if analyze_btn:

    if not uploaded_file:
        st.error("Upload genomic data first.")
        st.stop()

    if not selected_drugs:
        st.error("Select at least one treatment.")
        st.stop()

    with st.spinner("Processing genomic data..."):
        detected = analyze_genome(uploaded_file)

    if not detected:
        st.error("No pharmacogenes detected.")
        st.stop()

    st.success("Genomic data processed successfully.")

    # Create columns for drug cards
    cols = st.columns(len(selected_drugs))
    card_data = []

    for col, drug in zip(cols, selected_drugs):
        with col:


            html_block = textwrap.dedent(f"""
                <div class="treatment-group">
                    <div class="treatment-header">
                        <div class="treatment-name">{drug}</div>
                        <div class="treatment-tag">PGx Summary</div>
                    </div>
            """)

            relevant_genes = drug_gene_map.get(drug, [])

            for gene in relevant_genes:

                if gene not in detected:
                    continue

                alleles = detected[gene]
                from backend import get_confidence_level
                confidence = get_confidence_level(gene, alleles)

                badge_color = {
                    "High": "#28A745",
                    "Moderate": "#F0AD4E",
                    "Low": "#D9534F",
                    "Unknown": "#6C757D"
                }.get(confidence, "#6C757D")

                # Get guideline rule
                rule = cpic_rules.get(drug, {}).get(gene, {}).get(confidence, {})
                clinical_action = rule.get("recommendation", "No actionable data available.")
                if confidence in ["Low", "Poor", "Moderate"]:  
                    clinical_action = bold_dosages(clinical_action)

                reason = rule.get("reason", "Mechanism not available.")

                detailed_mech = explanations.get(gene, reason)

                allele_label = alleles[0]
                freq_info = allele_freqs.get(f"{gene}{allele_label}", {})
                eur_freq = freq_info.get("EUR", "Unknown")

                html_block += textwrap.dedent(f"""
                    <div class="gene-row">
                        <div class="gene-header">
                            <div class="gene-name">{gene}</div>
                            <div class="gene-badge" style="background-color:{badge_color};">{confidence}</div>
                        </div>
                        <div class="gene-line"><b>Genotype:</b> {", ".join(alleles)}</div>
                        <div class="gene-line"><b>Clinical action:</b> {clinical_action}</div>
                        <div class="gene-line"><b>Why this matters:</b> {detailed_mech}</div>
                        <div class="gene-line small"><b>Allele freq (EUR):</b> {eur_freq}</div>
                    </div>
                """)

            html_block += "</div>"

            st.markdown(html_block, unsafe_allow_html=True)

            pop_risk, variant_name = compute_population_risk(relevant_genes, detected, allele_freqs)
            card_data.append((drug, pop_risk, variant_name))

    # ================================
    # Render maps BELOW the card row
    # ================================
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2>Metabolizer Risk Maps</h2>", unsafe_allow_html=True)

    for drug, pop_risk, variant_name in card_data:
        show_population_map(drug, pop_risk, variant_name)

