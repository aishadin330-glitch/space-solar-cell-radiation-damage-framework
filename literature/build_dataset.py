"""Builds literature/papers.csv and literature/data_points.csv.
Every data point carries `verification`:
  verbatim_table  : copied from a table I read in the paper's full text
  text            : stated in the body text I read
  abstract_level  : from the abstract / publisher or repository page only (full text NOT read)
  secondary       : quoted by another paper I read (not the primary source)
  computed        : derived by me from verbatim numbers (formula in notes)
Papers whose full text was not obtainable are listed in papers.csv with access = abstract_only or citation_only and carry no
verbatim data. Nothing was taken from memory."""
import pandas as pd

P = []  # id, authors, year, title, venue, doi_or_id, topic, access, how, relevance


def p(*a):
    P.append(a)


# ---------------- A. measured irradiation of perovskite cells ----------------
p("L01", "Kirmani, Byers, Ni, VanSant, Saini, Scheidt, Zheng, Kum, Sellers, McMillon-Brown, Huang, Rout, Luther", 2024,
  "Unraveling radiation damage and healing mechanisms in halide perovskites using energy-tuned dual irradiation dosing", "Nature Communications 15:696",
  "10.1038/s41467-024-44876-1", "measured proton irradiation; NIEL/IEL; healing", "full_text", "PDF via NSF PAR, text extracted", "Core: PCE remaining factors vs energy/fluence, two architectures, with uncertainties")
p("L02", "Kirmani, VanSant, Luther et al.", 2022, "Countdown to perovskite space launch: Guidelines to performing relevant radiation-hardness experiments",
  "Joule 6(5):1015-1031", "10.1016/j.joule.2022.03.004 (from search record)", "test protocol; environment; NIEL/IEL", "full_text", "PDF via NSF PAR, text extracted",
  "Recommended proton energies (0.05-0.15 MeV), orbit fluences, NIEL vs energy")
p("L03", "Kum, Kirmani", 2024, "Critical Role of Low-Energy Protons in Radiation Testing of Perovskite Space Solar Cells", "ACS Photonics (ASAP)",
  "10.1021/acsphotonics.4c01818", "SRIM vacancy matching to LEO spectrum", "full_text", "PDF (RIT repository), text extracted", "Which test energy reproduces the space vacancy mix")
p("L04", "Afshari, Chacon, Sourabh, Byers, Whiteside, Rout et al.", 2023, "Radiation tolerance and self-healing in triple halide perovskite solar cells", "APL Energy 1(2):026105",
  "10.1063/5.0158216 (from repository record)", "measured proton irradiation 75 keV-1 MeV; recovery", "full_text", "PDF via NSF PAR, text extracted",
  "Equal-vacancy design; remaining factors (figure-only) and 2-month recovery")
p("L05", "Parkhomenko, H.P. et al.", 2024, "Characterization of fully-evaporated perovskite solar cells and photodetectors under high-intensity pulsed proton irradiation",
  "Scientific Reports 14:16735", "10.1038/s41598-024-67541-5", "measured proton irradiation 140 keV pulsed", "partial_text", "PMC page read by a sub-reader (first ~40k of ~81k characters)",
  "Before/after PV parameters in Table 1")
p("L06", "Khanal, M.N. et al.", 2024, "Radiation versus environmental degradation in unencapsulated metal halide perovskite solar cells", "J. Phys. Energy 6:045001",
  "10.1088/2515-7655/ad658d", "measured proton irradiation 45 keV, 950 keV; environment confound", "partial_text", "IOPscience page read through Section 2", "Device spec and conditions; results figure-only")
p("L07", "Sharma, M. et al.", 2026, "Probing self-healing dynamics in perovskite solar cells under proton irradiation via in situ and in operando characterization", "Newton 2(2):100332",
  "10.1016/j.newton.2025.100332", "in situ 60 and 350 keV protons; healing", "abstract_only", "Repository page", "Qualitative: displacement-dominated damage; secondary high-energy dose anneals")
p("L08", "Durant, Afshari, Singh et al.", 2021, "Tolerance of Perovskite Solar Cells to Targeted Proton Irradiation and Electronic Ionization Induced Healing", "ACS Energy Letters 6(7):2362-2368",
  "10.1021/acsenergylett.1c00756", "measured proton irradiation; ionization healing", "abstract_only", "Repository page", "Qualitative: Voc/power rise with ionizing energy loss")
p("L09", "Lang, F. et al.", 2020, "Proton Radiation Hardness of Perovskite Tandem Photovoltaics", "Joule 4:1054",
  "10.1016/j.joule.2020.03.006", "measured 68 MeV protons; tandems", "abstract_only", "Search-engine summary of the abstract (full text blocked by bot check)", "Perovskite/CIGS retains >85% at 2e12 p/cm2; perovskite/Si ~1%")
p("L10", "Lang, F. et al.", 2021, "Proton-Radiation Tolerant All-Perovskite Multijunction Solar Cells", "Advanced Energy Materials, article 2102246",
  "DOI not verified", "measured 68 MeV protons; all-perovskite tandem", "abstract_only", "Search-engine summary", "<6% degradation at 1e13 p/cm2 reported in abstract")
p("L11", "Lang, F., Nickel, N.H. et al.", 2016, "Radiation Hardness and Self-Healing of Perovskite Solar Cells", "Advanced Materials 28(39):8726-8731",
  "10.1002/adma.201603326", "measured 68 MeV protons; self-healing", "abstract_only", "Search-engine summary", "Tolerates proton doses ~3 orders above the Si damage threshold (abstract)")
p("L12", "Miyazawa, Y. et al.", 2018, "Tolerance of Perovskite Solar Cell to High-Energy Particle Irradiations in Space Environment", "iScience 2:148-155",
  "two DOIs in records: verify", "measured protons up to ~1e15 p/cm2, 68 MeV", "abstract_only", "Search-engine summary", "Survives fluences that destroy Si/GaAs; erratum to Table 1")
p("L13", "Li, et al.", 2022, "Tolerance of Perovskite Solar Cells under Proton and Electron Irradiation", "Materials 15(4):1393",
  "derived from MDPI URL: verify", "measured 3 MeV protons and 1 MeV electrons", "abstract_only", "Search-engine summary", "Robust to protons, more sensitive to electrons")
p("L14", "(Southampton group)", 2017, "Conference paper on 1 MeV electron irradiation of perovskite solar cells (title not retrieved)", "IEEE PVSC 2017",
  "eprints.soton.ac.uk/470860", "measured 1 MeV electrons 1e12-1e16 e/cm2", "abstract_only", "Search-engine summary (page returned 403)", "Slight degradation; FF restored by vacuum annealing")
p("L15", "(NIM B authors)", 2022, "Proton-irradiation of Cs0.01MA0.01FA0.98PbI3 films and solar cells, 100 keV and 2 MeV", "Nucl. Instrum. Methods B 526:29-35",
  "10.1016/j.nimb.2022.06.012", "measured protons; degradation thresholds", "abstract_only", "Search-engine summary of abstract", "Threshold 1e13-1e14 (100 keV), 1e14-2.2e15 p/cm2 (2 MeV)")
p("L16", "Xue, B.-T., Zhang, L.-M. et al.", 2023, "MAPbI3 solar cells under 0.1 MeV proton irradiation (title not retrieved)", "Acta Physica Sinica 72:20222100",
  "10.7498/aps.72.20222100", "measured 0.1 MeV protons", "abstract_only", "Search-engine summary", "No degradation up to 1e13 p/cm2")
