"""
A4 Clinical Decision-Support PDF Report Generator.

Generates structured, multi-page A4 PDF reports containing all 10 required sections:
  1. Patient assessment details
  2. Female clinical assessment
  3. Male clinical assessment
  4. Couple-level assessment
  5. AI model outputs & uncertainty intervals
  6. Biomarker analysis table
  7. SHAP feature importance chart & table
  8. LIME local explanation rules
  9. Medical image analysis / Grad-CAM status
 10. Limitations & medical disclaimer

Uses ReportLab when installed, and seamlessly falls back to a multi-page Matplotlib A4
PDF renderer (with native tables and horizontal SHAP bar chart) when ReportLab is absent.
"""
import os
import sys
import textwrap

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from preprocessing.encode import FEATURE_LABELS

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import (
        Image as RLImage, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
    )
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False


def _extract_shap_items(assessment: dict, limit: int = 10) -> list:
    shap_data = assessment.get("shap_values") or {}
    contribs = shap_data.get("contributions") if isinstance(shap_data, dict) else {}
    if contribs is None:
        contribs = shap_data if isinstance(shap_data, dict) else {}
    return list(contribs.items())[:limit]


def _extract_lime_items(assessment: dict, limit: int = 8) -> list:
    lime_data = assessment.get("lime_explanation") or {}
    return (lime_data.get("explanation") or [])[:limit]


def _build_shap_chart_png(shap_items: list, out_path: str):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return None

    if not shap_items:
        return None
    items = list(reversed(shap_items[:8]))
    labels = [FEATURE_LABELS.get(k, k) for k, _ in items]
    vals = [float(v) for _, v in items]
    bar_cols = ["#0B4F6C" if v >= 0 else "#E8734A" for v in vals]

    fig, ax = plt.subplots(figsize=(6.8, 3.0), dpi=180)
    ax.barh(labels, vals, color=bar_cols, height=0.62)
    ax.axvline(0, color="#334155", lw=1.0)
    ax.set_xlabel("SHAP Contribution (+ pushes favorable / - pushes elevated risk)", fontsize=8.5)
    ax.set_title("Top Clinical Drivers (SHAP Attribution)", fontsize=9.5, fontweight="bold", color="#0B2545")
    ax.tick_params(axis="both", labelsize=8)
    ax.grid(True, axis="x", linestyle=":", alpha=0.5)
    plt.tight_layout()
    plt.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close()
    return out_path


