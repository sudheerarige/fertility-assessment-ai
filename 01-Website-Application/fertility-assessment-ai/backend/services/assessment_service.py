"""
Core Assessment Service for Female, Male, and Couple-Level Fertility Assessments.
Shared identically by FastAPI (app.py) and Flask (flask_app.py) entry points.
"""
import os
import sys
from typing import Optional

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from database import db
from explainability import gradcam, lime_utils, shap_utils
from models import clinical_predictor, image_model


def classify_risk_band(fused_score: float) -> dict:
    """
    Maps fused favorable-outcome probability to cautious decision-support risk categories
    without claiming definitive infertility diagnosis or pregnancy certainty.
    """
    if fused_score >= 0.65:
        return {
            "risk_category": "Low Subfertility Risk Indicators",
            "clinical_framing": "Favorable baseline markers relative to the synthetic reference cohort.",
        }
    if fused_score >= 0.40:
        return {
            "risk_category": "Moderate / Borderline Risk Indicators",
            "clinical_framing": "Mixed or borderline clinical markers; specialist review can clarify modifiable factors.",
        }
    return {
        "risk_category": "Elevated Subfertility Risk Indicators",
        "clinical_framing": "Multiple markers fall outside optimal ranges; discussion with a reproductive specialist is recommended.",
    }


def _evaluate_female_biomarkers(cleaned: dict) -> list:
    notes = []
    amh = cleaned.get("amh_level", 0.0)
    fsh = cleaned.get("fsh_level", 0.0)
    afc = cleaned.get("follicle_count", 0.0)
    age = cleaned.get("age", 30.0)
    bmi = cleaned.get("bmi", 24.0)
    cyc = int(cleaned.get("cycle_regularity", 0))

    if amh < 1.0:
        notes.append({"marker": "AMH Level", "value": f"{amh:.2f} ng/mL", "status": "Low", "note": "Below 1.0 ng/mL; suggests reduced ovarian reserve indicator."})
    elif amh > 4.5:
        notes.append({"marker": "AMH Level", "value": f"{amh:.2f} ng/mL", "status": "Elevated", "note": "Above 4.5 ng/mL; frequently associated with polycystic ovarian morphology."})
    else:
        notes.append({"marker": "AMH Level", "value": f"{amh:.2f} ng/mL", "status": "Within Typical Range", "note": "Aligned with typical reproductive ovarian reserve (1.0 - 4.5 ng/mL)."})

    if fsh > 10.0:
        notes.append({"marker": "FSH Level", "value": f"{fsh:.1f} IU/L", "status": "Elevated", "note": "Day-3 FSH > 10 IU/L may reflect increased pituitary stimulation demand."})
    else:
        notes.append({"marker": "FSH Level", "value": f"{fsh:.1f} IU/L", "status": "Within Typical Range", "note": "Within typical follicular baseline range (<= 10.0 IU/L)."})

    if afc < 8:
        notes.append({"marker": "Antral Follicle Count", "value": f"{afc:.0f}", "status": "Low", "note": "Below 8 antral follicles; discuss ovarian reserve evaluation."})
    else:
        notes.append({"marker": "Antral Follicle Count", "value": f"{afc:.0f}", "status": "Adequate", "note": "Adequate baseline antral follicle count."})

    if cyc != 0:
        lbl = "Irregular" if cyc == 1 else "Absent"
        notes.append({"marker": "Menstrual Cycle", "value": lbl, "status": "Attention", "note": "Non-regular ovulatory cycling warrants endocrine follow-up."})

    if age >= 35:
        notes.append({"marker": "Female Age", "value": f"{age:.0f} yrs", "status": "Age Factor", "note": "Age >= 35 is associated with progressive oocyte reserve decline."})
    if bmi >= 30 or bmi < 18.5:
        notes.append({"marker": "Female BMI", "value": f"{bmi:.1f} kg/m2", "status": "Metabolic", "note": "BMI outside 18.5 - 29.9 kg/m2 can influence ovulatory signaling."})

    for flag, label in [("pcos", "PCOS"), ("endometriosis", "Endometriosis"), ("diabetes", "Diabetes"), ("previous_ivf", "Previous IVF")]:
        if int(cleaned.get(flag, 0)) == 1:
            notes.append({"marker": label, "value": "Yes", "status": "History Factor", "note": f"Documented {label} history factored into model risk assessment."})

    return notes


