"""The benchmark cell's SCAPS inputs, every value with its source. Units are SCAPS GUI units (nm, cm^-3, cm^2/Vs, cm^2, eV).
Source tags: T1 = Table 1 of Kareem & Thaban 2025 (J. Mater. Chem. A, DOI 10.1039/d5ta07026k); TX = that paper's text (sec. 2.1 and 3); AS = ASSUMPTION of this project
(the paper does not state it; its SI Tables S1/S2 are not available); SCAPS = SCAPS default of the template."""

PAPER = {"T_K": 300, "Rs_ohm_cm2": 4.0, "Rsh_ohm_cm2": 1e3, "spectrum": "AM0.spe", "front_phi_m_eV": 4.4, "back_phi_m_eV": 5.2, "contact_S_cm_s": 1e7,
         "interface_N_cm2": 1e10, "interface_sigma_cm2": 1e-17, "alpha0_cm": 1e5}

SOURCES = [
    ("temperature 300 K (27 C)", "TX sec. 2.1", "Fig. 4a is labelled 290 K: ambiguity; 300 K used"),
    ("AM0 spectrum, 1360.4 W/m2", "TX sec. 2.1", "SCAPS file AM0.spe; SCAPS reports 136.04 mW/cm2, equal to the paper's value"),
    ("Rs 4 ohm cm2, Rsh 1e3 ohm cm2", "TX sec. 2.1", "Fig. 3 varies them; the optimised values are in SI Table S2 (not available)"),
    ("front contact FTO 4.4 eV, back contact Au 5.2 eV", "TX sec. 2.1", "FTO and Au are modelled as contacts, not layers"),
    ("thermal velocity 1e7 cm/s; capture cross-sections 1e-17 cm2", "TX sec. 2.1 and 2.2", "stated for all layers"),
    ("layer thickness, Eg, chi, eps, Nc, Nv, mobilities, ND/NA, NT", "T1", "MoS2 30 nm, 2DRP 450 nm, graphene 25 nm"),
    ("bulk trap: neutral, single level, 0.6 eV above Ev", "TX sec. 2.1", "the paper also says 'characteristic energy 0.1 eV': irrelevant for a single level"),
    ("2DRP thickness 450 nm (Table 1) or 600 nm (optimised)", "T1 / TX sec. 3", "600 nm used in the paper's SRIM stack and for 18.63 % and 23.03 %"),
    ("absorption: SCAPS sqrt(hv/Eg - 1) law, alpha0 = 1e5 cm-1, all layers", "AS", "the paper uses measured absorption curves (its Fig. 1d), not tabulated"),
    ("interface defects 1e10 cm-2, sigma 1e-17 cm2, 0.6 eV", "AS", "paper Table S1 not available"),
    ("contact surface recombination velocity 1e7 cm/s", "SCAPS", "not stated in the paper"),
    ("light enters through the FTO/MoS2 side", "TX Fig. 1a", "architecture FTO/MoS2/2DRP/graphene/Au"),
]


def stack(perovskite_nm=450, perovskite_nt=5e16, perovskite_na=1e16, interface_n=None, alpha0=None, trap_sigma=None, trap_et=0.6):
    """Layers back (Au side) to front (FTO side) and the interfaces between them, in SCAPS GUI units."""
    s, a0 = 1e-17, PAPER["alpha0_cm"] if alpha0 is None else alpha0
    g = dict(name="graphene", d_nm=25, eps=6.0, chi=3.9, eg=1.8, nc=1e21, nv=1e21, mu_n=281, mu_p=365, na=3.6e16, nd=0.0, nt=5e17, et_above_ev=0.6, sig_n=s, sig_p=s, alpha0=a0)
    p = dict(name="2DRP", d_nm=perovskite_nm, eps=25.0, chi=3.95, eg=1.59, nc=2.2e18, nv=1.8e19, mu_n=1.76e-3, mu_p=1.78e-3, na=perovskite_na, nd=0.0, nt=perovskite_nt,
             et_above_ev=trap_et, sig_n=s if trap_sigma is None else trap_sigma, sig_p=s if trap_sigma is None else trap_sigma, alpha0=a0)
    m = dict(name="MoS2", d_nm=30, eps=4.0, chi=4.2, eg=2.3, nc=7.5e17, nv=1.8e18, mu_n=40, mu_p=26, na=0.0, nd=8e17, nt=9e18, et_above_ev=0.6, sig_n=s, sig_p=s, alpha0=a0)
    n = PAPER["interface_N_cm2"] if interface_n is None else interface_n
    ifs = [dict(name="graphene / 2DRP", n_cm2=n, sigma_cm2=PAPER["interface_sigma_cm2"]), dict(name="2DRP / MoS2", n_cm2=n, sigma_cm2=PAPER["interface_sigma_cm2"])]
    return [g, p, m], ifs


