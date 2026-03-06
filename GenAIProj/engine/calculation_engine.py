from config import PF_RATE

def calculate_pf_wage(basic: float, da: float, gross: float) -> float:
    # New Wage Code: PF is at least 50% of gross
    return max(basic + da, 0.5 * gross)

def calculate_pf(pf_wage: float) -> float:
    return pf_wage * PF_RATE