def _evaluate_male_biomarkers(cleaned: dict) -> list:
    """Evaluates semen markers against WHO 6th Edition reference limits (continuous context)."""
    notes = []
    sc = cleaned.get("sperm_count", 0.0)
    pm = cleaned.get("progressive_motility", 0.0)
    tm = cleaned.get("total_motility", 0.0)
    morph = cleaned.get("sperm_morphology", 0.0)
    vol = cleaned.get("semen_volume", 0.0)

    checks = [
        ("Sperm Concentration", sc, 16.0, "M/mL", "WHO 6th Ed. 5th percentile reference >= 16 M/mL"),
        ("Progressive Motility", pm, 30.0, "%", "WHO 6th Ed. 5th percentile reference >= 30%"),
        ("Total Motility", tm, 42.0, "%", "WHO 6th Ed. 5th percentile reference >= 42%"),
        ("Strict Morphology", morph, 4.0, "%", "WHO 6th Ed. strict normal forms >= 4%"),
        ("Semen Volume", vol, 1.4, "mL", "WHO 6th Ed. 5th percentile reference >= 1.4 mL"),
    ]
    for name, val, cutoff, unit, ref in checks:
        status = "Meets WHO Reference" if val >= cutoff else "Below WHO 5th Percentile"
        notes.append({
            "marker": name,
            "value": f"{val:.1f} {unit}",
            "status": status,
            "note": f"{ref}. (Reference limits are continuous guidelines, not an absolute diagnosis.)",
        })

    if int(cleaned.get("previous_reproductive_issues", 0)) == 1:
        notes.append({"marker": "Prior Male History", "value": "Yes", "status": "History Factor", "note": "Prior reproductive condition documented for urological review."})
    return notes


def _build_next_steps(assessment_type: str, fused_score: float, imputed_fields: list, cnn_available: bool) -> list:
    steps = [
        "Share this prototype decision-support summary alongside original laboratory reports with a qualified reproductive endocrinologist or urologist.",
        "Interpret probability outputs as statistical patterns on a synthetic cohort—not a definitive fertility diagnosis or pregnancy guarantee.",
    ]
    if fused_score < 0.65:
        steps.append("Discuss targeted clinical follow-up for the top SHAP/LIME risk contributors identified in this assessment.")
    if assessment_type in ("male", "couple"):
        steps.append("If semen parameters fall below WHO 6th Edition reference intervals, confirm with a repeat semen analysis after 2-3 months (one spermatogenic cycle).")
    if imputed_fields:
        steps.append(f"Provide measured laboratory values for imputed missing fields ({', '.join(imputed_fields[:5])}) to improve assessment completeness.")
    if not cnn_available:
        steps.append("Note: Automated CNN imaging diagnosis is currently unavailable because trained cnn_model.h5 weights are not loaded.")
    return steps


def fuse_scores(rf_score: float, secondary_score: float, cnn_score: Optional[float]) -> tuple:
    if cnn_score is not None:
        fused = round(0.35 * rf_score + 0.35 * secondary_score + 0.30 * cnn_score, 4)
        mode = "multimodal_late_fusion (0.35 RF + 0.35 Secondary + 0.30 CNN)"
    else:
        fused = round(0.50 * rf_score + 0.50 * secondary_score, 4)
        mode = "clinical_only_fusion (0.50 RF + 0.50 Secondary)"
    return fused, mode


