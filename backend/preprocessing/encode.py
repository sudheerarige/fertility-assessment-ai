"""
Feature ordering, categorical encoding, and clinical reference metadata
for Female, Male, and Couple-Level (16-feature IEEE paper) assessment models.
"""

# Exact 16-feature vector from the IEEE research paper
COUPLE_FEATURE_ORDER = [
    "age", "bmi", "duration_infertility_years",
    "amh_level", "fsh_level", "lh_level", "estradiol_level",
    "follicle_count", "sperm_count", "sperm_motility",
    "gender_factor", "smoking_status", "pcos", "endometriosis",
    "diabetes", "previous_ivf",
]

FEMALE_FEATURE_ORDER = [
    "age", "bmi", "duration_infertility_years", "cycle_regularity",
    "amh_level", "fsh_level", "lh_level", "estradiol_level",
    "follicle_count", "pcos", "endometriosis", "diabetes",
    "previous_ivf", "smoking_status",
]

MALE_FEATURE_ORDER = [
    "male_age", "male_bmi", "duration_infertility_years",
    "sperm_count", "progressive_motility", "total_motility",
    "sperm_morphology", "semen_volume",
    "male_diabetes", "male_smoking_status", "previous_reproductive_issues",
]

CATEGORY_MAPS = {
    "gender_factor": {"male": 0, "female": 1, "combined": 2, "unexplained": 3},
    "smoking_status": {"never": 0, "former": 1, "current": 2},
    "male_smoking_status": {"never": 0, "former": 1, "current": 2},
    "cycle_regularity": {"regular": 0, "irregular": 1, "absent": 2},
    "pcos": {"no": 0, "yes": 1, "false": 0, "true": 1},
    "endometriosis": {"no": 0, "yes": 1, "false": 0, "true": 1},
    "diabetes": {"no": 0, "yes": 1, "false": 0, "true": 1},
    "male_diabetes": {"no": 0, "yes": 1, "false": 0, "true": 1},
    "previous_ivf": {"no": 0, "yes": 1, "false": 0, "true": 1},
    "previous_reproductive_issues": {"no": 0, "yes": 1, "false": 0, "true": 1},
}

NUMERIC_BOUNDS = {
    "age": (18.0, 55.0, "years"),
    "male_age": (18.0, 75.0, "years"),
    "bmi": (14.0, 60.0, "kg/m2"),
    "male_bmi": (14.0, 60.0, "kg/m2"),
    "duration_infertility_years": (0.0, 30.0, "years"),
    "amh_level": (0.01, 25.0, "ng/mL"),
    "fsh_level": (0.1, 80.0, "IU/L"),
    "lh_level": (0.1, 80.0, "IU/L"),
    "estradiol_level": (1.0, 1500.0, "pg/mL"),
    "follicle_count": (0.0, 60.0, "follicles"),
    "sperm_count": (0.0, 400.0, "M/mL"),
    "sperm_motility": (0.0, 100.0, "%"),
    "progressive_motility": (0.0, 100.0, "%"),
    "total_motility": (0.0, 100.0, "%"),
    "sperm_morphology": (0.0, 100.0, "% normal"),
    "semen_volume": (0.0, 15.0, "mL"),
}

FEATURE_LABELS = {
    "age": "Female Age (yrs)",
    "male_age": "Male Age (yrs)",
    "bmi": "Female BMI (kg/m2)",
    "male_bmi": "Male BMI (kg/m2)",
    "duration_infertility_years": "Infertility Duration (yrs)",
    "cycle_regularity": "Menstrual Cycle Regularity",
    "amh_level": "AMH Level (ng/mL)",
    "fsh_level": "FSH Level (IU/L)",
    "lh_level": "LH Level (IU/L)",
    "estradiol_level": "Estradiol E2 (pg/mL)",
    "follicle_count": "Antral Follicle Count (AFC)",
    "sperm_count": "Sperm Concentration (M/mL)",
    "sperm_motility": "Sperm Motility (%)",
    "progressive_motility": "Progressive Motility (%)",
    "total_motility": "Total Motility (%)",
    "sperm_morphology": "Strict Morphology (%)",
    "semen_volume": "Semen Volume (mL)",
    "gender_factor": "Primary Factor",
    "smoking_status": "Female Smoking Status",
    "male_smoking_status": "Male Smoking Status",
    "pcos": "PCOS History",
    "endometriosis": "Endometriosis History",
    "diabetes": "Female Diabetes",
    "male_diabetes": "Male Diabetes",
    "previous_ivf": "Previous IVF Cycle",
    "previous_reproductive_issues": "Prior Male Reproductive History",
}


def encode_categorical(cleaned_payload: dict) -> dict:
    encoded = dict(cleaned_payload)
    for field, mapping in CATEGORY_MAPS.items():
        if field in encoded:
            raw = encoded[field]
            if isinstance(raw, (int, float)) and not isinstance(raw, bool):
                encoded[field] = int(raw)
            else:
                encoded[field] = mapping.get(str(raw).strip().lower(), 0)
    return encoded


def to_feature_vector(encoded_payload: dict, feature_order: list) -> list:
    return [float(encoded_payload.get(col, 0.0) or 0.0) for col in feature_order]