p("L17", "Reb, L.K. et al.", 2020, "Perovskite and Organic Solar Cells on a Rocket Flight", "Joule 4(9):1880-1892", "10.1016/j.joule.2020.07.004",
  "flight demonstration (suborbital)", "abstract_only", "TUM/DLR record", "14 and 7 mW/cm2 power density; not a radiation-dose test")
p("L18", "McMillon-Brown et al. (NASA Glenn)", 2023, "Perovskite film exposure on the ISS exterior (MISSE) - primary paper title not verified", "Advanced Energy Materials (per NASA page link)",
  "10.1002/aenm.202203920 (link on NASA page)", "flight: ISS exterior, 10 months", "citation_only", "NASA news page only", "Qualitative: film stayed dark, no PbI2 yellowing")
p("L19", "(RIT-led team; Kirmani and Kum named)", 2026, "Perovskite cell on a CubeSat at ~ISS altitude, ~100 days (primary paper title not verified)", "Newton (Cell Press), S2950-6360(26)00033-2",
  "link on RIT page", "flight: LEO CubeSat", "citation_only", "RIT news page only", "Qualitative: no observable degradation")
# ---------------- B. reviews ----------------
p("L20", "Tu, Y. et al.", 2021, "Perovskite Solar Cells for Space Applications: Progress and Challenges", "Advanced Materials 33(21):e2006545", "DOI pattern not verified",
  "review", "abstract_only", "Search-engine summary", "Review of PSC performance/degradation under space conditions")
p("L21", "Romano, V., Agresti, A., Verduci, R., D'Angelo, G.", 2022, "Advances in Perovskites for Photovoltaic Applications in Space", "ACS Energy Letters 7:2490-2514",
  "10.1021/acsenergylett.2c01099", "review", "abstract_only", "Search-engine summary", "Physicochemical processes of radiation damage; mixed-literature table (not read)")
p("L22", "(mini-review)", 2024, "Mini-review on perovskite solar cells in space radiation environments (title not retrieved)", "J. Mater. Chem. A, d3ta06388g", "d3ta06388g", "review", "abstract_only",
  "Search-engine summary", "Notes resistance to electrons, protons, UV, gamma but stability lags c-Si and GaAs")
# ---------------- C. simulation / defect modelling ----------------
p("L23", "Kareem, M., Thaban, B.", 2025, "Radiation hardness analysis of 2D layered perovskite photovoltaics in space environments", "J. Mater. Chem. A (accepted 3 Dec 2025)",
  "10.1039/d5ta07026k", "SCAPS+SRIM+MULASSIS+SR-NIEL simulation of the thesis cell", "full_text", "PDF supplied by the user", "Simulation, not measurement; stack and densities; SRIM-based degradation")
p("L24", "Surendra, G., Prassanna, J.L., Kumar, M.R., Kumar, A.", None, "Analysis of Performance Decay in Harsh Space Environment of Perovskite Solar Cell", "Research Square preprint rs-7651635/v1",
  "none", "SCAPS linear defect model N_def = N_i + k*fluence", "full_text", "Research Square HTML read by a sub-reader", "Free defect-introduction rate k; no measured perovskite k")
p("L25", "Rasmetyeva, A.V. et al.", 2024, "Proton Irradiation on Halide Perovskites: Numerical Calculations", "Nanomaterials 14(1):1", "PMC10780994", "SRIM+SCAPS 0.15/3.0/18 MeV", "abstract_only",
  "Search-engine summary (PMC bot check)", "Not read")
p("L26", "Nguyen, D.-T., Walter, D., Weber, K.J., Duong, T., White, T.P.", 2023, "Simulating Proton Radiation Tolerance of Perovskite Solar Cells for Space Applications", "Adv. Energy Sustain. Res. 4(12):2300085",
  "10.1002/aesr.202300085 (as cited by L24; unverified)", "SRIM->optoelectronic model, validated vs 10 MeV test", "abstract_only", "Search-engine summary", "Not read")
p("L27", "Martinez Duque, Kirmani, Sellers, Borunda", 2025, "Threshold Displacement Energies in Lead Halide Perovskites from Ab Initio Molecular Dynamics Simulations", "PRX Energy 4:013006",
  "10.1103/PRXEnergy.4.013006", "displacement thresholds for MAPbI3, FAPbI3, CsPbI3", "abstract_only", "Repository abstract", "Abstract: AIMD Ed values are 'considerably lower' than commonly assumed; numbers need the full text")
p("L28", "Brus, V.V. et al. (as listed in search)", None, "Mechanisms of radiation-induced degradation of hybrid perovskite solar cells and ways to increase their radiation tolerance", "arXiv:1812.05604",
  "arXiv:1812.05604", "mechanisms", "citation_only", "Search result only", "Candidate to read")
# ---------------- D. NIEL, damage method, environment ----------------
p("L29", "Walters, R.J., Summers, G.P., Warner, J.H. et al.", 2007, "SPENVIS Implementation of End-of-Life Solar Cell Calculations Using the Displacement Damage Dose Methodology", "NASA/CP-2007-214494 (19th SPRAT)",
  "NTRS 20090022289", "Dd method in SPENVIS+MULASSIS", "full_text", "PDF via NTRS, text extracted", "Dd and Pmax(Dd) equations; coverglass attenuates spectra; ground tests are monoenergetic and normally incident")
p("L30", "Messenger, S.R., Burke, E.A., Walters, R.J., Warner, J.H., Summers, G.P. et al.", 2007, "Quantifying Low Energy Proton Damage in Multijunction Solar Cells", "NASA/CP-2007-214494",
  "NTRS 20090022303", "low-energy protons, SRIM, CSDA slowing-down through coverglass", "full_text", "PDF via NTRS, text extracted", "Slowed-down spectra via the continuous slowing down approximation")
p("L31", "Summers, G.P., Burke, E.A., Shapiro, P., Statler, R.", 1994, "The use of displacement damage dose to correlate degradation in solar cells exposed to different radiations", "NASA Lewis, 13th SPRAT, N95-20523",
  "NTRS 19950014107", "Dd origin; equivalent fluence concepts", "full_text", "PDF via NTRS, text extracted", "Effective 1 MeV electron equivalent dose; NIEL as damage analog of LET")
p("L32", "Campesato, R. et al.", 2019, "NIEL Dose Analysis on triple and single junction InGaP/GaAs/Ge solar cells irradiated with electrons, protons and neutrons", "arXiv:1911.08900",
  "arXiv:1911.08900", "SR-NIEL, Pmax vs DDD, fit equation", "full_text", "PDF via arXiv, text extracted", "RF = (1-A) - C log10(1 + DDD/DDDx); Ed fitted per cell")
p("L33", "Boschini, M.J. et al.", 2014, "Nuclear and Non-Ionizing Energy-Loss for Coulomb Scattered Particles from Low Energy up to Relativistic Regime in Space Radiation Environment", "arXiv:1011.4822v7",
  "arXiv:1011.4822", "SR-NIEL theory for ions/protons", "full_text", "PDF via arXiv, text extracted", "Screened Coulomb NIEL from ~50 keV/nucleon")
p("L34", "Boschini, M.J. et al.", 2011, "Nuclear and Non-Ionizing Energy-loss of Electrons with Low and Relativistic Energies in Materials and Space Environment", "arXiv:1111.4042",
  "arXiv:1111.4042", "SR-NIEL theory for electrons", "full_text", "PDF via arXiv, text extracted", "Electron NIEL above 200 keV")