def _generate_with_matplotlib(assessment: dict, output_path: str) -> str:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patches as patches
    from matplotlib.backends.backend_pdf import PdfPages
    from PIL import Image

    shap_items = _extract_shap_items(assessment, 8)
    lime_items = _extract_lime_items(assessment, 8)

    with PdfPages(output_path) as pdf:
        # PAGE 1: Header, Patient Details, Model Summary, Uncertainty, Female & Male Biomarker Highlights
        fig = plt.figure(figsize=(8.27, 11.69), dpi=150)  # A4
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, 8.27)
        ax.set_ylim(0, 11.69)
        ax.axis("off")

        ax.add_patch(patches.Rectangle((0, 10.75), 8.27, 0.94, facecolor="#0B2545", edgecolor="none"))
        ax.text(0.50, 11.34, "FERTILITY ASSESSMENT AI", fontsize=16, fontweight="bold", color="white")
        ax.text(0.50, 11.02, "Clinical Decision-Support Report (Synthetic Prototype — Not Clinically Validated)", fontsize=9, color="#BAE6FD")

        # 1. Patient Assessment Details
        y = 10.45
        ax.text(0.50, y, "1. Patient Assessment Details", fontsize=11.5, fontweight="bold", color="#0B2545")
        y -= 0.24
        p_code = assessment.get("patient_code") or f"PT-{assessment.get('patient_id')}"
        ax.text(0.50, y, f"Patient: {assessment.get('patient_name')} ({p_code})   |   Type: {assessment.get('assessment_type', '').upper()}   |   Timestamp: {assessment.get('created_at')}", fontsize=8.8, color="#334155")
        y -= 0.22
        ax.text(0.50, y, f"Assessment ID: #{assessment.get('id')}   |   Prototype Synthetic Flag: {assessment.get('is_prototype_synthetic')}", fontsize=8.5, color="#64748B")

        # 2. AI Model Outputs & Risk Summary
        y -= 0.38
        ax.text(0.50, y, "2. AI Model Outputs & Uncertainty Summary", fontsize=11.5, fontweight="bold", color="#0B2545")
        y -= 0.16
        unc = assessment.get("uncertainty") or {}
        rows = [
            ("Fused Score / Risk Category", f"{assessment.get('fused_score', 0)*100:.1f}%  —  {assessment.get('risk_category')}"),
            ("Random Forest Score", f"{(assessment.get('rf_score') or 0)*100:.1f}%  (95% tree CI: {unc.get('rf_tree_ci95_low', 0)*100:.1f}% - {unc.get('rf_tree_ci95_high', 0)*100:.1f}%)"),
            (assessment.get("secondary_model_name") or "Secondary Model", f"{(assessment.get('secondary_score') or 0)*100:.1f}%  (Disagreement: {unc.get('ensemble_disagreement', 0)*100:.1f}%)"),
            ("CNN Image Score", f"{assessment['cnn_score']*100:.1f}%" if assessment.get("cnn_score") is not None else "Unavailable (cnn_model.h5 not loaded)"),
            ("Fusion Mode", str(unc.get("fusion_mode", "clinical_only"))),
        ]
        for lbl, val in rows:
            y -= 0.24
            ax.add_patch(patches.Rectangle((0.50, y - 0.05), 7.27, 0.22, facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=0.6))
            ax.text(0.58, y + 0.03, lbl, fontsize=8.5, fontweight="bold", color="#0F172A")
            ax.text(3.15, y + 0.03, val, fontsize=8.5, color="#334155")

        # 3. Female & Male Clinical Findings
        y -= 0.38
        ax.text(0.50, y, "3. Female, Male & Couple Biomarker Analysis", fontsize=11.5, fontweight="bold", color="#0B2545")
        findings = []
        if assessment.get("female_result"):
            findings.append(("FEMALE SUB-SCORE", f"{assessment['female_result'].get('clinical_score', 0)*100:.1f}%", "Individual Female Endocrine & Reserve Model"))
            for item in assessment["female_result"].get("biomarker_findings", [])[:6]:
                findings.append((f"Female: {item['marker']}", f"{item['value']} ({item['status']})", item["note"]))
        if assessment.get("male_result"):
            findings.append(("MALE SUB-SCORE", f"{assessment['male_result'].get('clinical_score', 0)*100:.1f}%", "Individual Male Semen & History Model"))
            for item in assessment["male_result"].get("biomarker_findings", [])[:6]:
                findings.append((f"Male: {item['marker']}", f"{item['value']} ({item['status']})", item["note"]))
        if assessment.get("couple_result"):
            for inter in assessment["couple_result"].get("interactions", []):
                findings.append(("Couple Interaction", "Integrated", inter))

        for mk, val, note in findings[:14]:
            y -= 0.26
            if y < 1.1:
                break
            ax.add_patch(patches.Rectangle((0.50, y - 0.05), 7.27, 0.24, facecolor="#FFFFFF", edgecolor="#E2E8F0", lw=0.5))
            ax.text(0.56, y + 0.04, mk[:24], fontsize=8, fontweight="bold", color="#0B4F6C")
            ax.text(2.35, y + 0.04, val[:28], fontsize=8, color="#0F172A")
            ax.text(4.30, y + 0.04, note[:54], fontsize=7.5, color="#475569")

        # Disclaimer footer
        ax.add_patch(patches.Rectangle((0.50, 0.45), 7.27, 0.55, facecolor="#FEF2F2", edgecolor="#FCA5A5", lw=0.8))
        ax.text(0.60, 0.82, "MEDICAL DISCLAIMER & LIMITATIONS:", fontsize=8.2, fontweight="bold", color="#991B1B")
        ax.text(0.60, 0.55, "Research & clinical decision-support prototype trained on synthetic data. Not a definitive infertility diagnosis or pregnancy guarantee.", fontsize=7.8, color="#7F1D1D")
        pdf.savefig(fig)
        plt.close(fig)

        # PAGE 2: SHAP Chart, LIME Rules, Medical Image Analysis, Next Steps & Full Disclaimer
        fig = plt.figure(figsize=(8.27, 11.69), dpi=150)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, 8.27)
        ax.set_ylim(0, 11.69)
        ax.axis("off")

        ax.text(0.50, 11.15, "4. Explainable AI Breakdown (SHAP & LIME)", fontsize=12, fontweight="bold", color="#0B2545")
        shap_info = assessment.get("shap_values") or {}
        ax.text(0.50, 10.90, f"SHAP Method: {shap_info.get('method', 'TreeExplainer')}", fontsize=8.5, color="#475569")

        if shap_items:
            chart_tmp = os.path.join(config.REPORT_DIR, f"_tmp_shap_{assessment['id']}.png")
            _build_shap_chart_png(shap_items, chart_tmp)
            if os.path.exists(chart_tmp):
                img = Image.open(chart_tmp)
                iax = fig.add_axes([0.50 / 8.27, 7.80 / 11.69, 7.27 / 8.27, 2.95 / 11.69])
                iax.imshow(img)
                iax.axis("off")
                try:
                    os.remove(chart_tmp)
                except OSError:
                    pass

        y = 7.45
        ax.text(0.50, y, "5. LIME Local Patient-Specific Rules", fontsize=11.5, fontweight="bold", color="#0B2545")
        lime_info = assessment.get("lime_explanation") or {}
        y -= 0.22
        ax.text(0.50, y, f"Method: {lime_info.get('method', 'LIME')}", fontsize=8.3, color="#475569")
        for rule, w in lime_items[:8]:
            y -= 0.25
            ax.add_patch(patches.Rectangle((0.50, y - 0.05), 7.27, 0.22, facecolor="#F8FAFC", edgecolor="#E2E8F0", lw=0.5))
            ax.text(0.58, y + 0.03, str(rule)[:66], fontsize=8, color="#0F172A")
            col = "#0B4F6C" if float(w) >= 0 else "#E8734A"
            ax.text(7.65, y + 0.03, f"{float(w):+.4f}", fontsize=8, fontweight="bold", color=col, ha="right")

        y -= 0.40
        ax.text(0.50, y, "6. Reproductive Medical Image Analysis & Grad-CAM", fontsize=11.5, fontweight="bold", color="#0B2545")
        y -= 0.24
        img_an = assessment.get("image_analysis")
        if img_an:
            msg = img_an.get("summary") or ""
            for line in textwrap.wrap(msg, width=96):
                ax.text(0.50, y, line, fontsize=8.3, color="#334155")
                y -= 0.19
            tq = img_an.get("technical_quality") or {}
            ax.text(0.50, y, f"Technical Quality (non-diagnostic): {img_an.get('original_dimensions')} -> 128x128x3 RGB | Brightness={tq.get('mean_intensity')} | Contrast={tq.get('contrast_std')}", fontsize=8.0, color="#64748B")
            y -= 0.20
            gcam_path = assessment.get("gradcam_path")
            if gcam_path and os.path.exists(gcam_path):
                gimg = Image.open(gcam_path)
                gax = fig.add_axes([0.50 / 8.27, (y - 1.8) / 11.69, 1.8 / 8.27, 1.8 / 11.69])
                gax.imshow(gimg)
                gax.axis("off")
                y -= 1.95
        else:
            ax.text(0.50, y, "No reproductive image was attached to this assessment.", fontsize=8.5, color="#64748B")
            y -= 0.22

        y -= 0.24
        ax.text(0.50, y, "7. Suggested Next Steps & Clinical Consultation", fontsize=11.5, fontweight="bold", color="#0B2545")
        next_steps = (
            (assessment.get("couple_result") or {}).get("next_steps")
            or (assessment.get("female_result") or {}).get("next_steps")
            or (assessment.get("male_result") or {}).get("next_steps")
            or []
        )
        for st in next_steps[:5]:
            y -= 0.20
            for line in textwrap.wrap(f"- {st}", width=96):
                ax.text(0.55, y, line, fontsize=8.2, color="#334155")
                y -= 0.17

        ax.add_patch(patches.Rectangle((0.50, 0.45), 7.27, 0.72, facecolor="#FEF2F2", edgecolor="#FCA5A5", lw=0.8))
        ax.text(0.60, 0.96, "IMPORTANT LIMITATIONS & DISCLAIMER", fontsize=8.5, fontweight="bold", color="#991B1B")
        ax.text(0.60, 0.74, "1. Models are trained on a synthetic prototype cohort and are NOT medically validated.", fontsize=7.8, color="#7F1D1D")
        ax.text(0.60, 0.56, "2. This tool supports discussion with a qualified fertility specialist and does not diagnose infertility.", fontsize=7.8, color="#7F1D1D")

        pdf.savefig(fig)
        plt.close(fig)

    return output_path


