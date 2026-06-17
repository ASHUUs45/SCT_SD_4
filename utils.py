"""
utils.py — CSV export and cross-platform file helpers.
"""

import csv
import os
import platform
import subprocess
from datetime import datetime
from pathlib import Path


def default_csv_path() -> str:
    """Return a timestamped default CSV filename on the Desktop (or cwd)."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    desktop = Path.home() / "Desktop"
    folder = desktop if desktop.exists() else Path.cwd()
    return str(folder / f"scraped_products_{timestamp}.csv")


def export_csv(products: list[dict], filepath: str) -> int:
    """
    Write products to a CSV file.

    Returns the number of rows written.
    Raises OSError on write failure.
    """
    if not products:
        raise ValueError("No products to export.")

    fieldnames = ["Name", "Price", "Rating"]
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(products)

    return len(products)


def open_file(filepath: str) -> None:
    """Open a file with the OS default application."""
    system = platform.system()
    try:
        if system == "Windows":
            os.startfile(filepath)  # noqa: S606
        elif system == "Darwin":
            subprocess.Popen(["open", filepath])
        else:
            subprocess.Popen(["xdg-open", filepath])
    except Exception as exc:  # noqa: BLE001
        raise OSError(f"Could not open file: {exc}") from exc


def validate_url(url: str) -> str:
    """
    Normalise and lightly validate a URL string.
    Returns the cleaned URL or raises ValueError.
    """
    url = url.strip()
    if not url:
        raise ValueError("URL cannot be empty.")
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url
