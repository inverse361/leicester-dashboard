import pandas as pd

from src.charts import league_bars


def test_league_bars_show_values_from_zero():
    frame = pd.DataFrame({"team": ["A", "B"], "team_id": [1, 22], "value": [4.0, 8.0]})
    figure = league_bars(frame)
    bars = figure.data[0]
    assert list(bars.x) == [4, 6, 8]
    assert max(bars.base) < 0.001
    assert figure.layout.xaxis.range[1] > 8 + max(bars.base)