p("L35", "Jiggens, P., Heynderickx, D., Sandberg, I., Truscott, P., Raukunen, O., Vainio, R.", 2018, "Updated Model of the Solar Energetic Proton Environment in Space (SAPPHIRE)", "arXiv:1801.05422 (J. Space Weather Space Clim.)",
  "arXiv:1801.05422", "solar proton environment", "full_text", "PDF via arXiv, text extracted", "0.1 MeV-1 GeV model; mission cumulative fluence outputs")
p("L36", "(NASA authors)", 2016, "SPENVIS vs AE9/AP9 trapped particle orbit comparison, 1-year mission (poster)", "NASA NTRS 20160013712",
  "NTRS 20160013712", "environment model comparison at ISS/LEO", "full_text", "PDF via NTRS, text extracted", "AP9 proton fluence orders of magnitude above model-8 at ISS (qualitative)")
p("L37", "Tada, H.Y., Carter, J.R., Anspaugh, B.E., Downing, R.G.", 1982, "Solar Cell Radiation Handbook", "JPL Publication 82-69", "NTRS 19830006416", "1 MeV electron equivalent fluence method", "abstract_only",
  "NTRS landing page", "Handbook not read; its method is summarised on the SPENVIS page (L38)")
p("L38", "SPENVIS (ESA/BIRA)", None, "Background: Radiation damage to solar cells", "SPENVIS online help", "spenvis.oma.be/help/background/soldam/soldam.html", "JPL method as implemented in SPENVIS",
  "full_text", "Web page read by a sub-reader (first ~40k characters verbatim)", "Constants and method; coverglass via ionisation dose and transmission loss")
p("L39", "AFRL", 2025, "AE9/AP9/SPM Independent Validations and Evaluations (citation list)", "vdl.afrl.af.mil", "vdl.afrl.af.mil/programs/ae9ap9/independent-validations.php", "environment validation citations",
  "full_text", "Web page read", "Lists validation studies incl. LEO and solar-cell uses")
p("L40", "Delonno, E., Marvin, D.C., Liu, S.H.", 2013, "Assessment of AP9 and solar cell degradation models with flight data", "IEEE 39th PVSC, pp. 3103-3107", "10.1109/PVSC.2013.6745116",
  "AP9 vs flight data (ASCOT, GaAs and Si cells)", "abstract_only", "Search summary and AFRL citation", "No single environment+cell-model pair fits all flight data (abstract-level)")
p("L41", "Lei, F. et al.", 2002, "MULASSIS: a Geant4-based multilayered shielding simulation tool", "IEEE Trans. Nucl. Sci. 49", "10.1109/TNS.2002.805351", "transport tool", "citation_only", "ESA page citation request", "Not read")
p("L42", "Ziegler, J.F., Ziegler, M.D., Biersack, J.P.", 2010, "SRIM - The stopping and range of ions in matter (2010)", "Nucl. Instrum. Methods B 268:1818-1823", "10.1016/j.nimb.2010.02.091", "stopping/range tool", "citation_only",
  "Bibliographic aggregator", "Not read")
# ---------------- E. transport-layer materials ----------------
p("L43", "Ozden, B., Khan, E., Uprety, S. et al.", 2020, "Impact of 150keV and 590keV proton irradiation on monolayer MoS2", "arXiv:2008.04895", "arXiv:2008.04895", "MoS2 proton damage", "full_text",
  "PDF via arXiv, text extracted", "PL quenching 7.5x (150 keV) and 1.7x (590 keV) at 1e12 p/cm2")
p("L44", "Mathew, S. et al.", 2012, "Magnetism in MoS2 induced by MeV proton irradiation", "arXiv:1209.3569", "arXiv:1209.3569", "MoS2 2 MeV protons, fluences to 5e18", "full_text",
  "PDF via arXiv, text extracted", "Fluences unrealistic for space; limited use")
p("L45", "Shi et al.", 2019, "Atomistic simulation of low-energy proton irradiation of graphene", "Nanoscale (c9nr06502d)", "c9nr06502d", "graphene low-energy proton defects (MD)", "abstract_only",
  "Search-engine summary", "Defect types vs proton energy 0.1-100 keV; not read")
p("L46", "Yang et al.", 2015, "5-15 MeV proton irradiation of graphene layers", "RSC Advances 5 (c5ra03551a)", "c5ra03551a", "graphene MeV protons", "abstract_only", "Search-engine summary", "Not read")
p("L47", "Mathew et al. (via secondary citation in L43)", None, "2 MeV H+ damage on graphene vs layer number/substrate", "as cited in L43 and a search summary", "not retrieved", "graphene", "citation_only",
  "Secondary", "Damage threshold rises with layer number and substrate (secondary statement)")
p("L48", "(this project)", 2026, "SCAPS-1D simulations folder: MoS2 parameters and property notes", "local notes", "n/a", "MoS2/perovskite device parameters", "citation_only", "Not opened", "Listed because the thesis folder has it; not part of the 50")
papers = pd.DataFrame(P, columns=["id", "authors", "year", "title", "venue", "doi_or_id", "topic", "access", "how_accessed", "relevance"])
papers = papers[papers.id != "L48"].reset_index(drop=True)   # keep to papers actually collected
assert len(papers) <= 50

# ---- supplied_fulltext: papers whose PDFs the user supplied (Requested-papers.zip) are upgraded from abstract_only ----
SRC = "PDF supplied by the user (Requested-papers.zip); text layer extracted; numbers below checked against that text"
UPG = {
    "L09": dict(access="full_text", how_accessed=SRC, doi_or_id="10.1016/j.joule.2020.03.006"),
    "L10": dict(access="full_text", how_accessed=SRC + " (author manuscript; references to published AEM article not checked)"),
    "L11": dict(access="full_text", how_accessed=SRC + " (submitted-manuscript version; DOI placeholder inside the file, 10.1002/adma.201603326 comes from the earlier search record)"),
    "L12": dict(access="full_text", how_accessed=SRC + " (plus the 2018 correction notice, 10.1016/j.isci.2018.04.023)", doi_or_id="10.1016/j.isci.2018.03.020"),
    "L13": dict(access="full_text", how_accessed=SRC, doi_or_id="10.3390/ma15041393"),
    "L16": dict(access="full_text", how_accessed=SRC + " (Chinese text)", doi_or_id="10.7498/aps.72.20222100",
                title="Damage effects of proton-irradiated CH3NH3PbI3-based perovskite solar cells (Chinese title: zhi zi fu zhao CH3NH3PbI3 ji gai tai kuang tai yang neng dian chi de sun shang xiao ying)"),
    "L21": dict(access="full_text", how_accessed=SRC),
    "L25": dict(access="full_text", how_accessed=SRC + " (abstract, method and Table 1 read; the full set of simulated tables was not extracted)", doi_or_id="10.3390/nano14010001"),
    "L27": dict(access="full_text", how_accessed=SRC),
    "L37": dict(access="partial_text", how_accessed=SRC + " (490k characters; only the 1 MeV-equivalent method statements were read; data tables not extracted)"),
}
for _id, _kw in UPG.items():
    _m = papers.id == _id
    assert _m.sum() == 1, _id
    for _k, _v in _kw.items():
        papers.loc[_m, _k] = _v

# ---------------- data points ----------------
D = []


def d(paper, device, particle, energy_MeV, fluence, quantity, before, after, rf, unc, where, ver, notes=""):
    D.append(dict(paper_id=paper, device_or_material=device, particle=particle, energy_MeV=energy_MeV, fluence_or_dose=fluence, quantity=quantity,
                  value_before=before, value_after=after, remaining_factor=rf, uncertainty=unc, location=where, verification=ver, notes=notes))