def _generate_with_reportlab(assessment: dict, output_path: str) -> str:
    doc = SimpleDocTemplate(output_path, pagesize=A4, topMargin=1.6 * cm, bottomMargin=1.6 * cm)
    styles = getSampleStyleSheet()
    title_st = ParagraphStyle("TitleSt", parent=styles["Title"], fontSize=17, textColor=colors.HexColor("#0B2545"))
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=12, textColor=colors.HexColor("#0B4F6C"))
    elems = []

    elems.append(Paragraph("Fertility Assessment AI — Clinical Decision-Support Report", title_st))
    elems.append(Paragraph(
        f"Patient: {assessment.get('patient_name')} ({assessment.get('patient_code')}) | "
        f"Type: {assessment.get('assessment_type', '').upper()} | Date: {assessment.get('created_at')}",
        styles["Normal"],
    ))
    elems.append(Spacer(1, 0.35 * cm))

    unc = assessment.get("uncertainty") or {}
    elems.append(Paragraph("1. AI Model Outputs & Uncertainty", h2))
    summary_rows = [
        ["Metric", "Value"],
        ["Fused Score", f"{assessment.get('fused_score', 0)*100:.1f}%"],
        ["Risk Category", assessment.get("risk_category", "")],
        ["Random Forest", f"{(assessment.get('rf_score') or 0)*100:.1f}% (CI95: {unc.get('rf_tree_ci95_low',0)*100:.1f}%-{unc.get('rf_tree_ci95_high',0)*100:.1f}%)"],
        [assessment.get("secondary_model_name") or "Secondary Model", f"{(assessment.get('secondary_score') or 0)*100:.1f}%"],
        ["CNN Image Score", f"{assessment['cnn_score']*100:.1f}%" if assessment.get("cnn_score") is not None else "Unavailable (cnn_model.h5 not loaded)"],
        ["Fusion Mode", unc.get("fusion_mode", "clinical_only")],
    ]
    t = Table(summary_rows, colWidths=[6.5 * cm, 10.5 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0B2545")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
    ]))
    elems.append(t)
    elems.append(Spacer(1, 0.4 * cm))

    # Biomarker Findings
    elems.append(Paragraph("2. Female, Male & Couple Biomarker Analysis", h2))
    bio_rows = [["Domain / Marker", "Value & Status", "Clinical Reference Note"]]
    for src_key, label in [("female_result", "Female"), ("male_result", "Male")]:
        sub = assessment.get(src_key)
        if sub:
            for item in sub.get("biomarker_findings", []):
                bio_rows.append([f"{label}: {item['marker']}", f"{item['value']} ({item['status']})", item["note"]])
    if len(bio_rows) > 1:
        bt = Table(bio_rows, colWidths=[4.2 * cm, 4.5 * cm, 8.3 * cm])
        bt.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0B4F6C")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
        ]))
        elems.append(bt)
    elems.append(Spacer(1, 0.4 * cm))

    # SHAP Chart + Table
    shap_items = _extract_shap_items(assessment, 8)
    elems.append(Paragraph("3. SHAP Feature Contributions", h2))
    chart_tmp = os.path.join(config.REPORT_DIR, f"_tmp_rl_shap_{assessment['id']}.png")
    if _build_shap_chart_png(shap_items, chart_tmp):
        elems.append(RLImage(chart_tmp, width=15 * cm, height=6.6 * cm))
    shap_rows = [["Feature", "SHAP Contribution"]] + [[FEATURE_LABELS.get(k, k), f"{float(v):+.4f}"] for k, v in shap_items]
    st = Table(shap_rows, colWidths=[10 * cm, 7 * cm])
    st.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
    ]))
    elems.append(st)
    elems.append(PageBreak())

    # LIME + Image + Disclaimer
    elems.append(Paragraph("4. LIME Local Explanation Rules", h2))
    lime_rows = [["Local Rule", "Weight"]] + [[str(r), f"{float(w):+.4f}"] for r, w in _extract_lime_items(assessment, 8)]
    lt = Table(lime_rows, colWidths=[13 * cm, 4 * cm])
    lt.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4338CA")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
    ]))
    elems.append(lt)
    elems.append(Spacer(1, 0.4 * cm))

    elems.append(Paragraph("5. Medical Image Analysis & Limitations", h2))
    img_an = assessment.get("image_analysis")
    elems.append(Paragraph(img_an.get("summary") if img_an else "No medical image attached.", styles["Normal"]))
    if assessment.get("gradcam_path") and os.path.exists(assessment["gradcam_path"]):
        elems.append(RLImage(assessment["gradcam_path"], width=7 * cm, height=7 * cm))
    elems.append(Spacer(1, 0.5 * cm))
    elems.append(Paragraph(
        "MEDICAL DISCLAIMER: This prototype report is generated from synthetic-cohort ML models for research "
        "and educational decision support only. It is NOT a clinically validated diagnosis or pregnancy prediction.",
        styles["Italic"],
    ))
    doc.build(elems)
    if os.path.exists(chart_tmp):
        try:
            os.remove(chart_tmp)
        except OSError:
            pass
    return output_path


def generate_pdf_report(assessment: dict) -> str:
    output_path = os.path.join(config.REPORT_DIR, f"fertility_report_{assessment['id']}.pdf")
    if HAS_REPORTLAB:
        return _generate_with_reportlab(assessment, output_path)
    return _generate_with_matplotlib(assessment, output_path)
