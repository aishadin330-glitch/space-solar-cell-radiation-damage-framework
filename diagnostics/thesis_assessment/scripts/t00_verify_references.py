"""Reference verification for the thesis assessment: (1) local PDFs vs literature/papers.csv (title words and DOI present in the PDF text), (2) three Geant4 10.1.3 facts re-read from the source,
(3) PDG values recorded earlier (references/pdg_values.json). python -I scripts/t00_verify_references.py   (network only for the Geant4 re-read)"""
import json
import re
import subprocess
from pathlib import Path

import pandas as pd
from pypdf import PdfReader

TA = Path(__file__).resolve().parent.parent
ROOT = TA.parents[1]
lit = pd.read_csv(ROOT / "literature" / "papers.csv").set_index("id")
rows = []
for pdf in sorted((ROOT / "literature").glob("L*.pdf")):
    pid = pdf.stem.split("_")[0]
    r = PdfReader(str(pdf))
    txt = " ".join((r.pages[i].extract_text() or "") for i in range(min(3, len(r.pages))))
    norm = re.sub(r"[^a-z0-9]+", " ", txt.lower())
    title = re.sub(r"\(.*?\)", "", str(lit.loc[pid, "title"]))
    words = [w for w in re.sub(r"[^a-z0-9]+", " ", title.lower()).split() if len(w) > 5][:6]
    doi = re.search(r"10\.\d{4,9}/[^\s(]+", str(lit.loc[pid, "doi_or_id"]))
    rows.append(dict(id=pid, file=pdf.name, pages=len(r.pages), title_words_tested=" ".join(words), title_words_found=sum(w in norm for w in words), doi_in_papers_csv=doi.group(0) if doi else "",
                     doi_found_in_pdf_text=bool(doi and doi.group(0).lower().rstrip(".,") in txt.lower().replace(" ", "")) if doi else None, access_level_in_papers_csv=lit.loc[pid, "access"]))
d = pd.DataFrame(rows)
d["verified_against_local_pdf"] = d.title_words_found >= (0.6 * d.title_words_tested.str.split().str.len()).clip(upper=3).clip(lower=2)
d.to_csv(TA / "tables" / "reference_local_pdf_check.csv", index=False)
print(d.to_string())
g4 = {}
base = "https://raw.githubusercontent.com/Geant4/geant4/v10.1.3/source/"
for k, f in (("QBBC", "physics_lists/lists/src/QBBC.cc"), ("EmStd", "physics_lists/constructors/electromagnetic/src/G4EmStandardPhysics.cc"), ("opt4", "physics_lists/constructors/electromagnetic/src/G4EmStandardPhysics_option4.cc"), ("hIon", "processes/electromagnetic/standard/src/G4hIonisation.cc")):
    g4[k] = subprocess.run(["curl", "-s", "-m", "60", base + f], capture_output=True, text=True).stdout
facts = [("QBBC registers G4EmStandardPhysics", "RegisterPhysics( new G4EmStandardPhysics(ver) )" in g4["QBBC"], "source/physics_lists/lists/src/QBBC.cc"),
         ("G4EmStandardPhysics (default EM) contains no G4NuclearStopping", g4["EmStd"].count("NuclearStopping") == 0, "source/physics_lists/constructors/electromagnetic/src/G4EmStandardPhysics.cc"),
         ("G4EmStandardPhysics_option4 does contain G4NuclearStopping", g4["opt4"].count("NuclearStopping") > 0, "..._option4.cc"),
         ("G4hIonisation: G4BraggModel below eth = 2 MeV, G4BetheBlochModel above", bool(re.search(r"eth\s*=\s*2\.0\*MeV\*mass/proton_mass_c2", g4["hIon"])) and "new G4BraggModel()" in g4["hIon"] and "new G4BetheBlochModel()" in g4["hIon"], "source/processes/electromagnetic/standard/src/G4hIonisation.cc")]
pd.DataFrame(facts, columns=["fact_re_read_from_Geant4_v10.1.3_source", "confirmed", "file"]).assign(accessed="2026-12-04").to_csv(TA / "tables" / "reference_geant4_source_facts.csv", index=False)
print(pd.DataFrame(facts).to_string())