def run_assessment(
    owner_user_id: int,
    assessment_type: str,
    patient_id: Optional[int],
    patient_info: Optional[dict],
    payload: dict,
    image_path: Optional[str] = None,
    image_type: Optional[str] = None,
) -> dict:
    if assessment_type not in {"female", "male", "couple"}:
        raise ValueError("assessment_type must be 'female', 'male', or 'couple'.")

    # Ensure or create patient record
    if patient_id is not None:
        patient = db.get_patient(int(patient_id))
        if not patient:
            raise LookupError("Patient not found.")
    else:
        pinfo = patient_info or {}
        full_name = (pinfo.get("full_name") or payload.get("full_name") or "Patient Assessment").strip()
        age_raw = pinfo.get("age") or payload.get("age") or payload.get("male_age")
        age_int = int(float(age_raw)) if age_raw not in (None, "") else None
        patient = db.create_patient(
            owner_user_id=owner_user_id,
            full_name=full_name,
            age=age_int,
            sex_profile=assessment_type,
            clinical_data=payload,
            consent_given=bool(pinfo.get("consent_given", True)),
        )

    female_result = None
    male_result = None
    couple_result = None

    if assessment_type == "female":
        pred = clinical_predictor.predict_clinical_scope("female", payload)
        shap_res = shap_utils.explain_prediction(pred["rf_model"], "female", pred["feature_order"], pred["scaled_features"])
        lime_res = lime_utils.explain_prediction(pred["rf_model"], "female", pred["feature_order"], pred["scaled_features"])
        female_result = {
            "rf_score": pred["rf_score"],
            "secondary_score": pred["secondary_score"],
            "secondary_model_name": pred["secondary_model_name"],
            "clinical_score": pred["clinical_fused_score"],
            "biomarker_findings": _evaluate_female_biomarkers(pred["cleaned_payload"]),
            "imputed_fields": pred["imputed_fields"],
            "global_importance": pred["global_importance"],
        }
        primary_pred = pred

    elif assessment_type == "male":
        pred = clinical_predictor.predict_clinical_scope("male", payload)
        shap_res = shap_utils.explain_prediction(pred["rf_model"], "male", pred["feature_order"], pred["scaled_features"])
        lime_res = lime_utils.explain_prediction(pred["rf_model"], "male", pred["feature_order"], pred["scaled_features"])
        male_result = {
            "rf_score": pred["rf_score"],
            "secondary_score": pred["secondary_score"],
            "secondary_model_name": pred["secondary_model_name"],
            "clinical_score": pred["clinical_fused_score"],
            "biomarker_findings": _evaluate_male_biomarkers(pred["cleaned_payload"]),
            "imputed_fields": pred["imputed_fields"],
            "global_importance": pred["global_importance"],
        }
        primary_pred = pred

    else:
        # Couple-level: run individual female, individual male, AND 16-feature couple model
        fem_pred = clinical_predictor.predict_clinical_scope("female", payload)
        mal_pred = clinical_predictor.predict_clinical_scope("male", payload)

        # Map couple-level 16 features cleanly from unified payload
        couple_input = dict(payload)
        if couple_input.get("sperm_motility") in (None, ""):
            couple_input["sperm_motility"] = couple_input.get("progressive_motility") or couple_input.get("total_motility")
        if couple_input.get("gender_factor") in (None, ""):
            couple_input["gender_factor"] = "combined"

        cpl_pred = clinical_predictor.predict_clinical_scope("couple", couple_input)
        shap_res = shap_utils.explain_prediction(cpl_pred["rf_model"], "couple", cpl_pred["feature_order"], cpl_pred["scaled_features"])
        lime_res = lime_utils.explain_prediction(cpl_pred["rf_model"], "couple", cpl_pred["feature_order"], cpl_pred["scaled_features"])

        female_result = {
            "clinical_score": fem_pred["clinical_fused_score"],
            "rf_score": fem_pred["rf_score"],
            "secondary_score": fem_pred["secondary_score"],
            "biomarker_findings": _evaluate_female_biomarkers(fem_pred["cleaned_payload"]),
            "imputed_fields": fem_pred["imputed_fields"],
        }
        male_result = {
            "clinical_score": mal_pred["clinical_fused_score"],
            "rf_score": mal_pred["rf_score"],
            "secondary_score": mal_pred["secondary_score"],
            "biomarker_findings": _evaluate_male_biomarkers(mal_pred["cleaned_payload"]),
            "imputed_fields": mal_pred["imputed_fields"],
        }
        interactions = []
        if fem_pred["clinical_fused_score"] < 0.5 and mal_pred["clinical_fused_score"] < 0.5:
            interactions.append("Both female endocrine/reserve and male semen sub-scores show elevated risk indicators (combined factor interaction).")
        elif fem_pred["clinical_fused_score"] < 0.5:
            interactions.append("Female endocrine or ovarian reserve parameters appear as the primary contributing factor, while male semen markers are comparatively stronger.")
        elif mal_pred["clinical_fused_score"] < 0.5:
            interactions.append("Male semen parameters appear as the primary contributing factor, while female ovarian reserve markers are comparatively stronger.")
        else:
            interactions.append("Both female and male sub-profiles fall within favorable baseline ranges on the synthetic reference cohort.")

        couple_result = {
            "clinical_score": cpl_pred["clinical_fused_score"],
            "rf_score": cpl_pred["rf_score"],
            "secondary_score": cpl_pred["secondary_score"],
            "secondary_model_name": cpl_pred["secondary_model_name"],
            "interactions": interactions,
            "global_importance": cpl_pred["global_importance"],
            "imputed_fields": cpl_pred["imputed_fields"],
        }
        primary_pred = cpl_pred

    # Optional medical image analysis (ONLY fused if trained CNN is available)
    img_analysis = None
    cnn_score = None
    gradcam_path = None
    if image_path and os.path.exists(image_path):
        img_type = image_type or "ultrasound"
        img_analysis = image_model.analyze_image(image_path, img_type)
        if img_analysis.get("cnn_available") and img_analysis.get("cnn_score") is not None:
            cnn_score = img_analysis["cnn_score"]
        prefix = os.path.splitext(os.path.basename(image_path))[0]
        gcam_res = gradcam.generate_gradcam(image_path, config.REPORT_DIR, prefix)
        img_analysis["gradcam_available"] = gcam_res["available"]
        img_analysis["gradcam_message"] = gcam_res["message"]
        gradcam_path = gcam_res.get("gradcam_path")

    fused_score, fusion_mode = fuse_scores(
        primary_pred["rf_score"], primary_pred["secondary_score"], cnn_score
    )
    band = classify_risk_band(fused_score)
    uncertainty = dict(primary_pred["uncertainty"])
    uncertainty["fusion_mode"] = fusion_mode
    uncertainty["clinical_framing"] = band["clinical_framing"]

    all_imputed = list(dict.fromkeys(
        (female_result["imputed_fields"] if female_result else [])
        + (male_result["imputed_fields"] if male_result else [])
        + (couple_result["imputed_fields"] if couple_result else [])
    ))
    next_steps = _build_next_steps(
        assessment_type,
        fused_score,
        all_imputed,
        bool(img_analysis and img_analysis.get("cnn_available")),
    )
    if couple_result is not None:
        couple_result["next_steps"] = next_steps
        couple_result["fusion_mode"] = fusion_mode
    elif female_result is not None:
        female_result["next_steps"] = next_steps
    elif male_result is not None:
        male_result["next_steps"] = next_steps

    saved = db.create_assessment({
        "patient_id": patient["id"],
        "owner_user_id": owner_user_id,
        "assessment_type": assessment_type,
        "input_payload": payload,
        "female_result": female_result,
        "male_result": male_result,
        "couple_result": couple_result,
        "rf_score": primary_pred["rf_score"],
        "secondary_score": primary_pred["secondary_score"],
        "secondary_model_name": primary_pred["secondary_model_name"],
        "cnn_score": cnn_score,
        "fused_score": fused_score,
        "risk_category": band["risk_category"],
        "uncertainty": uncertainty,
        "shap_values": shap_res,
        "lime_explanation": lime_res,
        "image_path": image_path,
        "image_type": image_type,
        "image_analysis": img_analysis,
        "gradcam_path": gradcam_path,
        "is_prototype_synthetic": True,
    })
    db.log_audit(owner_user_id, "RUN_ASSESSMENT", "assessment", saved["id"], f"type={assessment_type}")
    return saved


