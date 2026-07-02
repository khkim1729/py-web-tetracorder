from __future__ import annotations

from pathlib import Path
from urllib.request import urlretrieve


ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = ROOT / "data" / "mars_crism_sources"

SAMPLES = [
    {
        "folder": "pds_hrs00002847_if173j_mtr3",
        "source_name": "PDS Geosciences",
        "product_id": "hrs00002847_07_if173j_mtr3",
        "base_url": "https://pds-geosciences.wustl.edu/mro/mro-m-crism-5-rdr-mptargeted-v1/mrocr_4001/mtrdr/2006/2006_273/hrs00002847",
    },
    {
        "folder": "ode_hrs00002f45_if174j_mtr3",
        "source_name": "Mars ODE",
        "product_id": "hrs00002f45_07_if174j_mtr3",
        "base_url": "https://pds-geosciences.wustl.edu/mro/mro-m-crism-5-rdr-mptargeted-v1/mrocr_4001/mtrdr/2006/2006_314/hrs00002f45",
    },
    {
        "folder": "jhu_hrs00002f4d_if174j_mtr3",
        "source_name": "Johns Hopkins CRISM",
        "product_id": "hrs00002f4d_07_if174j_mtr3",
        "base_url": "https://pds-geosciences.wustl.edu/mro/mro-m-crism-5-rdr-mptargeted-v1/mrocr_4001/mtrdr/2006/2006_314/hrs00002f4d",
    },
    {
        "folder": "pds_hrs00003b3c_if173j_mtr3",
        "source_name": "PDS Geosciences",
        "product_id": "hrs00003b3c_07_if173j_mtr3",
        "base_url": "https://pds-geosciences.wustl.edu/mro/mro-m-crism-5-rdr-mptargeted-v1/mrocr_4001/mtrdr/2007/2007_002/hrs00003b3c",
    },
    {
        "folder": "ode_hrs00003cbc_if173j_mtr3",
        "source_name": "Mars ODE",
        "product_id": "hrs00003cbc_07_if173j_mtr3",
        "base_url": "https://pds-geosciences.wustl.edu/mro/mro-m-crism-5-rdr-mptargeted-v1/mrocr_4001/mtrdr/2007/2007_007/hrs00003cbc",
    },
    {
        "folder": "jhu_hrs00003e82_if177j_mtr3",
        "source_name": "Johns Hopkins CRISM",
        "product_id": "hrs00003e82_07_if177j_mtr3",
        "base_url": "https://pds-geosciences.wustl.edu/mro/mro-m-crism-5-rdr-mptargeted-v1/mrocr_4001/mtrdr/2007/2007_014/hrs00003e82",
    },
    {
        "folder": "pds_hrs00003e89_if173j_mtr3",
        "source_name": "PDS Geosciences",
        "product_id": "hrs00003e89_07_if173j_mtr3",
        "base_url": "https://pds-geosciences.wustl.edu/mro/mro-m-crism-5-rdr-mptargeted-v1/mrocr_4001/mtrdr/2007/2007_014/hrs00003e89",
    },
    {
        "folder": "pds_hrl00003e81_if181j_mtr3",
        "source_name": "PDS Geosciences",
        "product_id": "hrl00003e81_07_if181j_mtr3",
        "base_url": "https://pds-geosciences.wustl.edu/mro/mro-m-crism-5-rdr-mptargeted-v1/mrocr_4001/mtrdr/2007/2007_014/hrl00003e81",
    },
    {
        "folder": "ode_hrl00003e59_if183j_mtr3",
        "source_name": "Mars ODE",
        "product_id": "hrl00003e59_07_if183j_mtr3",
        "base_url": "https://pds-geosciences.wustl.edu/mro/mro-m-crism-5-rdr-mptargeted-v1/mrocr_4001/mtrdr/2007/2007_014/hrl00003e59",
    },
    {
        "folder": "ode_frt00003c9e_if165j_mtr3",
        "source_name": "Mars ODE",
        "product_id": "frt00003c9e_07_if165j_mtr3",
        "base_url": "https://pds-geosciences.wustl.edu/mro/mro-m-crism-5-rdr-mptargeted-v1/mrocr_4001/mtrdr/2007/2007_007/frt00003c9e",
    },
    {
        "folder": "jhu_frt00003e6a_if164j_mtr3",
        "source_name": "Johns Hopkins CRISM",
        "product_id": "frt00003e6a_07_if164j_mtr3",
        "base_url": "https://pds-geosciences.wustl.edu/mro/mro-m-crism-5-rdr-mptargeted-v1/mrocr_4001/mtrdr/2007/2007_014/frt00003e6a",
    },
    {
        "folder": "jhu_frt00003e92_if164j_mtr3",
        "source_name": "Johns Hopkins CRISM",
        "product_id": "frt00003e92_07_if164j_mtr3",
        "base_url": "https://pds-geosciences.wustl.edu/mro/mro-m-crism-5-rdr-mptargeted-v1/mrocr_4001/mtrdr/2007/2007_014/frt00003e92",
    },
]


def download_file(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        print(f"skip  {dest}")
        return
    print(f"get   {url}")
    urlretrieve(url, dest)
    print(f"saved {dest} ({dest.stat().st_size} bytes)")


def main() -> None:
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    for sample in SAMPLES:
        folder = DATA_ROOT / sample["folder"]
        product_id = sample["product_id"]
        print(f"\n== {sample['source_name']} :: {product_id} ==")
        for suffix in (".hdr", ".img", ".xml"):
            url = f"{sample['base_url']}/{product_id}{suffix}"
            dest = folder / f"{product_id}{suffix}"
            download_file(url, dest)


if __name__ == "__main__":
    main()
