def percentage_change(old, new):
    if old == 0:
        return 0
    return round(((new - old) / old) * 100, 2)

def analyze_impact(old_data, new_data):
    return {
        "basic_change_%": percentage_change(old_data.basic, new_data.basic),
        "gross_change_%": percentage_change(old_data.gross, new_data.gross),
        "pf_change_%": percentage_change(old_data.pf, new_data.pf),
        "billing_rate_change_%": percentage_change(
            old_data.billing_rate, new_data.billing_rate
        )
    }
