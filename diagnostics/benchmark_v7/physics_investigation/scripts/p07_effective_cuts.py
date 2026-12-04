"""What production cuts did each run actually apply to the layer materials?   python -I physics_investigation/scripts/p07_effective_cuts.py
Reads the printed 'Production Cuts By Region' block of every available MULASSIS report (native/recovered files and the pasted 100 um reports).  A region only affects a layer if its
'Cuts in Energy' block lists the layer's material; the macro's 'region_01' regions list none, so the cuts in force in the layers are those of DefaultRegionForTheWorld."""
import re
import sys

from common import *  # noqa: E402,F401,F403

sys.path.insert(0, str(VR / "scripts"))
import mulassis_native as mn  # noqa: E402

NE = ROOT / "diagnostics" / "benchmark_v7" / "native_exports"
srcs = []
for f in sorted(NE.glob("t*/*mlr*")):
    if f.stat().st_size > 0:
        srcs.append((str(f.relative_to(ROOT)), f.read_text(encoding="utf-8", errors="replace")))
paste = (VR / "processed_data" / "provenance" / "pasted_100um_mulassis_text.txt").read_text(encoding="utf-8", errors="replace")
for i, rep in enumerate(mn.split_reports(paste)):
    srcs.append((f"pasted_100um_mulassis_text.txt report #{i + 1}", rep))
rows = []
for name, txt in srcs:
    t = txt.replace("\r", "")
    created = re.search(r"^\s*(?:Created|Date)[^\n]*", t, re.M)
    cr = mn.parse_mlr(t)
    blk = t[t.find("Production Cuts By Region"):]
    default = re.search(r"Region: DefaultRegionForTheWorld\s+GammaCutLength\s*:\s*([^\n]*)\n\s+ElectronCutLength\s*:\s*([^\n]*)", blk)
    perov = re.search(r"in ThMA2MA2Pb3I10:\s*\n\s*gamma ([\d.]+ \w+)\s+e- ([\d.]+ \w+)", blk)
    sio2 = re.search(r"in Silicon_dioxide:\s*\n\s*gamma ([\d.]+ \w+)\s+e- ([\d.]+ \w+)", blk)
    r01 = re.search(r"Region: region_01\s+GammaCutLength\s*:\s*([^\n]*)\n\s+ElectronCutLength\s*:\s*([^\n]*)\n\s+PositronCutLength\s*:\s*([^\n]*)\n\s+Cuts in Energy\s*:\s*\n(\s+in )?", blk)
    rows.append(dict(source=name, report_created=mn.hhmmss(cr["created"]) if cr.get("created") else None, applied_default_cuts=re.search(r"Applied default cuts:\s*([^\n]*)", t).group(1).strip() if "Applied default cuts" in t else None,
                     default_region_electron_cut=default.group(2).strip() if default else None, perovskite_e_minus_threshold=perov.group(2) if perov else None, SiO2_e_minus_threshold=sio2.group(2) if sio2 else None,
                     region_01_electron_cut_printed=r01.group(2).strip() if r01 else None, region_01_lists_a_material=bool(r01 and r01.group(4))))
d = pd.DataFrame(rows)
d.to_csv(TAB / "effective_production_cuts_by_report.csv", index=False)
print(d.to_string())