def contacts(s_cm_s=None):
    s = PAPER["contact_S_cm_s"] if s_cm_s is None else s_cm_s
    return dict(phi_m=PAPER["back_phi_m_eV"], s_cm_s=s), dict(phi_m=PAPER["front_phi_m_eV"], s_cm_s=s)


_UNITS = {"d_nm": "nm", "eps": "-", "chi": "eV", "eg": "eV", "nc": "cm-3", "nv": "cm-3", "mu_n": "cm2/Vs", "mu_p": "cm2/Vs", "na": "cm-3", "nd": "cm-3", "nt": "cm-3",
          "et_above_ev": "eV above Ev", "sig_n": "cm2", "sig_p": "cm2", "alpha0": "cm-1"}
_SRC = {"alpha0": "AS", "et_above_ev": "TX", "sig_n": "TX", "sig_p": "TX"}      # everything else in a layer is Table 1 (T1)


def inputs_table(perovskite_nm=600):
    """Every layer, interface and contact input the SCAPS definition uses, with unit and source tag (T1, TX, AS, SCAPS)."""
    import pandas as pd
    layers, ifs = stack(perovskite_nm, 1e14)
    rows = []
    for L in layers:
        for k, u in _UNITS.items():
            note = ""
            if L["name"] == "2DRP" and k == "d_nm":
                note = "Table 1 gives 450 nm; 600 nm is the paper's optimum (TX sec. 3). Both are run."
            if L["name"] == "2DRP" and k == "nt":
                note = "Table 1 gives 5e16; the paper's sweep adopts 1e14 (TX sec. 3); the optimised value is in SI Table S2 (missing)"
            rows.append({"component": L["name"], "parameter": k, "value": L[k], "unit": u, "source": _SRC.get(k, "T1"), "note": note})
    for I in ifs:
        rows += [{"component": "interface " + I["name"], "parameter": "defect density", "value": I["n_cm2"], "unit": "cm-2", "source": "AS", "note": "paper Table S1 missing; sensitivity run"},
                 {"component": "interface " + I["name"], "parameter": "capture cross-section", "value": I["sigma_cm2"], "unit": "cm2", "source": "AS", "note": "TX says 1e-17 for all layers"}]
    rows += [{"component": "front contact (FTO)", "parameter": "work function", "value": PAPER["front_phi_m_eV"], "unit": "eV", "source": "TX", "note": ""},
             {"component": "back contact (Au)", "parameter": "work function", "value": PAPER["back_phi_m_eV"], "unit": "eV", "source": "TX", "note": ""},
             {"component": "contacts", "parameter": "surface recombination velocity", "value": PAPER["contact_S_cm_s"], "unit": "cm/s", "source": "SCAPS", "note": "not stated in the paper"},
             {"component": "all layers", "parameter": "thermal velocity", "value": 1e7, "unit": "cm/s", "source": "TX", "note": ""},
             {"component": "cell", "parameter": "series / shunt resistance", "value": f"{PAPER['Rs_ohm_cm2']} / {PAPER['Rsh_ohm_cm2']}", "unit": "ohm cm2", "source": "TX", "note": "optimised values in SI Table S2 (missing)"},
             {"component": "cell", "parameter": "temperature", "value": PAPER["T_K"], "unit": "K", "source": "TX", "note": "Fig. 4a says 290 K"},
             {"component": "cell", "parameter": "illumination", "value": "AM0, 136.04 mW/cm2", "unit": "-", "source": "TX", "note": "SCAPS AM0.spe, equal to the paper's 1360.4 W/m2"}]
    return pd.DataFrame(rows)
