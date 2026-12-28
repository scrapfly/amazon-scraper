"""Print the shape of one local JSON example without sending a request."""

import json
from pathlib import Path


class Example:
    PATH = Path(__file__).with_name("results") / "product.json"
    REQUIRED = ["asin", "name"]

    @classmethod
    def fields(cls, payload: object) -> list[str]:
        if isinstance(payload, list):
            if not payload:
                raise ValueError("Empty example")

            payload = payload[0]

        if not isinstance(payload, dict) or not payload:
            raise ValueError("Expected a JSON object or a nonempty array of objects")

        for key in cls.REQUIRED:
            if key not in payload:
                raise ValueError(f"Missing field {key}")

        return sorted(payload)


if __name__ == "__main__":
    data = json.loads(Example.PATH.read_text(encoding="utf-8"))
    print(json.dumps(Example.fields(data)))
