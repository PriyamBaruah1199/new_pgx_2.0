# 🧬 Pharmacogenomics MVP — Ancestry-Aware Drug Dosing Recommender

This is a **Streamlit-based prototype** that demonstrates how genomic and ancestry data can inform **personalized drug dosing recommendations**.  
It’s designed as a proof-of-concept for an eventual clinical decision support tool that integrates **pharmacogenomics (PGx)**, **CPIC guidelines**, and **ancestry-aware confidence scoring**.

---

## 🚀 Features

- 📁 Upload patient genomic data (`.vcf`, `.csv`, or `.json`)
- 🧬 Automatic gene detection from variant IDs (via PharmVar mapping)
- 💊 Drug-specific recommendations (e.g., Tamoxifen, Carbamazepine)
- 🌍 Ancestry weighting for frequency and confidence adjustments
- 📊 Interactive visualizations:
  - Confidence gauge (Plotly)
  - Clinical insight cards
- 💡 Explainable recommendations drawn from real CPIC and literature data

---

## 🏗️ Project Structure

```bash
pgx_mvp/
│
├── app.py                # Main Streamlit UI
├── backend.py            # Core logic + PGx rule engine
├── ui_components.py      # Streamlit + Plotly UI widgets (confidence gauge, cards)
│
├── requirements.txt      # Python dependencies
├── README.md             # (this file)
│
└── data/                 # Example PGx reference files
    ├── pharmvar_mapping.json     # rsIDs → star alleles
    ├── explanations.json         # Clinical insight summaries
    ├── cpic_rules.json           # Optional: dosing rules
    ├── allele_freqs.json         # Optional: population frequencies
    └── evidence_coverage.json    # Optional: literature coverage

```
---

## ⚙️ Installation & Setup

1️⃣ Clone the repo
git clone https://github.com/PriyamBaruah1199/pgx_mvp.git
cd pgx_mvp

2️⃣ Install dependencies
pip install -r requirements.txt


3️⃣ Run the Streamlit app
```bash
streamlit run app.py
```

## 🧩 Example Input (CSV)

You can test the tool with a minimal CSV like:

variant
rs1065852
rs3892097
rs1142345


The tool automatically detects pharmacogenes and provides corresponding dosing guidance.

## 🧠 How It Works
🧬 Genomic Parsing

Reads uploaded variants from .vcf, .csv, or .json

Maps rsIDs → star alleles using pharmvar_mapping.json

💊 Drug Recommendation Engine (backend.py)

Checks known gene–drug pairs (from CPIC / PharmGKB mappings)

Adjusts confidence based on ancestry frequency weighting

Outputs a structured recommendation (e.g., reduce dose, avoid drug)

💻 Front-End Visualization (ui_components.py)

Displays confidence gauge (color-coded by certainty)

Shows explanatory text (from explanations.json)

Optionally displays population-specific data if available

🧪 Example Output

After uploading patient genomic data, the app might show:

Gene	Genotype	Recommendation	Confidence
CYP2D6	*4/*4	Avoid Tamoxifen (poor metabolizer)	🔴 Low
HLA-B	*15:02	Avoid Carbamazepine (risk of SJS)	🟡 Moderate
🧭 Roadmap

 Integrate with real CPIC API or PharmGKB database

 Add ancestry-aware statistical weighting from gnomAD / 1000G

 Build clinician dashboard view

 Add support for multi-drug regimens

 Deploy public beta on Streamlit Cloud

## 🧑‍💻 Author

Priyam Baruah
Molecular & Cell Biology • Bioengineering • Public Policy @ UC Berkeley

## 💬 Citation & Resources

CPIC Guidelines Database

PharmVar Database

PharmGKB

gnomAD

📜 License

MIT License © 2025 Priyam Baruah