# --- L01 Kirmani 2024, Table 1 (NIP, Cs0.05(FA0.83MA0.17)0.95Pb(I0.83Br0.17)3, spiro-OMeTAD HTL, SnO2 ETL) ---
NIP = "NIP: ITO/SnO2/Cs0.05(FA0.83MA0.17)0.95Pb(I0.83Br0.17)3/spiro-OMeTAD(Li-TFSI)/Au; 1.62 eV; 4-5 devices/condition"
PIN = "PIN: PTAA hole transporter / PFN-Br / triple-cation perovskite; 4-5 devices/condition"
nip = [(1, "0.06", "1e13", "", "-", "21.99->", 0)]  # placeholder removed below
rows_nip = [
    ("0.06 MeV 1e13", 0.06, "1.0e13", "none", "-", (20.99, 1.11, 0.69, 16.00), (21.24, 1.01, 0.56, 12.16), "0.74 +- 0.15", "16.00 +- 1.10 -> 12.16 +- 2.41"),
    ("0.06 MeV 0.9e13 then 1.0 MeV 3.8e13", "0.06 then 1.0", "0.9e13 then 3.8e13", "3.6", "IELx 3.6", (21.17, 1.11, 0.72, 16.91), (20.92, 1.02, 0.65, 14.00), "0.83 +- 0.09", "16.91 +- 0.70 -> 14.00 +- 1.34"),
    ("0.06 MeV 0.5e13 then 1.0 MeV 1.9e14", "0.06 then 1.0", "0.5e13 then 1.9e14", "14.3", "IELx 14.3", (20.71, 1.11, 0.71, 16.29), (19.91, 0.98, 0.63, 12.25), "0.75 +- 0.08", "16.29 +- 0.69 -> 12.25 +- 1.23"),
    ("0.35 MeV 1.1e14", 0.35, "1.1e14", "16.0", "IELx 16.0", (21.33, 1.11, 0.69, 16.52), (20.11, 0.98, 0.57, 11.17), "0.67 +- 0.08", "16.52 +- 1.33 -> 11.17 +- 0.97"),
    ("0.06 MeV 0.1e13 then 1.0 MeV 3.4e14", "0.06 then 1.0", "0.1e13 then 3.4e14", "24.9", "IELx 24.9", (21.14, 1.12, 0.73, 17.20), (18.19, 1.00, 0.63, 11.51), "0.67 +- 0.05", "17.20 +- 0.72 -> 11.51 +- 0.67"),
    ("1.0 MeV 3.8e14", 1.0, "3.8e14", "27.5", "IELx 27.5", (21.27, 1.12, 0.74, 17.63), (18.99, 0.98, 0.62, 11.57), "0.66 +- 0.02", "17.63 +- 0.57 -> 11.57 +- 0.16"),
]
for name, en, flu, ielx, tag, b, a, rf, unc in rows_nip:
    d("L01", NIP, "proton", en, flu, "PCE remaining factor (PCE after / before)", f"PCE {b[3]} %", f"PCE {a[3]} %", rf, unc, "Table 1", "verbatim_table",
      f"{name}; {tag}; before Jsc/Voc/FF = {b[0]} mA/cm2, {b[1]} V, {b[2]}; after = {a[0]}, {a[1]}, {a[2]}; AM1.5G 100 mW/cm2, 0.1 cm2 cells, N2 glovebox, ex situ; the paper's remaining factor is a mean over devices (can differ ~0.02 from the ratio of mean PCEs)")
rows_pin = [
    ("0.06 MeV 1e13", 0.06, "1.0e13", "none", (21.39, 1.07, 0.81, 18.72), (18.68, 1.08, 0.67, 13.51), "0.72 +- 0.05", "18.72 +- 0.27 -> 13.51 +- 0.96"),
    ("0.06 MeV 0.97e13 then 1.0 MeV 1.13e13", "0.06 then 1.0", "0.97e13 then 1.13e13", "IELx 1.6", (21.31, 1.08, 0.81, 18.66), (19.93, 1.09, 0.71, 15.53), "0.83 +- 0.05", "18.66 +- 0.27 -> 15.53 +- 0.91"),
    ("0.06 MeV 0.93e13 then 1.0 MeV 2.64e13", "0.06 then 1.0", "0.93e13 then 2.64e13", "IELx 2.4", (21.33, 1.07, 0.81, 18.50), (19.99, 1.10, 0.72, 15.83), "0.85 +- 0.02", "18.50 +- 0.28 -> 15.83 +- 0.28"),
    ("0.06 MeV 0.90e13 then 1.0 MeV 3.8e13", "0.06 then 1.0", "0.90e13 then 3.8e13", "IELx 3.0", (21.31, 1.07, 0.80, 18.46), (17.89, 1.08, 0.70, 13.57), "0.73 +- 0.11", "18.46 +- 0.46 -> 13.57 +- 2.07"),
    ("0.06 MeV 0.70e13 then 1.0 MeV 1.13e14", "0.06 then 1.0", "0.70e13 then 1.13e14", "IELx 6.9", (21.31, 1.07, 0.81, 18.35), (17.11, 1.06, 0.67, 12.24), "0.67 +- 0.07", "18.35 +- 0.15 -> 12.24 +- 1.34"),
    ("0.06 MeV 0.50e13 then 1.0 MeV 1.9e14", "0.06 then 1.0", "0.50e13 then 1.9e14", "IELx 10.8", (21.27, 1.08, 0.81, 18.50), (12.73, 1.04, 0.61, 8.12), "0.44 +- 0.04", "18.50 +- 0.17 -> 8.12 +- 0.74"),
    ("1.0 MeV 3.8e14", 1.0, "3.8e14", "IELx 20.7", (20.86, 1.07, 0.79, 17.54), (8.22, 1.03, 0.56, 4.77), "0.27 +- 0.05", "17.54 +- 0.71 -> 4.77 +- 0.93"),
]
for name, en, flu, tag, b, a, rf, unc in rows_pin:
    d("L01", PIN, "proton", en, flu, "PCE remaining factor (PCE after / before)", f"PCE {b[3]} %", f"PCE {a[3]} %", rf, unc, "Table 2", "verbatim_table",
      f"{name}; {tag}; before Jsc/Voc/FF = {b[0]} mA/cm2, {b[1]} V, {b[2]}; after = {a[0]}, {a[1]}, {a[2]}; AM1.5G, ex situ")
d("L01", "triple-cation perovskite stack (SRIM)", "proton", "0.06 vs 1.0", "scaled", "fluence of 1.0 MeV protons giving the same NIEL as 0.06 MeV protons", "-", "-", "-", "-", "Results (Fig. 1 text)", "text",
  "factor 37.7: 37.7x higher 1.0 MeV fluence creates the same NIEL as 0.06 MeV (SRIM, perovskite stack). IEL scaling 3.6-27.5x at equal NIEL")
d("L01", "SRIM settings", "proton", "0.06 and 1.0", "100,000 protons, full damage cascade", "displacement energies used (eV)", "-", "-", "-", "-", "Methods", "text",
  "Au 25, C 28, H 10, N 28, O 28, Cs 25, Pb 25, I 25, Br 25, Si 15, In 25, Sn 25, Al 25, Zr 25, Hf 25")
d("L01", "beam", "proton", 0.06, "flux 3.75e10 p/cm2/s", "beam flux", "-", "-", "-", "-", "Methods", "text", "TiH cathode, 3 MV tandem; exposure ex situ")
d("L01", "NIP perovskite", "proton", 0.06, "1e13", "trap band II tDOS", "3e15 cm-3 eV-1", "6e15 cm-3 eV-1", "-", "-", "Results (text; the text also prints 6e16 -> 3e16 for the healing step)", "text",
  "internal inconsistency in the printed exponents; use only the qualitative +100% increase after 0.06 MeV and recovery after dual dose")
