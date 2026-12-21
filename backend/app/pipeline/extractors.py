import io
import json
import re
from pathlib import Path
from typing import Any, Dict, List
import pandas as pd
from bs4 import BeautifulSoup
from pypdf import PdfReader


def extract_from_json_bytes(raw_bytes: bytes) -> List[Dict[str, Any]]:
    data = json.loads(raw_bytes.decode("utf-8", errors="ignore"))
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("hospitalList", "records", "data", "items", "results"):
            if isinstance(data.get(key), list):
                return data[key]
        return [data]
    return []


def extract_from_csv_bytes(raw_bytes: bytes) -> List[Dict[str, Any]]:
    df = pd.read_csv(io.BytesIO(raw_bytes))
    df = df.fillna("")
    return df.to_dict(orient="records")


def extract_from_excel_bytes(raw_bytes: bytes, sheet_name: int | str = 0) -> List[Dict[str, Any]]:
    df = pd.read_excel(io.BytesIO(raw_bytes), sheet_name=sheet_name, engine="openpyxl")
    df = df.fillna("")
    return df.to_dict(orient="records")


def extract_tables_from_html(html_text: str) -> List[List[str]]:
    soup = BeautifulSoup(html_text, "lxml")
    rows: List[List[str]] = []
    for tr in soup.find_all("tr"):
        cells = [re.sub(r"\s+", " ", td.get_text(" ", strip=True)) for td in tr.find_all(["td", "th"])]
        if any(cells):
            rows.append(cells)
    return rows


def extract_text_from_pdf_bytes(raw_bytes: bytes, max_pages: int = 30) -> List[str]:
    reader = PdfReader(io.BytesIO(raw_bytes))
    pages: List[str] = []
    for page in reader.pages[:max_pages]:
        txt = page.extract_text() or ""
        if txt.strip():
            pages.append(txt)
    return pages


def save_raw_snapshot(filename: str, content: bytes, directory: str = "data/raw_downloads") -> Path:
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    target = path / filename
    target.write_bytes(content)
    return target
