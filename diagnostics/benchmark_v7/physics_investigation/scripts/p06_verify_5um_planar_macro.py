"""Task 4: verify the (not yet restored) original 5 um planar macro against the 15:44:51 report.   python -I physics_investigation/scripts/p06_verify_5um_planar_macro.py
Run it again once the macro is restored to native_exports/t05/ (accepted names: t005_planar_macro.txt, t005_planar_macro.txt.txt). Until then it writes status NOT_VERIFIED_MACRO_ABSENT
and verifies nothing. It never creates, moves or edits the macro."""
import sys

from common import *  # noqa: E402,F401,F403

sys.path.insert(0, str(VR / "scripts"))
import mulassis_native as mn  # noqa: E402

NE = ROOT / "diagnostics" / "benchmark_v7" / "native_exports" / "t05"
cands = [NE / "t005_planar_macro.txt", NE / "t005_planar_macro.txt.txt"]
mlr_p = NE / "t005_planar_mlr.txt.txt"
mlr = mn.parse_mlr(mlr_p.read_text(encoding="utf-8"))
found = [p for p in cands if p.exists() and p.stat().st_size > 0]
rows = []
if not found:
    rows.append(dict(check="macro file present", expected=" or ".join(p.name for p in cands), found="absent", status="NOT_VERIFIED_MACRO_ABSENT",
                     note="beam direction (macro /gps/direction), planar fluence type and boundaries stay inferred (C13) until the macro is restored; the 15:44:51 report, MLO blocks and boundary-1 data are unaffected"))
else:
    m = mn.parse_macro(found[0].read_text(encoding="utf-8", errors="replace"))
    T = lambda a, b, tol=1e-9: abs(a - b) <= tol * max(1, abs(b))   # noqa: E731
    exp_layers = [("Silicon_dioxide", 5.0), ("Gold", 0.08), ("Graphene", 0.025), ("ThMA2MA2Pb3I10", 0.6), ("MoS2", 0.03), ("FTO_Approx", 0.4), ("Silicon_dioxide", 0.3)]
    add = lambda c, e, f, ok, n="": rows.append(dict(check=c, expected=e, found=f, status="PASS" if ok else "FAIL", note=n))   # noqa: E731
    add("beam direction (/gps/direction)", (0.0, 0.0, 1.0), m.get("gps_direction"), m.get("gps_direction") == (0.0, 0.0, 1.0), "normal incidence along the stack axis")
    add("spectrum macro referenced", "spenvis_gps.g4mac", m.get("gps_macro_referenced"), m.get("gps_macro_referenced") == "spenvis_gps.g4mac", "its content (energies, angular law) is not part of the export")
    add("layers (material, um)", exp_layers, [(L["material"], L["thickness_um"]) for L in m["layers"]], len(m["layers"]) == 7 and all(a[0] == b["material"] and T(a[1], b["thickness_um"]) for a, b in zip(exp_layers, m["layers"])))
    add("fluence type", "PLANAR", m.get("fluence_type"), m.get("fluence_type") == "PLANAR")
    add("fluence boundaries", [1, 4], m.get("fluence_boundaries"), m.get("fluence_boundaries") == [1, 4])
    add("energy grid", "100 log bins, 10 keV - 1 GeV", (m.get("energy_nbin"), m.get("energy_min_keV"), m.get("energy_max_keV")), (m.get("energy_nbin"), m.get("energy_min_keV"), m.get("energy_max_keV")) == (100, 10.0, 1e6))
    add("physics scenario", mlr["scenario"], m.get("scenario"), m.get("scenario") == mlr["scenario"], "vs the 15:44:51 report")
    add("histories", mlr["histories"], m.get("histories"), m.get("histories") == int(mlr["histories"]), "vs the 15:44:51 report")
    add("total thickness (um)", sum(g["thickness_um"] for g in mlr["geometry"]), m["total_thickness_um"], T(m["total_thickness_um"], sum(g["thickness_um"] for g in mlr["geometry"])), "vs the 15:44:51 report")
    add("region_01 cuts (um)", {"gamma": 1.0, "e-": 1.0, "e+": 1.0}, {k: v for k, v in m["region_cuts_um"].get("region_01", {}).items() if k != "default"}, {k: v for k, v in m["region_cuts_um"].get("region_01", {}).items() if k != "default"} == {"gamma": 1.0, "e-": 1.0, "e+": 1.0})
pd.DataFrame(rows).to_csv(TAB / "macro_5um_planar_verification.csv", index=False)
print(pd.DataFrame(rows).to_string())