d("L01", "NIP perovskite", "proton", 0.06, "1e13", "TRPL long lifetime tau2", "53.9 ns (non-irradiated)", "28.1 ns (single dose)", "0.52 (computed 28.1/53.9)", "-", "Results (text)", "text",
  "dual-dose samples: 36.8 ns (IELx 1.6) and 46.8 ns (IELx 2.4)")
# --- L04 Afshari 2023 ---
AF = "triple-halide perovskite, wide gap ~1.7 eV, AM1.5G PCE 11% pre-irradiation, AM0 simulator for tests; transport layers not stated"
d("L04", AF, "proton", 0.075, "1e13 (flux 3.3e10)", "SRIM total vacancies in absorber", "-", "1.95e12", "-", "-", "Results text", "text", "NIEL-dominated; H vacancies most numerous; full cascade 100,000 protons")
d("L04", AF, "proton", 0.3, "1e14 (flux 7.8e10)", "SRIM total vacancies in absorber", "-", "1.66e12", "-", "-", "Results text", "text", "I vacancies most numerous then Pb")
d("L04", AF, "proton", 1.0, "4e14 (flux 7.8e10)", "SRIM total vacancies in absorber", "-", "1.82e12", "-", "-", "Results text", "text", "I then Pb")
d("L04", AF, "proton", 0.3, "1e14", "Jsc after irradiation", "-", "9.6 mA/cm2", "FF remaining factor ~0.95 (text)", "-", "Results text", "text", "lowest Jsc of the three; other RFs figure-only (Fig. 5)")
d("L04", AF, "proton", 0.075, "1e13", "FF remaining factor", "-", "-", "~0.92", "-", "Results text", "text", "immediately after irradiation")
d("L04", AF, "proton", "0.075, 0.3", "1e13, 1e14", "recovery after 2 months storage", "-", "-", "return to nearly original performance", "-", "Results text", "text", "conditions of storage not stated in the text read")
d("L04", AF, "proton", 1.0, "4e14", "recovery after 2 months storage", "-", "-", "NOT recovered: performance completely lost, irreversibly damaged", "-", "Results text", "text", "consistent with L01 PIN 1.0 MeV 3.8e14: remaining factor 0.27")
# --- L05 Parkhomenko 2024, Table 1 ---
PK = "evaporated glass/ITO/spiro-TTB/CH3NH3PbI3/C60/BCP/Cu"
d("L05", PK, "proton", 0.14, "6e12 total (3 pulses of 2e12, 150 ns each)", "PCE", "13.43 %", "7.14 %", "0.53 (computed 7.14/13.43)", "-", "Table 1", "verbatim_table", "'before' values were measured after transport between continents (some non-radiation loss per the paper)")
d("L05", PK, "proton", 0.14, "6e12", "Voc", "1078.11 mV", "1055.77 mV", "0.98 (computed)", "-", "Table 1", "verbatim_table", "")
d("L05", PK, "proton", 0.14, "6e12", "Jsc", "17.17 mA/cm2", "12.00 mA/cm2", "0.70 (computed)", "-", "Table 1", "verbatim_table", "")
d("L05", PK, "proton", 0.14, "6e12", "FF", "72.38 %", "56.36 %", "0.78 (computed)", "-", "Table 1", "verbatim_table", "")
d("L05", PK, "proton", 0.14, "6e12", "shunt resistance Rsh", "509 MOhm", "94 MOhm (94.4)", "-", "-", "Table 2", "verbatim_table", "series resistance 79.3 -> 197.2 Ohm")
d("L05", PK, "environment note", "-", "1e13 p/cm2", "equivalent exposure", "-", "~30 years at LEO outside the Van Allen belts", "-", "-", "Introduction (citing ref. 31)", "secondary", "")
# --- L06 Khanal 2024 ---
d("L06", "Cs0.2FA0.8Pb(I0.947Br0.053)3 ~500 nm, 1.6 eV; NiOx 15 nm HTL; LiF/C60/BCP ETL; ITO", "proton", "0.045 and 0.95", "1e11 and 1e13 (from a model summary of later sections: verify)", "PV remaining factors", "-", "-", "figure-only (Fig. 3, 35 devices)", "error bars in figure", "Fig. 2-3", "text",
  "unencapsulated; abstract attributes most change to environmental transit effects at the NiOx interface; irradiation appeared to induce thermally activated annealing")
