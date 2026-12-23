import json
import time
from concurrent.futures import ThreadPoolExecutor

import requests

from src.config import (
    BASE_URL,
    COMPETITION_ID,
    DOWNLOAD_ATTEMPTS,
    DOWNLOAD_TIMEOUT,
    DOWNLOAD_WORKERS,
    RAW_DIR,
    SEASON_ID,
)


def fetch(url):
    for attempt in range(1, DOWNLOAD_ATTEMPTS + 1):
        try:
            response = requests.get(url, timeout=DOWNLOAD_TIMEOUT)
            response.raise_for_status()
            response.json()
            return response.content
        except (requests.RequestException, ValueError):
            if attempt == DOWNLOAD_ATTEMPTS:
                raise
            time.sleep(2 ** attempt)


def download_file(url, path):
    if path.exists():
        return "skipped"
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(".tmp")
    temporary_path.write_bytes(fetch(url))
    temporary_path.replace(path)
    return "downloaded"


def download_matches():
    path = RAW_DIR / "matches.json"
    download_file(f"{BASE_URL}/matches/{COMPETITION_ID}/{SEASON_ID}.json", path)
    return json.loads(path.read_text(encoding="utf-8"))


def build_tasks(matches):
    tasks = []
    for match in matches:
        match_id = match["match_id"]
        for kind in ("events", "lineups"):
            url = f"{BASE_URL}/{kind}/{match_id}.json"
            tasks.append((url, RAW_DIR / kind / f"{match_id}.json"))
    return tasks


def main():
    matches = download_matches()
    tasks = build_tasks(matches)
    print(f"Mecze: {len(matches)}, pliki do sprawdzenia: {len(tasks)}")
    with ThreadPoolExecutor(max_workers=DOWNLOAD_WORKERS) as pool:
        results = list(pool.map(lambda task: download_file(*task), tasks))
    print(f"Pobrane: {results.count('downloaded')}, pominiete: {results.count('skipped')}")


if __name__ == "__main__":
    main()
