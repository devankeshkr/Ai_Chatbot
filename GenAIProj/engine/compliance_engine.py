from config import PF_RATE, PF_WAGE_CEILING, ESI_RATE, ESI_THRESHOLD, MIN_WAGE_DEFAULT
from engine.calculation_engine import calculate_pf_wage

def run_compliance(data):
    issues = []

    pf_wage = calculate_pf_wage(data.basic, data.da, data.gross)
    expected_pf = pf_wage * PF_RATE

    if data.basic < 0.5 * data.gross:
        issues.append("Basic less than 50% of gross (New Wage Code risk).")

    

    if data.basic > PF_WAGE_CEILING and data.pf > PF_WAGE_CEILING * PF_RATE:
        issues.append("PF exceeds statutory ceiling.")

    if data.gross < MIN_WAGE_DEFAULT:
        issues.append("Below minimum wage.")

    if data.gross <= ESI_THRESHOLD:
        expected_esi = data.gross * ESI_RATE
        if abs(data.esi - expected_esi) > 20:
            issues.append("ESI mismatch.")

    return issues if issues else ["Compliant"]
