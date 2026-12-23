import json
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from src.config import PARQUET_DIR, RAW_DIR

RED_CARDS = ("Red Card", "Second Yellow")
DETAIL_KEYS = {"Goal Keeper": "goalkeeper", "Ball Receipt*": "ball_receipt", "50/50": "50_50"}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def name_of(value):
    return value.get("name") if isinstance(value, dict) else value


def id_of(value):
    return value.get("id") if isinstance(value, dict) else None


def seconds_from_timestamp(timestamp):
    hours, minutes, seconds = timestamp.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def seconds_from_clock(clock):
    minutes, seconds = clock.split(":")
    return int(minutes) * 60 + int(seconds)


def point(location):
    if not location:
        return None, None
    return location[0], location[1]


def details_of(event):
    type_name = event["type"]["name"]
    key = DETAIL_KEYS.get(type_name, type_name.lower().replace(" ", "_"))
    return event.get(key, {})


def flatten_event(event, match_id):
    details = details_of(event)
    x, y = point(event.get("location"))
    end_x, end_y = point(details.get("end_location"))
    return {
        "match_id": match_id,
        "event_id": event["id"],
        "event_index": event["index"],
        "period": event["period"],
        "second_in_period": seconds_from_timestamp(event["timestamp"]),
        "minute": event["minute"],
        "second": event["second"],
        "duration": event.get("duration"),
        "event_type": event["type"]["name"],
        "possession": event["possession"],
        "possession_team_id": event["possession_team"]["id"],
        "play_pattern": event["play_pattern"]["name"],
        "team_id": event["team"]["id"],
        "player_id": id_of(event.get("player")),
        "position": name_of(event.get("position")),
        "x": x,
        "y": y,
        "end_x": end_x,
        "end_y": end_y,
        "outcome": name_of(details.get("outcome")),
        "sub_type": name_of(details.get("type")),
        "body_part": name_of(details.get("body_part")),
        "xg": details.get("statsbomb_xg"),
        "recipient_id": id_of(details.get("recipient")),
        "replacement_id": id_of(details.get("replacement")),
        "recovery_failure": bool(details.get("recovery_failure", False)),
        "is_offensive": bool(details.get("offensive", False)),
        "is_cross": bool(details.get("cross", False)),
        "is_through_ball": bool(details.get("through_ball", False)),
        "is_shot_assist": bool(details.get("shot_assist", False)),
        "is_goal_assist": bool(details.get("goal_assist", False)),
        "under_pressure": bool(event.get("under_pressure", False)),
    }


def read_match_events(match_id):
    events = read_json(RAW_DIR / "events" / f"{match_id}.json")
    return pd.DataFrame([flatten_event(event, match_id) for event in events])


def flatten_match(match):
    return {
        "match_id": match["match_id"],
        "match_date": match["match_date"],
        "match_week": match["match_week"],
        "home_team_id": match["home_team"]["home_team_id"],
        "home_team": match["home_team"]["home_team_name"],
        "away_team_id": match["away_team"]["away_team_id"],
        "away_team": match["away_team"]["away_team_name"],
        "home_score": match["home_score"],
        "away_score": match["away_score"],
    }


def clean_name(name):
    return name.replace("''", "'") if name else None


def sent_off_second(cards):
    red_cards = [card for card in cards if card["card_type"] in RED_CARDS]
    return seconds_from_clock(red_cards[0]["time"]) if red_cards else None


def flatten_player(match_id, team, player):
    return {
        "match_id": match_id,
        "team_id": team["team_id"],
        "player_id": player["player_id"],
        "player_name": clean_name(player["player_nickname"] or player["player_name"]),
        "full_name": clean_name(player["player_name"]),
        "jersey_number": player["jersey_number"],
        "sent_off_second": sent_off_second(player["cards"]),
    }


def flatten_stint(match_id, team, player, stint):
    return {
        "match_id": match_id,
        "team_id": team["team_id"],
        "player_id": player["player_id"],
        "position": stint["position"],
        "from_second": seconds_from_clock(stint["from"]),
        "to_second": seconds_from_clock(stint["to"]) if stint["to"] else None,
        "from_period": stint["from_period"],
        "to_period": stint["to_period"],
        "start_reason": stint["start_reason"],
        "end_reason": stint["end_reason"],
    }


def read_lineups(match_ids):
    players, stints = [], []
    for match_id in match_ids:
        for team in read_json(RAW_DIR / "lineups" / f"{match_id}.json"):
            for player in team["lineup"]:
                players.append(flatten_player(match_id, team, player))
                for stint in player["positions"]:
                    stints.append(flatten_stint(match_id, team, player, stint))
    return pd.DataFrame(players), pd.DataFrame(stints)


def read_all_events(match_ids):
    with ProcessPoolExecutor() as pool:
        frames = list(pool.map(read_match_events, match_ids, chunksize=8))
    return pd.concat(frames, ignore_index=True)


def save(frame, name):
    path = PARQUET_DIR / f"{name}.parquet"
    frame.to_parquet(path, index=False)
    print(f"{name}: {len(frame)} wierszy, {path.stat().st_size / 1e6:.1f} MB")


def main():
    PARQUET_DIR.mkdir(parents=True, exist_ok=True)
    matches = pd.DataFrame([flatten_match(match) for match in read_json(RAW_DIR / "matches.json")])
    match_ids = matches["match_id"].tolist()
    players, stints = read_lineups(match_ids)
    save(matches, "matches")
    save(players, "players")
    save(stints, "stints")
    save(read_all_events(match_ids), "events")


if __name__ == "__main__":
    main()
