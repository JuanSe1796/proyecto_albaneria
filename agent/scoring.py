from config.settings import SCORING_RULES, COVERAGE_ZONES


def score_lead(lead_data: dict) -> tuple[str, int, list[str]]:
    """
    Returns (label, total_points, reasons).
    label: 'caliente' | 'tibio' | 'frío'
    All thresholds and point values come from config/settings.py.
    """
    points = 0
    reasons = []

    presupuesto = lead_data.get("presupuesto")
    budget_scores = SCORING_RULES["presupuesto"]
    if presupuesto and presupuesto in budget_scores:
        pts = budget_scores[presupuesto]
        points += pts
        if pts > 0:
            reasons.append(f"Presupuesto ({presupuesto}): +{pts} pts")

    urgencia = lead_data.get("urgencia")
    urgencia_scores = SCORING_RULES["urgencia"]
    if urgencia and urgencia in urgencia_scores:
        pts = urgencia_scores[urgencia]
        points += pts
        if pts > 0:
            reasons.append(f"Urgencia ({urgencia}): +{pts} pts")

    if lead_data.get("tipo_reforma"):
        pts = SCORING_RULES["tipo_reforma_definido"]
        points += pts
        reasons.append(f"Tipo de reforma definido: +{pts} pts")

    ubicacion = (lead_data.get("ubicacion") or "").lower()
    if ubicacion and any(z.lower() in ubicacion for z in COVERAGE_ZONES):
        pts = SCORING_RULES["zona_cobertura"]
        points += pts
        reasons.append(f"Zona con cobertura: +{pts} pts")

    thresholds = SCORING_RULES["thresholds"]
    if points >= thresholds["caliente"]:
        label = "caliente"
    elif points >= thresholds["tibio"]:
        label = "tibio"
    else:
        label = "frío"

    return label, points, reasons
