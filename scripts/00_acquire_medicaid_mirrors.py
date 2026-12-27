"""Step 1: Acquire Official CMS Medicaid Spending by Drug Data via Unblocked Public Mirror.

Why this script exists:
- Direct requests to data.cms.gov from Indian IP ranges currently return an HTTP 403
  Access Denied block.
- To proceed legitimately using public mirrors, this script downloads:
  1. Official unmodified CMS "Medicaid Spending by Drug" (2020 to 2024) compressed CSV
     from Hugging Face (Nason/cms-drug-spending-database: sources/medicaid.csv.gz),
     decompresses it to CSV, and verifies its SHA-256 hash against the manifest.
  2. The repository DICTIONARY.md and release-manifest.json for full source provenance.
- It also creates the Project 2 sub-folders if they do not exist yet.
"""

import gzip
import hashlib
import json
from pathlib import Path
import shutil
import urllib.request


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
STAR_SCHEMA_DIR = PROCESSED_DIR / "powerbi_star_schema"
SQL_OUTPUTS_DIR = PROCESSED_DIR / "sql_outputs"
SQL_DIR = PROJECT_ROOT / "sql"
VIZ_DIR = PROJECT_ROOT / "visualizations"
REPORTS_DIR = PROJECT_ROOT / "reports"
POWERBI_DIR = PROJECT_ROOT / "powerbi"

HF_BASE = "https://huggingface.co/datasets/Nason/cms-drug-spending-database/resolve/main"
USER_AGENT = "medicaid-pharma-brand-analytics-setup/1.0"


def ensure_directories() -> None:
    """Create the standard Project 2 folder layout."""
    for folder in [
        RAW_DIR,
        PROCESSED_DIR,
        STAR_SCHEMA_DIR,
        SQL_OUTPUTS_DIR,
        SQL_DIR,
        VIZ_DIR,
        REPORTS_DIR,
        POWERBI_DIR,
    ]:
        folder.mkdir(parents=True, exist_ok=True)


def download_file(url: str, dest: Path) -> int:
    """Download a file atomically and return its byte size."""
    tmp_path = dest.with_suffix(dest.suffix + ".tmp")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=120) as resp, open(tmp_path, "wb") as out:
        shutil.copyfileobj(resp, out, length=1024 * 256)
    tmp_path.replace(dest)
    return dest.stat().st_size


def sha256_file(path: Path) -> str:
    """Compute SHA-256 hex digest for a local file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 256)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ensure_directories()

    manifest_path = RAW_DIR / "cms_mirror_release_manifest.json"
    dict_path = RAW_DIR / "CMS_MIRROR_DICTIONARY.md"
    gz_path = RAW_DIR / "medicaid_spending_by_drug_2020_2024.csv.gz"
    csv_path = RAW_DIR / "cms_medicaid_spending_by_drug_2020_2024.csv"

    print("Step 1/3: Downloading CMS mirror metadata and data dictionary...")
    for url, dest in [
        (f"{HF_BASE}/release-manifest.json", manifest_path),
        (f"{HF_BASE}/DICTIONARY.md", dict_path),
    ]:
        size = download_file(url, dest)
        print(f"  [OK] {dest.name} ({size:,} bytes)")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    med_meta = manifest["sources"]["files"]["medicaid"]
    expected_sha = med_meta["sha256"]
    expected_bytes = med_meta["bytes"]
    expected_rows = med_meta["rows"]

    print("Step 2/3: Downloading Medicaid Spending by Drug (2020 to 2024) CSV archive...")
    gz_size = download_file(f"{HF_BASE}/sources/medicaid.csv.gz", gz_path)
    print(f"  [OK] {gz_path.name} ({gz_size:,} bytes compressed)")

    print("Step 3/3: Decompressing CSV and verifying official SHA-256 checksum...")
    tmp_csv = csv_path.with_suffix(".csv.tmp")
    with gzip.open(gz_path, "rb") as f_in, open(tmp_csv, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out, length=1024 * 256)
    tmp_csv.replace(csv_path)

    actual_bytes = csv_path.stat().st_size
    actual_sha = sha256_file(csv_path)
    if actual_bytes != expected_bytes or actual_sha != expected_sha:
        raise RuntimeError(
            f"Checksum/size verification failed: got {actual_bytes} bytes ({actual_sha}), "
            f"expected {expected_bytes} bytes ({expected_sha})"
        )

    print(f"  [OK] {csv_path.name} verified ({actual_bytes:,} bytes, {expected_rows:,} data rows)")
    print(f"  [OK] SHA-256 matches manifest: {actual_sha}")
    print(f"  [OK] Source CMS URL in manifest: {med_meta['url']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