# --- L02 Guidelines ---
d("L02", "perovskite ~500 nm", "proton", "0.05-0.15", "-", "recommended test energy range", "-", "-", "-", "-", "Abstract / text", "text", "creates a representative uniform damage profile")
d("L02", "perovskite", "proton", ">10", "-", "damage per proton relative to 0.05-0.15 MeV", "-", "~1000x less damaging", "-", "-", "Section 'Guidelines for experimental design'", "text", "so far higher fluence is needed for equal displacement damage dose")
d("L02", "perovskite", "proton", "0.05 and 0.15", "-", "SRIM stopping distance", "-", "0.05 MeV: a few hundred nm; 0.15 MeV: ~1000 nm", "-", "-", "text near Fig. 2B", "text", ">50 MeV need ~10 mm of absorber to stop")
d("L02", "orbit environment", "proton vs electron", "-", "annual omnidirectional", "fluence ratio", "-", "electron fluence 100-1000x proton; proton damage far larger per particle", "-", "-", "text near Fig. 1", "text", "ISS, 2000 km, 5000 km, GEO, Juno compared in Fig. 1C-D")
d("L02", "orbit environment", "proton", "<=0.05 vs >50", "-", "fluence ratio", "-", "~1e3 higher fluence at <=0.05 MeV", "-", "-", "text near Fig. 1", "text", "most Earth orbits")
# --- L03 Kum & Kirmani ---
d("L03", "triple-cation PIN perovskite cell (SRIM, LEO spectrum)", "proton", "LEO spectrum (2000 km, 51 deg)", "-", "elemental vacancy mix", "-", "36% I, 28% H, 15% Pb", "-", "-", "Results (Fig. 2c text)", "text", "only ~0.07 MeV protons reproduce this; 1 MeV gives 25% more I, 33% more Pb, 50% fewer H vacancies")
d("L03", "3J III-V (SRIM, LEO spectrum)", "proton", "LEO", "-", "elemental vacancy mix", "-", "InGaP2: 27% In, 27% Ga, 45% P; GaAs: 50% Ga, 50% As", "-", "-", "Results text", "text", "uniform damage needs >0.8 MeV protons for the III-V stack")
d("L03", "orbit environment", "proton", "-", "annual", "fluence comparison", "-", "2000 km altitude has ~3 orders of magnitude higher proton fluence than the ISS (~420 km)", "-", "-", "Introduction", "text", "the study's own orbits are 2000 km LEO and 5000 km MEO, not the ISS")
# --- L23 Kareem & Thaban (read in full) ---
KT = "FTO/MoS2 30 nm/(ThMA)2(MA)2Pb3I10/graphene 25 nm/Au; SCAPS-1D; AM0 1360.4 W/m2, 27 C"
d("L23", KT, "n/a", "-", "-", "optimised PCE / Voc / Jsc / FF", "5.17 % (literature parameters)", "23.03 % / 1.392 V / 29.35 mA/cm2 / 76.64 %", "-", "-", "Sections 3, Scheme 1", "text", "perovskite 450 nm initial; 600 nm optimum used in SRIM")
d("L23", KT, "proton (simulated)", "ISS annual fluence", "1 year, AP-8/SAPPHIRE (their SPENVIS run)", "PCE after irradiation, bare cell", "-", "-", "~0.75 (25% loss, text)", "-", "Fig. 7h-i text", "text", "SIMULATED: SCAPS after adding N_T = fluence x vacancies/ion / thickness (their Eq. 6); no measured data")
d("L23", KT + " + 5 um glass", "proton (simulated)", "ISS annual", "1 year", "PCE after irradiation", "23.03 %", "23.7 %", ">1 (increase attributed to self-healing)", "-", "Section 3 and SI Table S5", "text", "SIMULATED. GEO with 5 um glass: 16.33 %; bare GEO: 0.3 %")
d("L23", KT, "proton (SRIM)", 0.4, "-", "vacancies per ion in perovskite behind 5 um glass", "-", "~5.4", "-", "-", "Section 3, Fig. 7d text", "text", "peak of average vacancies per ion is at 0.1 MeV unshielded (figure-only)")
d("L23", "SiO2 glass (SRIM)", "proton", 0.4, "-", "projected range (stated)", "-", "~5 um", "-", "-", "Section 3, Fig. 7a text", "text", "Fig. 7a curve is ~29% above PSTAR for 2.2 g/cm3 (project finding, tests/test_damage.py)")
d("L23", "ISS environment (their SPENVIS)", "proton vs electron", "-", "annual", "contribution to 1 MeV-electron-equivalent damage in Si", "-", "protons 91-98% in ISS", "-", "-", "Section 3, Fig. 5 text", "text", "electron flux ~150x proton at 0.1 MeV, ~10x at 1 MeV")
d("L23", "SRIM displacement energies (eV)", "-", "-", "-", "Ed", "-", "Cs, Pb, I, S, Au, Mo, Sn 25; C, N, O 28; H 10; Si 15", "-", "-", "Section 2.3", "text", "identical to L01's set")
d("L23", "densities (g/cm3)", "-", "-", "-", "SRIM densities", "-", "Au 19.3, graphene 2.25, MoS2 4.78, FTO 3.38, glass 2.2, 2D-RP 1.85", "-", "-", "Section 2.3", "text", "stack glass 300 nm/FTO 400/MoS2 30/perovskite 600/graphene 25/Au 80 nm; irradiated from the Au side")
# --- L24 Surendra preprint ---
d("L24", "SCAPS-1D: ITO/SnO2/FAMACsPb(IBr)3 500 nm/Spiro-OMeTAD/Au", "proton (assumed)", 1.0, "1e10-1e15", "defect introduction rate k (free parameter)", "-", "1e-3, 10, 1e3 cm-1", "-", "-", "Sec. 2-3, Eq. 2", "text", "N_def = N_i + k*fluence; authors state no experimental k exists for perovskites; degradation evident >1e13 for k = 10")
for mat, kval, src in [("Si", "0.01 cm-1 (1 MeV)", "ref 26"), ("CIGS", "0.02 cm-1 (1 MeV); 1000 cm-1 (4 MeV)", "ref 27"), ("ZnO", "13 cm-1 (1.8 MeV)", "ref 28"), ("GaAs", "20-240 cm-1 (1.8 MeV)", "ref 29")]:
    d("L24", mat, "proton", "-", "-", "literature defect introduction rate k", "-", kval, "-", "-", "Table 3", "secondary", f"quoted from {src} of the preprint, not used as inputs")
# --- Dd method, formulas ---
d("L29", "solar cells (general)", "proton and electron", "-", "-", "Dd definition", "-", "Dd(E) = fluence(E) x NIEL(E) x [NIEL(E)/NIEL(Eref)]^(n-1)", "-", "-", "Equation 1", "text", "Eref typically 1 MeV; the exponent n is needed only for electrons; protons vary linearly with NIEL; n = 1.7 for single-junction GaAs Pmax. Equation reconstructed from a garbled PDF text layer: verify against the paper")
d("L29", "solar cells (general)", "-", "-", "-", "degradation law", "-", "P(Dd) = P0 [1 - C log10(1 + Dd/Dx)]", "-", "-", "Equation 2", "text", "common C for electrons and protons, separate Dx (Dxe, Dxp)")
d("L29", "ground tests", "-", "-", "-", "test geometry", "-", "monoenergetic, normally incident irradiations on bare cells", "-", "-", "Introduction", "text", "space environment is isotropic and omnidirectional; coverglass attenuates the spectra")
d("L32", "InGaP/GaAs/Ge triple- and single-junction cells", "proton", "0.7-3 (listed)", "see Table II", "fit equation", "-", "RF = (1 - A) - C log10(1 + DDD/DDDx)", "-", "-", "Eq. 4", "text", "A, C, DDDx and Ed fitted; Ed found by global minimisation (values figure-only)")
d("L32", "InGaP/GaAs/Ge cells", "electron", 1.0, "1e14, 5e14, 1e15", "irradiation matrix", "-", "-", "-", "-", "Table II text", "text", "proton matrix 0.7 to 3 MeV listed but its row/column parse is ambiguous in the text layer; read the table")
d("L30", "coverglass transport", "proton", "-", "-", "method", "-", "slowed-down spectra computed with the continuous slowing down approximation", "-", "-", "Section 3 text", "text", "supports the CSDA approach of this project's built-in model for protons")
d("L38", "Si cells (JPL method)", "electron / proton", "1 MeV / 10 MeV", "-", "SPENVIS page constants", "-", "1 MeV e- displacement cross section in Si 68e-24 cm2; Isc C constant 4.5-5.5 (e-), 6-7 (p, n) mA/cm2 per decade", "-", "-", "Table 1 and text", "text", "Kinchin-Pease proton total-displacement formula valid for E > 0.1 MeV; damage-equivalent fluences normalised to 1 MeV e- and 10 MeV p")
d("L36", "ISS ~400 km", "proton", "-", "1 year", "model comparison", "-", "AE9/AP9 proton fluences orders of magnitude above model-8 (AP-8) predictions; SPENVIS ~ model-8", "-", "-", "Results text", "text", "SPENVIS AP-8 extrapolates 10 days to the full mission; AE9 electron fluence slightly below model-8; different magnetic-field models")
d("L35", "solar energetic protons", "proton", "0.1-1000", "mission cumulative", "SAPPHIRE energy range", "-", "model extrapolated to cover 0.1 MeV to 1 GeV", "-", "-", "Abstract/Section 1", "text", "PSYCHIC-ESP is the present ECSS standard for long-term SEP fluence")
d("L43", "monolayer CVD MoS2", "proton", "0.15 and 0.59", "1e12", "photoluminescence intensity quenching", "-", "7.5x (150 keV), 1.7x (590 keV)", "-", "-", "Results text", "text", "lower energy creates more defects; Raman structural change negligible; no electrical data")
d("L44", "MoS2 bulk", "proton", 2.0, "up to 5e18 ions/cm2", "magnetisation induced", "-", "-", "-", "-", "Results text", "text", "fluences far beyond space relevance")
d("L15", "Cs0.01MA0.01FA0.98PbI3 cells", "proton", "0.1 and 2", "thresholds", "fluence threshold for PV degradation", "-", "1e13-1e14 (100 keV); 1e14-2.2e15 p/cm2 (2 MeV)", "-", "-", "Abstract", "abstract_level", "attributed to radiolysis forming PbI2")
d("L17", "perovskite and organic cells", "suborbital flight", "-", "~7 min in space", "power density", "-", ">14 mW/cm2 (perovskite), >7 (organic)", "-", "-", "Abstract", "abstract_level", "not a radiation-damage measurement")

