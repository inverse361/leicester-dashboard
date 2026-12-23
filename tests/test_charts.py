import pandas as pd

from src.charts import league_bars
from src.config import LEICESTER_ID
from src.database import run_measure
from src.pitch import ZONE_WIDTH, danger_zone_map, entry_zone_map


def test_league_bars_show_values_from_zero():
    frame = pd.DataFrame({"team": ["A", "B"], "team_id": [1, 22], "value": [4.0, 8.0]})
    figure = league_bars(frame)
    bars = figure.data[0]
    assert list(bars.x) == [4, 6, 8]
    assert max(bars.base) < 0.001
    assert figure.layout.xaxis.range[1] > 8 + max(bars.base)


def zone_opacities(figure):
    return {(int(s.x0 // ZONE_WIDTH), int(s.y0 // 26)): s.opacity for s in figure.layout.shapes if s.fillcolor}


def test_every_zone_is_coloured_and_higher_value_is_stronger(connection):
    maps = {"danger_zones": danger_zone_map, "conceded_entries": lambda zones: entry_zone_map(zones, "")}
    for name, draw in maps.items():
        frame = run_measure(connection, name)
        zones = frame[(frame["team_id"] == LEICESTER_ID) & (frame["scope"] == "all")].sort_values("value")
        opacities = zone_opacities(draw(zones))
        assert len(opacities) == len(zones)
        ordered = [opacities[(row.zone_column, row.zone_row)] for row in zones.itertuples()]
        assert ordered == sorted(ordered)
