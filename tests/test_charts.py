import pandas as pd

from src.ball import legend_ball_style, legend_balls, rgb
from src.charts import league_bars, without_zoom, xg_race
from src.components import strip_position
from src.config import LEICESTER_ID
from src.database import run_measure
from src.pitch import ZONE_WIDTH, danger_zone_map, entry_zone_map, shot_map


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


def test_every_goal_has_a_ball(connection):
    shots = run_measure(connection, "match_shots", {"match_id": 3754290})
    own, rival = shots[shots["team_id"] == LEICESTER_ID], shots[shots["team_id"] != LEICESTER_ID]
    for draw in (shot_map, xg_race):
        assert len(draw(own, rival, "Manchester City").layout.images) == 4


def test_legend_uses_the_same_ball_as_the_chart(connection):
    shots = run_measure(connection, "match_shots", {"match_id": 3754290})
    own, rival = shots[shots["team_id"] == LEICESTER_ID], shots[shots["team_id"] != LEICESTER_ID]
    for draw in (shot_map, xg_race):
        goals = [trace.marker for trace in draw(own, rival, "Manchester City").data if "goal" in (trace.name or "")]
        assert len(goals) == 2
        for marker in goals:
            assert f'fill: {rgb(marker.color)}"][style*="stroke: {rgb(marker.line.color)}"' in legend_ball_style()
            assert marker.line.color in legend_balls()


def test_charts_cannot_be_zoomed(connection):
    zones = run_measure(connection, "danger_zones")
    figure = without_zoom(danger_zone_map(zones[(zones["team_id"] == LEICESTER_ID) & (zones["scope"] == "all")]))
    assert figure.layout.dragmode is False
    assert figure.layout.xaxis.fixedrange and figure.layout.yaxis.fixedrange


def test_strip_puts_higher_places_further_right(connection):
    for name, lower_is_better in (("time_to_shot", True), ("counter_attacks", False), ("ppda", True)):
        frame = run_measure(connection, name)
        frame = frame[frame["scope"] == "all"].sort_values("league_rank")
        values = frame["value"].tolist()
        spots = [strip_position(value, values, lower_is_better) for value in values]
        assert len(spots) == 20
        assert spots == sorted(spots, reverse=True)
