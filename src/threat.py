import numpy as np

from src.config import XT_MAX_STEPS, XT_TOLERANCE


def zone_values(zones, transitions):
    moves = np.zeros((len(zones), len(zones)))
    moves[transitions["start_zone"], transitions["end_zone"]] = transitions["probability"]
    from_shots = (zones["shot_probability"] * zones["xg_per_shot"]).to_numpy()
    values = np.zeros(len(zones))
    for _ in range(XT_MAX_STEPS):
        previous, values = values, from_shots + moves @ values
        if np.abs(values - previous).max() < XT_TOLERANCE:
            break
    return zones[["zone", "zone_column", "zone_row"]].assign(value=values)
