import os

import requests
from azure.storage.blob import BlobServiceClient, ContentSettings
from dotenv import load_dotenv

from list_github_files import get_csv_files, github_headers

load_dotenv()

AZURE_STORAGE_CONNECTION_STRING = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
BRONZE_CONTAINER = os.getenv("BRONZE_CONTAINER", "bronze")


def download_file(file: dict) -> bytes:
    response = requests.get(file["download_url"], headers=github_headers(), timeout=60)
    response.raise_for_status()
    return response.content


def main() -> None:
    if not AZURE_STORAGE_CONNECTION_STRING:
        raise RuntimeError("AZURE_STORAGE_CONNECTION_STRING is missing from .env")

    files = get_csv_files()
    print(f"Found {len(files)} CSV files")

    blob_service = BlobServiceClient.from_connection_string(
        AZURE_STORAGE_CONNECTION_STRING
    )
    container = blob_service.get_container_client(BRONZE_CONTAINER)

    for file in files:
        file_name = file["name"]
        container.upload_blob(
            name=f"Adventure_Data/{file_name}",
            data=download_file(file),
            overwrite=True,
            content_settings=ContentSettings(content_type="text/csv"),
        )
        print("Uploaded:", file_name)

    print("Done")


if __name__ == "__main__":
    main()
