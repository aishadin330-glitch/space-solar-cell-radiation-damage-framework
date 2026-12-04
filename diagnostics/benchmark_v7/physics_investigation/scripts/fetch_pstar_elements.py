"""Fetch NIST PSTAR (SRD 124) proton stopping-power tables of the elements needed for Bragg additivity (public web results page).
Writes references/pstar_elements/pstar_<name>.csv in the same layout as data/reference/pstar_*.csv. Run once; no other script touches the network."""
import re, subprocess, sys
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "references" / "pstar_elements"
OUT.mkdir(parents=True, exist_ok=True)
MAT = {"H": "001", "C_graphite": "906", "N": "007", "O": "008", "Si": "014", "Ar": "018", "Mo": "042", "Sn": "050", "Xe": "054", "Pb": "082", "Au": "079"}
for name, no in MAT.items():
    html = subprocess.run(["curl", "-s", "-m", "60", "-F", "prog=PSTAR", "-F", f"matno={no}", "-F", "Energies=", "-F", "ShowDefault=on", "-F", "GraphType=None", "https://physics.nist.gov/cgi-bin/Star/ap_table.pl"],
                          capture_output=True, text=True, check=True).stdout
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S | re.I):
        cells = [re.sub(r"<[^>]+>|&nbsp;", "", c).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S | re.I)]
        if len(cells) >= 6 and re.match(r"^[0-9.]+E[+-][0-9]+$", cells[0]):
            rows.append(cells[:6] + ([cells[6]] if len(cells) > 6 else [""]))
    title = re.search(r"<h2>([A-Z][^<]*)</h2>\s*<form", html)
    if len(rows) < 100:
        sys.exit(f"{name}: only {len(rows)} rows parsed")
    (OUT / f"pstar_{name}.csv").write_text(f"# NIST PSTAR (SRD 124) '{title.group(1) if title else name}', matno {no}; fetched from https://physics.nist.gov/cgi-bin/Star/ap_table.pl (results page); MeV cm2/g, g/cm2\n"
                                           "energy_MeV,electronic,nuclear,total,csda_g_cm2,projected_g_cm2,detour\n" + "\n".join(",".join(r) for r in rows) + "\n", encoding="utf-8")
    print(name, no, len(rows), rows[0][:4], rows[-1][:4])