def seed_synthetic_samples(owner_user_id: int) -> list:
    """Creates 3 clearly labeled synthetic demonstration assessments for testing."""
    samples = [
        (
            "couple",
            {"full_name": "[SYNTHETIC SAMPLE] Couple A - Favorable", "age": 29},
            {
                "age": 29, "bmi": 22.4, "duration_infertility_years": 1.0, "cycle_regularity": "regular",
                "amh_level": 3.4, "fsh_level": 6.2, "lh_level": 5.4, "estradiol_level": 48.0, "follicle_count": 16,
                "pcos": "no", "endometriosis": "no", "diabetes": "no", "previous_ivf": "no", "smoking_status": "never",
                "male_age": 31, "male_bmi": 24.0, "sperm_count": 58.0, "progressive_motility": 44.0,
                "total_motility": 60.0, "sperm_morphology": 6.5, "semen_volume": 3.0,
                "male_diabetes": "no", "male_smoking_status": "never", "previous_reproductive_issues": "no",
                "gender_factor": "unexplained",
            },
        ),
        (
            "female",
            {"full_name": "[SYNTHETIC SAMPLE] Female B - PCOS & Low Reserve", "age": 37},
            {
                "age": 37, "bmi": 30.2, "duration_infertility_years": 4.0, "cycle_regularity": "irregular",
                "amh_level": 0.85, "fsh_level": 12.4, "lh_level": 9.8, "estradiol_level": 68.0, "follicle_count": 6,
                "pcos": "yes", "endometriosis": "yes", "diabetes": "no", "previous_ivf": "yes", "smoking_status": "former",
            },
        ),
        (
            "male",
            {"full_name": "[SYNTHETIC SAMPLE] Male C - Borderline Semen", "age": 35},
            {
                "male_age": 35, "male_bmi": 27.5, "duration_infertility_years": 2.5,
                "sperm_count": 14.0, "progressive_motility": 26.0, "total_motility": 39.0,
                "sperm_morphology": 3.5, "semen_volume": 1.3,
                "male_diabetes": "no", "male_smoking_status": "current", "previous_reproductive_issues": "yes",
            },
        ),
    ]
    created = []
    for atype, pinfo, payload in samples:
        created.append(run_assessment(owner_user_id, atype, None, pinfo, payload))
    return created
