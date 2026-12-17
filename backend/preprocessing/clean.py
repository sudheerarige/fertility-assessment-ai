"""
Data cleaning, physiological bounds validation, and median imputation for missing clinical values.
"""
from typing import Dict, List, Optional, Tuple
from preprocessing.encode import CATEGORY_MAPS, NUMERIC_BOUNDS


def clean_and_validate_payload(
    payload: dict,
    expected_fields: list,
    medians: Optional[Dict[str, float]] = None,
) -> Tuple[dict, List[str], List[str]]:
    """
    Cleans raw form payload, checks physiological bounds for numeric biomarkers,
    and imputes missing numeric fields using cohort medians rather than silent 0.0.

    Returns: (cleaned_dict, validation_errors, imputed_fields)
    """
    cleaned = {}
    errors: List[str] = []
    imputed: List[str] = []
    medians = medians or {}

    for key, value in payload.items():
        if isinstance(value, str):
            value = value.strip()
            if value == "":
                value = None
        cleaned[key] = value

    for field in expected_fields:
        if field in CATEGORY_MAPS:
            val = cleaned.get(field)
            if val is None:
                # Default categorical to reference baseline (0)
                cleaned[field] = 0
                imputed.append(field)
            elif isinstance(val, bool):
                cleaned[field] = 1 if val else 0
            elif isinstance(val, (int, float)):
                cleaned[field] = int(val)
            else:
                s = str(val).strip().lower()
                if s not in CATEGORY_MAPS[field]:
                    allowed = ", ".join(CATEGORY_MAPS[field].keys())
                    errors.append(f"Invalid value '{val}' for {field}. Expected one of: {allowed}.")
                else:
                    cleaned[field] = CATEGORY_MAPS[field][s]
            continue

        # Numeric field
        raw = cleaned.get(field)
        if raw is None:
            fallback = float(medians.get(field, 0.0))
            cleaned[field] = fallback
            imputed.append(field)
            continue

        try:
            num = float(raw)
        except (ValueError, TypeError):
            errors.append(f"Field '{field}' must be a valid number (received '{raw}').")
            continue

        if field in NUMERIC_BOUNDS:
            lo, hi, unit = NUMERIC_BOUNDS[field]
            if num < lo or num > hi:
                errors.append(f"Field '{field}' ({num} {unit}) is outside physiological range [{lo}, {hi}].")
                continue

        cleaned[field] = num

    return cleaned, errors, imputed
