"""Stage B step 3 (Deviation B): is the MULASSIS source spectrum of the new runs statistically consistent with the frozen AP9 incident spectrum and with the source of the earlier MULASSIS runs?
python -I scripts/b03_incident_spectrum.py
The GPS macro spenvis_gps.g4mac and the source table are not available. This test establishes statistical consistency of the sampled Boundary-1 spectrum only; it does not authenticate the source table."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402
from b_common import *  # noqa: E402,F401,F403

ap9 = pd.read_csv(D / "benchmark_v7" / "validation_results" / "processed_data" / "csda_boundary4_spectra.csv")
inc = ap9.incident_fluence_per_bin_cm2.to_numpy(float)                # frozen AP9 incident fluence per bin (benchmark grid; manifest-protected)
assert len(inc) == 100 and abs(inc.sum() / 8.528879e9 - 1) < 1e-6
SRC = {}
for name, rr in RUNS.items():
    if rr["kind"] == "planar":
        bl, _ = parse_mlo_planar(read(rr["mlo"]))
        b = block(bl, 1, *FWD)
        SRC[f"{name} (new)"] = (b["value"], b["error"])
for t, d_, p_ in ((5, "t05", "t005"), (25, "t025", "t025"), (50, "t050", "t050")):
    bl, _ = parse_mlo_planar(read(D / "benchmark_v7" / "native_exports" / d_ / f"{p_}_planar_mlo.txt.txt"))
    b = block(bl, 1, *FWD)
    SRC[f"T{t:03d} planar 15:xx (earlier, recovered)"] = (b["value"], b["error"])
mb = pd.read_csv(D / "ddd_comparison_t100" / "inputs" / "mulassis_blocks.csv", comment="#")
mb = mb[(mb.kind == "planar") & (mb.bdy == 1) & (mb.amn == 0) & (mb.amx == 90) & mb.time.astype(str).str.contains("10:47:33")].sort_values("elo_keV")
assert len(mb) == 100
SRC["T100 planar 10:47:33 (earlier, pasted)"] = (mb.value.to_numpy(float), mb.error.to_numpy(float))
dec = [(0.01, 0.1), (0.1, 1), (1, 10), (10, 100), (100, 1000)]
rows = []
for k, (v, e) in SRC.items():
    m = (e > 0) & (inc > 0)
    chi = float(np.sum((v[m] - inc[m]) ** 2 / e[m] ** 2))
    cdf_mc, cdf_ap = np.cumsum(v) / v.sum(), np.cumsum(inc) / inc.sum()
    row = dict(comparison=f"{k} vs frozen AP9 incident spectrum", total_cm2=float(v.sum()), total_ratio_to_AP9=float(v.sum() / inc.sum()), n_bins_used=int(m.sum()), chi2=chi, chi2_per_bin=chi / m.sum(), max_abs_cdf_difference=float(np.max(np.abs(cdf_mc - cdf_ap))),
               bins_beyond_3sigma=int(np.sum(np.abs(v[m] - inc[m]) / e[m] > 3)), bins_beyond_4sigma=int(np.sum(np.abs(v[m] - inc[m]) / e[m] > 4)))
    for lo, hi in dec:
        s = (CEN_MEV >= lo) & (CEN_MEV < hi)
        sig = float(np.sqrt((e[s] ** 2).sum()))
        row[f"ratio_{lo:g}-{hi:g}MeV"] = float(v[s].sum() / inc[s].sum()) if inc[s].sum() > 0 else np.nan
        row[f"ratio_{lo:g}-{hi:g}MeV_stat"] = float(sig / inc[s].sum()) if inc[s].sum() > 0 else np.nan
    rows.append(row)
new = [k for k in SRC if "(new)" in k]
old = [k for k in SRC if "(earlier" in k]
for a in new:
    for b_ in old + [x for x in new if x > a]:
        va, ea = SRC[a]
        vb, eb = SRC[b_]
        s = (ea ** 2 + eb ** 2) > 0
        chi = float(np.sum((va[s] - vb[s]) ** 2 / (ea[s] ** 2 + eb[s] ** 2)))
        rows.append(dict(comparison=f"{a} vs {b_} (independent MC samples)", total_cm2=float(va.sum()), total_ratio_to_AP9=float(vb.sum()), n_bins_used=int(s.sum()), chi2=chi, chi2_per_bin=chi / s.sum(),
                         bins_beyond_3sigma=int(np.sum(np.abs(va[s] - vb[s]) / np.sqrt(ea[s] ** 2 + eb[s] ** 2) > 3)), bins_beyond_4sigma=int(np.sum(np.abs(va[s] - vb[s]) / np.sqrt(ea[s] ** 2 + eb[s] ** 2) > 4))))
df = pd.DataFrame(rows)
df["note"] = np.where(df.comparison.str.contains("frozen AP9"), "chi2 uses the printed MULASSIS per-bin error; the reference spectrum has no error. A chi2/bin above 1 is expected for every run if the typed source table differs slightly from the AP9 grid (earlier runs: about 8 for 100 um).", "total_ratio_to_AP9 column holds the total of the second spectrum here; chi2/bin near 1 means statistically indistinguishable sampled spectra")
df.to_csv(TAB / "INCIDENT_SPECTRUM_COMPARISON.csv", index=False, float_format="%.10g")
pd.set_option("display.width", 250)
print(df[["comparison", "total_cm2", "chi2_per_bin", "n_bins_used", "bins_beyond_4sigma"]].round(4).to_string())
print(df[df.comparison.str.contains("frozen AP9")][["comparison"] + [c for c in df.columns if c.startswith("ratio_") and not c.endswith("_stat")]].round(4).to_string())