# ---------------- supplied_fulltext: rows from the full texts supplied by the user ----------------
# --- L27 PRX Energy 2025, Table I (AIMD average threshold displacement energy vs SRIM default, eV) ---
for _mat, _vals in {"FAPbI3": [("I", 10, 28), ("Pb", 7, 25), ("N", 20, 28), ("C", 20, 28), ("H", 20, 10)],
                    "MAPbI3": [("I", 9, 28), ("Pb", 8, 25), ("N", 11, 28), ("C", 11, 28), ("H", 11, 10)],
                    "CsPbI3": [("I", 17, 28), ("Pb", 10, 25), ("Cs", 23, 25)]}.items():
    for _el, _ed, _srim in _vals:
        d("L27", _mat, "-", "-", "-", f"threshold displacement energy, {_el}", f"SRIM default {_srim} eV", f"AIMD average {_ed} eV", "-", "-", "Table I", "verbatim_table",
          "AIMD gives lower Ed than the usual SRIM default for most species (H is the exception); the paper's Monte Carlo with AIMD Ed gives more vacancies; relevant to any NIEL built for these lattices. Not computed here for (ThMA)2(MA)2Pb3I10.")
# --- L11 Lang 2016 ---
d("L11", "MAPbI3 p-i-n (PEDOT:PSS/MAPbI3/PCBM), initial PCE 12.1%", "proton", 68, "1.02e13 total, flux 1.68e9 cm-2 s-1 (101 min)", "irradiation conditions", "-", "-", "-", "-", "Section 2 text", "text",
  "three identical cells; cyclotron at HZB; illuminated through the glass substrate; in-situ J-V")
d("L11", "MAPbI3 p-i-n", "proton", 68, "up to 1e12", "photovoltaic parameters", "-", "negligible degradation (abstract and text)", "~1", "-", "Abstract", "text", "reported by the authors; Jsc drop begins above ~2e11 per the review L21 reading of Figure 4a")
d("L11", "MAPbI3 p-i-n", "proton", 68, "1e13", "Jsc change after correcting photo-degradation and glass colour-centres", "-", "Jsc changes by only ~20%; Voc constant", "~0.8 (Jsc only)", "-", "Abstract", "text",
  "the authors separate proton damage from light-soaking and substrate transmittance loss; the raw PCE fell more (L21 Table 1 lists 12.1% -> 4.84%, secondary)")
d("L11", "MAPbI3 p-i-n", "proton", 68, "after irradiation stops", "self-healing", "-", "Jsc partly recovers at room temperature once irradiation is terminated", "-", "-", "Section 2 text", "text", "attributed by the authors to ion/atom migration with a small barrier")
# --- L09 Lang 2020 ---
d("L09", "perovskite/CIGS tandem (quartz-encapsulated)", "proton", 68, "2e12", "efficiency retained", "-", ">85% of initial (abstract); perovskite sub-cell unaffected", ">0.85", "-", "Abstract", "text",
  "degradation located in the CIGS bottom cell and the NiOx-based recombination layer; operando measurement")
d("L09", "perovskite/silicon-heterojunction tandem", "proton", 68, "2e12", "efficiency retained", "-", "~1% of initial (abstract)", "~0.01", "-", "Abstract", "text", "radiation-induced recombination centres in silicon")
d("L09", "ISS-orbit equivalence (authors' SRIM calculation)", "proton", 68, "2e12", "orbit equivalence statement", "-", "2e12 p/cm2 at 68 MeV is equivalent to >50 years at ISS orbit", "-", "-", "Section 'Damage profile' and Supplemental Information (not read)", "text",
  "an equivalence derived by the authors from SRIM damage profiles for their quartz-encapsulated tandem stack versus a polyenergetic, omnidirectional ISS spectrum (details in the Supplemental Information, not read). Our reading: it is a calculation, not a measurement at the ISS spectrum, and it is specific to their stack and shielding")
d("L09", "test-energy argument", "proton", 68, "-", "why 68 MeV", "-", "68 MeV penetrates the encapsulation that stops E < 1 MeV protons; damage is then uniform through the stack", "-", "-", "Section 'Damage profile'", "text",
  "the authors state that damage from low-energy (E < 1 MeV) protons confined to the top layers 'will not be seen in orbit' for their shielded configuration")
# --- L10 Lang 2021 ---
d("L10", "all-perovskite 2J tandem, ~1.56 um total active layer", "proton", 68, "1e13", "efficiency retained under AM0", "-", ">94% of initial (abstract: degradation <6%)", ">0.94", "-", "Abstract", "text",
  "III-V 3J on Ge degrade by >22% at the same dose per the authors; they equate 1e13 p/cm2 (68 MeV) to >100 years near-Earth and >10 years GEO")
d("L10", "orbit equivalence (authors' calculation)", "proton", 68, "1e13", "orbit equivalence statement", "-", "equivalent to >100 years near-Earth orbit through a 50 um cover foil, omnidirectional 4pi irradiation", "-", "-", "Section on damage profile", "text",
  "the damage-profile simulation in the same section assumes omnidirectional 4pi irradiation through a 50 um cover foil and cited ISS/Starlink/Europa spectra; the exact basis of the >100-year figure is in the Experimental section/SI, which was not read")
# --- L12 Miyazawa 2018 ---
_EB = "P3HT/MAPbI3 (TiO2 ETL; P3HT HTL)"
for _par, _c1, _c2, _c3, _avg, _ctl, _si, _iii in [("Jsc", 95, 100, 100, 98, 96, 80, 82), ("Voc", 100, 97, 94, 97, 100, 80, 82), ("FF", 100, 103, 85, 96, 104, 93, 92), ("Pmax", 95, 100, 80, 92, 100, 60, 62)]:
    d("L12", _EB, "electron", 1.0, "1e16", f"remaining factor of {_par} (Table 1, corrected version)", "-", f"Cells 1-3: {_c1}/{_c2}/{_c3}%; average {_avg}%; unexposed control cell {_ctl}%; crystalline Si {_si}%; InGaP/InGaAs/Ge {_iii}%", f"{_avg/100:.2f}",
      "average of 3 cells only (no standard deviation in the table)", "Table 1", "verbatim_table",
      "column order checked against the rendered page; Si and III-V columns are literature values (Yamaguchi 1996; Cho 2009) not measured by the authors; the 2018 correction fixed the Cell 2 column")
d("L12", _EB, "electron", 1.0, "1e16", "summary in text", "-", "Jsc 99 +/- 4%, Voc 97 +/- 3%, PCE 93 +/- 13% of initial (3 cells)", "0.93", "+/- 13% (PCE)", "Text under Table 1", "text", "the text's PCE value (93%) differs from the table average of Pmax (92%); both are as printed")
d("L12", "P3HT/MAPbI3 and FA/MA Pb(I,Br)3 cells", "proton", 0.05, "1e12-1e15 (flux 3e11 cm-2 s-1)", "test conditions", "-", "irradiated from the Au side to avoid the thick glass; SRIM places 50 keV protons in the perovskite layer", "-", "-", "Proton section", "text",
  "the authors argue 68 MeV is too high to stop protons in the perovskite layer; the flux is ~1e7 times the natural LEO value")
