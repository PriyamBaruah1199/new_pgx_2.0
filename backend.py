import json
import pandas as pd

# -----------------------
# Load JSON reference data
# -----------------------

def load_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except UnicodeDecodeError:
        with open(path, encoding="utf-8-sig") as f:
            return json.load(f)

cpic_rules = load_json("data/cpic_rules.json")
allele_freqs = load_json("data/allele_freqs.json")
evidence = load_json("data/evidence_coverage.json")
explanations = load_json("data/explanations.json")

# -----------------------
# FILE PARSING
# -----------------------

def analyze_genome(uploaded_file):
    df = pd.read_csv(uploaded_file)

    df.columns = df.columns.str.strip().str.replace("\ufeff", "")

    if "variant" not in df.columns:
        raise ValueError(f"Your file must contain a 'variant' column. Found: {df.columns.tolist()}")

    detected = {}

    for entry in df["variant"].astype(str):
        if "," not in entry:
            continue
        gene, allele = entry.split(",", 1)
        detected.setdefault(gene.strip(), []).append(allele.strip())

    return detected


# -----------------------
# 1️⃣ PHENOTYPE CALLING
# -----------------------

def get_confidence_level(gene, alleles):
    """
    Placeholder confidence logic — replace with CPIC phenotype calling later.
    Currently:
        * If ≥1 no-function allele → High risk
        * If combination of reduced + normal → Moderate
        * Else → Low
    """

    nofunc = {"*3", "*4", "*5", "*3A"}
    reduced = {"*2", "*10", "*17"}

    if any(a in allele for allele in alleles for a in nofunc):
        return "High"
    if any(a in allele for allele in alleles for a in reduced):
        return "Moderate"
    return "Low"


# -----------------------
# 2️⃣ MAIN RECOMMENDATION ENGINE
# -----------------------

def pgx_engine(drug, gene, genotype, ancestry):
    """
    Return structured PGx result dict used by the UI.
    """

    # Lookup CPIC rule (drug → gene → genotype)
    rule = cpic_rules.get(drug, {}).get(gene, {}).get(genotype, {})

    # Frequency lookup
    freq = allele_freqs.get(f"{gene}{genotype}", {}).get(ancestry)

    # Evidence strength (drug-level)
    evidence_level = evidence.get(drug, {}).get(ancestry, "Unknown")

    # Explanation lookup
    reason = explanations.get(f"{drug}_{gene}", "Mechanism not available.")

    return {
        "drug": drug,
        "gene": gene,
        "genotype": genotype,
        "recommendation": rule.get("recommendation", "No actionable data available."),
        "confidence": evidence_level,
        "allele_freq": freq,
        "reason": reason,
        "ancestry": ancestry
    }
