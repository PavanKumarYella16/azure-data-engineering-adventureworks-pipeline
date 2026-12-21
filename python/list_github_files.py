import os

import requests
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_API_URL = os.getenv(
    "GITHUB_API_URL",
    "https://api.github.com/repos/<owner>/<private-data-repo>/contents/<data-folder>?ref=main",
)


def github_headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "AdventureWorks-Ingestion",
    }


def get_csv_files() -> list[dict]:
    response = requests.get(GITHUB_API_URL, headers=github_headers(), timeout=30)
    print("Status code:", response.status_code)
    response.raise_for_status()
    return [
        item
        for item in response.json()
        if item.get("type") == "file" and item.get("name", "").lower().endswith(".csv")
    ]


if __name__ == "__main__":
    print("CSV files found:")
    for file in get_csv_files():
        print("-", file["name"])