d("L12", "MAPbI3 and FAMAPb(IBr)3 cells (groups of 4-5)", "proton", 0.05, "up to 1e14", "photovoltaic performance", "-", "'high stability and tolerance'; FAMAPb(IBr)3 shows a sign of degradation in EQE at 1e14; no XRD change, no PbI2 colour change", "-", "-", "Proton section; Figures 4-5 (values figure-only)", "text", "numerical remaining factors are in figures, not tabulated")
d("L12", "FAMAPb(IBr)3 cells (group of 10)", "proton", 0.05, "1e15", "PCE", "-", "cells start degrading; some retain activity with about half of the PCE", "~0.5 (some cells)", "-", "Proton section", "text", "authors' wording")
# --- L13 Li 2022, Table 1 ---
_LI = "ITO/SnO2/FA0.95Cs0.05PbI3 (650 nm)/spiro-OMeTAD/Au, quartz substrate"
for _pt, _e, _f, _pre, _post in [("proton", 3.0, "1e11", 18.49, 17.39), ("proton", 3.0, "1e12", 19.18, 17.34), ("proton", 3.0, "1e13", 15.80, 16.71),
                                 ("electron", 1.0, "1e14", 20.53, 10.50), ("electron", 1.0, "1e15", 20.30, 9.62), ("electron", 1.0, "1e16", 19.45, 4.05)]:
    d("L13", _LI, _pt, _e, _f, "PCE (%) pre -> post", _pre, _post, f"{_post/_pre:.3f}", "none given (one cell per condition as tabulated)", "Table 1", "verbatim_table", "remaining factor computed as post/pre; spread between cells not reported")
d("L13", _LI, "proton", 3.0, "1e11-1e13", "conditions", "-", "flux stated as 1e11 cm-2 s-1 in one place and 1e8-6.5e8 in another; electron fluence range stated as 1e11-1e13 in text but 1e14-1e16 in Table 1", "-", "-", "Section 2.1, 2.2", "text",
  "inconsistencies as printed; the table values were used")
# --- L16 Xue 2023 (Acta Phys. Sin.) ---
d("L16", "FTO/SnO2 (~50 nm)/MAPbI3 (~500 nm)/spiro-OMeTAD (~200 nm)/Au (70 nm), n-i-p, ~15 cells per energy", "proton", "0.1, 2.0, 10, 20", "see rows", "device and incidence", "-", "protons incident on the Au side, normal incidence; effective area 1.5 cm2", "-", "-", "Section 2", "text", "Au-side incidence differs from a glass-side (coverglass) flight geometry")
d("L16", "same", "proton", 0.1, "<=1e13", "PV parameters", "-", "essentially unchanged", "~1", "group of 3-6 cells; error bars in figure", "Section 3.1", "text", "SRIM range of 0.1 MeV protons 0.9 um: stops mostly in the FTO layer")
d("L16", "same", "proton", 0.1, "1e14", "remaining factors", "-", "Jsc and FF fell by ~50%, PCE by ~85%, Voc by ~10%", "PCE ~0.15", "group of 3-6 cells", "Section 3.1", "text", "authors suggest ('probably mainly') degradation of the carrier-transport layers (spiro-OMeTAD) rather than the perovskite; they cite 1e14 at 0.1 MeV as the >10-year LEO fluence (their ref. 10, not checked)")
d("L16", "same", "proton", 2.0, "1e14", "PV parameters", "-", "unchanged", "~1", "-", "Section 3.1", "text", "authors: damage efficiency of 2 MeV at least 10x lower than 0.1 MeV")
d("L16", "same", "proton", 2.0, "2.2e15", "remaining factors", "-", "Jsc and PCE fall to 0; Voc falls to 50%", "PCE ~0", "-", "Section 3.1", "text", "MAPbI3 fully decomposed to PbI2 (XRD); Au electrode partly delaminated; spiro swelling")
d("L16", "same", "proton", "0.1 and 2.0", "1e14 and 2.2e15", "SRIM comparison", "-", "equal displacement-damage dose in the perovskite layer; ~6x higher electronic energy deposition at 2 MeV", "-", "-", "Section 3.1", "text",
  "the two cases do not give equal degradation: ionisation-driven decomposition at 2.2e15 vs transport-layer failure at 1e14, so one SRIM displacement number does not predict cell loss")
d("L16", "glass substrate", "proton", "10 and 20", "3e9-1e12", "substrate colour centres", "-", "transmittance of glass reduced; annealed at room temperature or 100 C", "-", "-", "Abstract", "text", "coverglass/substrate transmittance is a separate loss channel not in this project")
# --- L21 Romano 2022 review (secondary statements) ---
d("L21", "review statement", "proton", 68, "1e12", "orbit equivalence", "-", "~50 years at ISS orbit (altitude ~400 km), citing ref. 41", "-", "-", "Section on the space environment", "secondary", "a restatement of a 68 MeV test-dose equivalence; it carries no information on the sub-MeV protons that dominate damage behind thin coverglass")
for _arch, _e, _dose, _i, _f, _ref in [("ITO/NiO/MAPbI3/PCBM/Ag", "0.05", "1e12", 12.3, 5.16, "132"), ("glass/ITO/PEDOT:PSS/CH3NH3PbI3/PCBM/BCP/Ag", "68", "1e13", 12.1, 4.84, "71 (= L11)"),
                                       ("quartz/AZO/SnO2/Cs0.05(MA0.17FA0.83)0.95Pb(I0.83Br0.17)3/Spiro-OMeTAD/Au", "0.15", "1e15", 15.0, 3.0, "117"),
                                       ("glass/FTO/TiO2/MAPbI3-xClx/P3HT/Au", "0.05", "1e15", 4.8, 5.3, "70 (probably L12; not checked)"), ("quartz/ITO/PTAA/Cs0.05MA0.17FA0.83Pb(I0.83Br0.17)3/C60/BCP/Cu", "68", "1e12", 18.8, 17.86, "7")]:
    d("L21", _arch, "proton", _e, _dose, "initial -> final PCE (%), review Table 1", _i, _f, f"{_f/_i:.2f}", "-", f"Table 1 (ref {_ref})", "secondary",
      "the review states that some PCE values were back-calculated from remaining factors or read from curves; light-soaking and substrate effects are not separated; do not treat as primary data")
# --- L25 Rasmetyeva 2024 ---
d("L25", "halide perovskites (MAPbI3, FAPbI3, FAPbBr3, CsPbI3, mixed cations)", "proton", "0.15, 3.0, 18", "-", "method", "-", "SRIM ionisation/displacement/heating plus SCAPS device simulation; no measured cell data", "-", "-", "Abstract", "text",
  "simulation only; authors conclude FA/Cs and mixed-cation compositions are the most stable towards vacancy formation and that simple plastic films suffice against low-energy protons; the film-thickness claim is not a test of any coverglass thickness")
d("L25", "perovskite film", "proton", 0.15, "-", "shielding statement", "-", "150 keV protons easily shielded by a back electrode ~2 um thick", "-", "-", "Section on range", "text", "stated by the authors; not verified here")
# --- L37 JPL Solar Cell Radiation Handbook ---
d("L37", "solar cells (handbook method)", "electron and proton", "-", "-", "method", "-", "defines the 1 MeV equivalent electron fluence concept and computes equivalent fluences for the trapped environment", "-", "-", "Abstract and Chapter 3-5 text", "text",
  "built around silicon-cell theory (the chapters read); a 1982 handbook, so it contains no perovskite damage coefficients; other cell types in its data tables were not checked. Tables not extracted")

data = pd.DataFrame(D)
papers.to_csv("literature/papers.csv", index=False, encoding="utf-8")
data.to_csv("literature/data_points.csv", index=False, encoding="utf-8")
print(len(papers), "papers;", papers.access.value_counts().to_dict())
print(len(data), "data rows;", data.verification.value_counts().to_dict())
