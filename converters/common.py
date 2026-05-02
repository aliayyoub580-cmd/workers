"""Shared helpers for worker converters."""

from __future__ import annotations

import csv
import os
import shutil
import subprocess
from pathlib import Path


def output_path_with_extension(input_path: str, extension: str) -> str:
    base = os.path.splitext(input_path)[0]
    return base + extension


def run_libreoffice_convert(input_path: str, output_format: str, timeout: int = 300) -> str:
    """Convert a file using LibreOffice headless and return the expected output path."""
    input_path = os.path.abspath(input_path)
    output_dir = os.path.dirname(input_path)
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    expected_output = os.path.join(output_dir, base_name + "." + output_format.lstrip("."))

    # Prefer common executable names across platforms: soffice (LibreOffice), libreoffice
    candidates = ["soffice", "libreoffice", "soffice.exe", "libreoffice.exe"]
    exe = None
    for c in candidates:
        path = shutil.which(c)
        if path:
            exe = path
            break

    # Fallback to common Windows install locations when PATH is not configured
    if not exe:
        windows_candidates = [
            r"C:\Program Files\LibreOffice\program\soffice.exe",
            r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
        ]
        for path in windows_candidates:
            if os.path.exists(path):
                exe = path
                break

    if not exe:
        raise FileNotFoundError("LibreOffice executable not found (tried: soffice, libreoffice). Install LibreOffice or ensure it's in PATH.")

    cmd = [exe, "--headless", "--convert-to", output_format.lstrip("."), "--outdir", output_dir, input_path]

    result = subprocess.run(cmd, capture_output=True, timeout=timeout)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode("utf-8", errors="ignore") or result.stdout.decode("utf-8", errors="ignore"))

    if not os.path.exists(expected_output):
        raise FileNotFoundError(f"Expected output file not created: {expected_output}")

    return expected_output


def run_docx2pdf_convert(input_path: str) -> str:
    """Try to convert using docx2pdf (Windows + MS Word). Returns output path on success."""
    try:
        from docx2pdf import convert
    except Exception:
        raise FileNotFoundError("docx2pdf not installed")

    input_path = os.path.abspath(input_path)
    output_path = os.path.splitext(input_path)[0] + ".pdf"
    try:
        # docx2pdf.convert accepts (input, output)
        convert(input_path, output_path)
    except Exception as e:
        raise RuntimeError(f"docx2pdf conversion failed: {e}")

    if not os.path.exists(output_path):
        raise FileNotFoundError(f"docx2pdf did not create expected output: {output_path}")

    return output_path


def ensure_parent_dir(filepath: str) -> None:
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)


def safe_read_text(filepath: str) -> str:
    with open(filepath, "r", encoding="utf-8", errors="ignore") as handle:
        return handle.read()
