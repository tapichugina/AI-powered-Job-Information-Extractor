import json
from pathlib import Path


def load_dataset(path: str | Path) -> list[dict]:
    with open(path, encoding="utf-8") as file:
        data = []

        for line in file:
            if line.strip():
                parsed_line = json.loads(line)
                data.append(parsed_line)
    return data