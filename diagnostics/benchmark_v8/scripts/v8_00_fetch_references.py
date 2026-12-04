"""Fetch independent reference data (network, run once):
 (1) NIST PSTAR compound tables used to test Bragg additivity and the iodine proxy (references/pstar_compounds/),
 (2) the ICRU Report 49 proton electronic-stopping 5-parameter elemental fits as coded in Geant4 10.1.3 G4BraggModel.cc (92 elements) -> references/icru49_proton_fit_coefficients.csv.
Nothing here touches the baseline or benchmark_v7."""
import re, subprocess, sys
from pathlib import Path
import pandas as pd
REF = Path(__file__).resolve().parent.parent / "references"
(REF / "pstar_compounds").mkdir(parents=True, exist_ok=True)
MAT = {"CsI": "141", "NaI": "252", "Kapton": "179", "Nylon": "209", "Polyethylene": "221", "PET": "222", "PMMA": "223", "Polystyrene": "226", "Al2O3": "106", "CaF2": "130", "LiF": "185", "SiO2": "245", "Al": "013", "Water": "276"}
for name, no in MAT.items():
    html = subprocess.run(["curl", "-s", "-m", "60", "-F", "prog=PSTAR", "-F", f"matno={no}", "-F", "Energies=", "-F", "ShowDefault=on", "-F", "GraphType=None", "https://physics.nist.gov/cgi-bin/Star/ap_table.pl"], capture_output=True, text=True, check=True).stdout
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S | re.I):
        c = [re.sub(r"<[^>]+>|&nbsp;", "", x).strip() for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S | re.I)]
        if len(c) >= 6 and re.match(r"^[0-9.]+E[+-][0-9]+$", c[0]):
            rows.append(c[:6])
    if len(rows) < 100:
        sys.exit(f"{name}: {len(rows)} rows")
    (REF / "pstar_compounds" / f"pstar_{name}.csv").write_text(f"# NIST PSTAR (SRD 124) matno {no} ({name}); https://physics.nist.gov/cgi-bin/Star/ap_table.pl\nenergy_MeV,electronic,nuclear,total,csda_g_cm2,projected_g_cm2\n" + "\n".join(",".join(r) for r in rows) + "\n", encoding="utf-8")
    print(name, no, len(rows))
src = subprocess.run(["curl", "-s", "-m", "60", "https://raw.githubusercontent.com/Geant4/geant4/v10.1.3/source/processes/electromagnetic/standard/src/G4BraggModel.cc"], capture_output=True, text=True, check=True).stdout
blk = src[src.index("static const G4double a[92][5]"):src.index("G4double fac = 1.0")]
vals = re.findall(r"\{\s*([0-9.Ee+-]+),\s*([0-9.Ee+-]+),\s*([0-9.Ee+-]+),\s*([0-9.Ee+-]+),\s*([0-9.Ee+-]+)\s*\}", re.sub(r"//[^\n]*", "", blk))
assert len(vals) == 92, len(vals)
pd.DataFrame([(i + 1, *map(float, v)) for i, v in enumerate(vals)], columns=["Z", "a1", "a2", "a3", "a4", "a5"]).to_csv(REF / "icru49_proton_fit_coefficients.csv", index=False)
(REF / "icru49_proton_fit_coefficients.README.txt").write_text("ICRU Report 49 (1993) proton electronic stopping, Ziegler-type 5-parameter fits per element, as coded in Geant4 v10.1.3 source/processes/electromagnetic/standard/src/G4BraggModel.cc "
    "(ElectronicStoppingPower). Columns a1..a5 = a[Z-1][0..4]. Formula (T in keV/amu): slow = a2 T^0.45; shigh = ln(1 + a4/T + a5 T) a3/T; S = slow*shigh/(slow+shigh) [eV per 1e15 atoms/cm2]; "
    "free-electron-gas scaling sqrt(T/10 keV) below 10 keV/amu (carbon: sqrt(T/40 keV) below 40 keV/amu). Commented-out Ziegler77 alternatives for Ag and Au were skipped (ICRU49 rows kept).\n", encoding="utf-8")
print("coefficients", len(vals))
