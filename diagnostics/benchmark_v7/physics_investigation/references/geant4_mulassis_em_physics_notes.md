# Geant4 10.1.p03 / MULASSIS: proton EM stopping-power treatment (research notes)

Purpose: citable facts for explaining why the CSDA model gives 5-45 % lower perovskite dose than MULASSIS
(QBBC, tag ml-v01-26, geant4-10-01-patch-03).

Confidence labels: HIGH = read directly in 10.1.3 source / our own report; MED = inferred from verified
facts; LOW = secondary / later-release doc / not checkable.
Status labels: [10.1 VERIFIED], [LATER-RELEASE ONLY], [NOT FOUND], [UNREACHABLE].

How "10.1.p03" was verified: I read the Geant4 source at GitHub tag `v10.1.3`
(https://github.com/Geant4/geant4, raw files under
`https://raw.githubusercontent.com/Geant4/geant4/v10.1.3/source/...`). I assume tag v10.1.3 == geant4-10-01-patch-03
(naming convention; the module History files in that tag are dated up to 30 Apr 2015, emstand-V10-00-57).
The tag was not independently confirmed as byte-identical to the tarball MULASSIS was built against.
The online Physics Reference Manual (PRM) is the *current* release; the 10.1 PRM itself was not retrievable
(a Scribd copy exists but only its table of contents was visible). PRM statements below are therefore
[LATER-RELEASE] wording, and each is cross-checked against the 10.1.3 code where possible.

---------------------------------------------------------------------------------------------------

## 0. Headline findings (most relevant to the 5-45 % gap)

1. [10.1 VERIFIED, HIGH] Proton ionisation in QBBC = G4hIonisation with G4BraggModel (< 2 MeV) and
   G4BetheBlochModel (> 2 MeV). Bethe-Bloch above 2 MeV is *rescaled* so it equals the Bragg value at 2 MeV
   (smoothing term decays as 1/T). So any difference between the low-energy parameterisation Geant4 used and a
   NIST/PSTAR-like CSDA table at 2 MeV propagates to higher energies (diminishing as 1/T).
2. [10.1 VERIFIED, HIGH] In 10.1.3 the old ICRU49 *molecular* proton table inside G4BraggModel (the one that
   contained "SiO_2", "Graphite", "H_2O", ...) is **disabled**: `HasMaterial()` returns false (the code is
   commented out). Instead, G4BraggModel takes tabulated NIST PSTAR electronic stopping powers (G4PSTARStopping)
   when the material is a NIST material (matched by G4 *name*, e.g. G4_SILICON_DIOXIDE, G4_Au) or has a
   *chemical formula* string in {Al_2O_3, CO_2, CH_4, (C_2H_4)_N-Polyethylene, (C_2H_4)_N-Polypropylene,
   (C_8H_8)_N, C_3H_8, SiO_2, CsI, H_2O, H_2O-Gas, Graphite}. Otherwise: pure elements use the ICRU49/Ziegler
   5-parameter elemental fit; compounds use Bragg additivity (with Ziegler-Manoyan chemical factor only for
   the 53 listed molecules).
3. [MED] Our MULASSIS materials are user-defined (`/geometry/material/add Silicon_dioxide Si-O2 2.2` etc.),
   and the report prints names such as "Silicon_dioxide", "Gold", "Graphene", "ThMA2MA2Pb3I10", not
   G4_* names. Unless MULASSIS also sets a G4 chemical formula string (not visible in the report; MULASSIS
   source not inspected), none of our layers match the PSTAR name/formula lists, so below 2 MeV they would
   use ICRU49/Ziegler elemental parameterisations with Bragg additivity for compounds (no chemical factor),
   NOT PSTAR SiO2. This is the main thing to test/flag. Not confirmed.
4. [OUR REPORT, HIGH] The cut values printed in the MULASSIS report show the layer materials sit in
   `DefaultRegionForTheWorld` with **100 um** range cuts (e- thresholds 88-350 keV), not the intended 1 um /
   10 nm. See section 3. Consequence: no delta electrons are produced by protons below ~40 MeV
   (perovskite); all collision loss is deposited locally by the continuous process.
5. [10.1 VERIFIED, HIGH] G4NuclearStopping is **not** registered in 10.1.3 G4EmStandardPhysics (used by
   QBBC). It is registered only in option3, option4 and Livermore constructors. So no nuclear stopping in
   QBBC runs. (The current PRM says it is "active by default" - misleading; see section 2.)
6. [OUR REPORT, HIGH] Geant4 computed mean ionisation potentials (printed "Imean") for our materials:
   SiO2 125.66 eV, Au 790 eV, C 81 eV, perovskite 406.98 eV, MoS2 292.7 eV, FTO(SnO2) 328.2 eV. These are
   Geant4's default composition-derived values, not ICRU/NIST compound values (NIST SiO2 = 139.2 eV; from memory,
   not re-verified here). They enter Bethe-Bloch above 2 MeV only.
   Arithmetic: a 139.2 -> 125.7 eV drop raises SiO2 stopping ~2 % at 10 MeV (my calculation, ln-term only).

---------------------------------------------------------------------------------------------------

## 1. EM constructor used by QBBC and proton processes

### 1.1 QBBC uses default G4EmStandardPhysics (not option0/3/4)
- Source: `.../physics_lists/lists/src/QBBC.cc` at tag v10.1.3
  https://raw.githubusercontent.com/Geant4/geant4/v10.1.3/source/physics_lists/lists/src/QBBC.cc
- Statement: QBBC registers `new G4EmStandardPhysics(ver)` (also G4EmExtraPhysics, G4DecayPhysics,
  G4HadronElasticPhysicsXS, G4StoppingPhysics, G4IonPhysics, G4HadronInelasticQBBC, G4NeutronTrackingCut);
  default cut value 0.7 mm in the list itself.
- Status: [10.1 VERIFIED]. Confidence: HIGH.
- Caveat: that MULASSIS builds exactly this G4 reference list for `/phys/scenario QBBC` is [NOT FOUND]
  (MULASSIS source not read). SPENVIS manual says: other (non-EM-only) sources use QBBC; EM-only sources use
  Geant4 Option 3 (see 5.3). MED confidence that it is the standard G4 QBBC.
  "option0" is not a Geant4 constructor name in 10.1; the default is G4EmStandardPhysics.

### 1.2 Proton EM processes in G4EmStandardPhysics (10.1.3)
- Source: https://raw.githubusercontent.com/Geant4/geant4/v10.1.3/source/physics_lists/constructors/electromagnetic/src/G4EmStandardPhysics.cc
- Statement: for "proton": multiple scattering = G4MuMultipleScattering with G4WentzelVIModel (all energies),
  plus G4hIonisation, G4hBremsstrahlung, G4hPairProduction and G4CoulombScattering (single scattering, added
  04 Feb 2014 per constructors History, "smoother transition from EM to hadronic scattering").
  No G4NuclearStopping. No G4UrbanMscModel for protons.
- Status: [10.1 VERIFIED]. Confidence: HIGH.

### 1.3 G4hIonisation model structure
- Source: https://raw.githubusercontent.com/Geant4/geant4/v10.1.3/source/processes/electromagnetic/standard/src/G4hIonisation.cc
- Statement (code): eth = 2 MeV * m/m_p; model 1 = G4BraggModel (low limit = G4EmParameters::MinKinEnergy,
  high limit eth) with G4IonFluctuations; model 2 = G4BetheBlochModel (eth to MaxKinEnergy) with
  G4UniversalFluctuation. Step function `SetStepFunction(0.2, 0.1*mm)`.
  Default G4EmParameters in 10.1.3: MinKinEnergy = 0.1 keV, MaxKinEnergy = 10 TeV
  (https://raw.githubusercontent.com/Geant4/geant4/v10.1.3/source/processes/electromagnetic/utils/src/G4EmParameters.cc).
- Status: [10.1 VERIFIED]. HIGH.

### 1.4 G4BraggModel in 10.1.3 (the key behaviour)
- Source: https://raw.githubusercontent.com/Geant4/geant4/v10.1.3/source/processes/electromagnetic/standard/src/G4BraggModel.cc
  and .../standard/include/G4NISTStoppingData.hh, .../standard/src/G4PSTARStopping.cc (+ .hh).
- Statements (paraphrase of code logic, `DEDX()`):
  1. If the material is in the PSTAR set (name in the 74-entry NIST list incl. G4_Au, G4_C, G4_Mo, G4_Si,
     G4_SILICON_DIOXIDE, G4_GRAPHITE_POROUS..., or chemical formula in the 12-entry list incl. "SiO_2" and
     "Graphite"): electronic dE/dx from tabulated PSTAR data (G4PSTARStopping::GetElectronicDEDX).
  2. The in-code ICRU49 molecular fit table (11 molecules: Al2O3, CO2, CH4, polyethylene, polypropylene,
     polystyrene, C3H8, SiO2, H2O, H2O-gas, Graphite) exists in `StoppingPower()` but `HasMaterial()` is
     `return false;` with the original body commented out, so that path is dead in 10.1.3. (History:
     24 May 2011 emstand-V09-04-25 "use ASTAR and PSTAR parameterisations for molecules from list of ICRU'49".)
     => "SiO_2" and "Graphite" are among the ICRU49 molecule list, but in 10.1.3 they are served by PSTAR
     tables via the chemical formula match, not by the in-code fit.
  3. Pure element (not PSTAR): `ElectronicStoppingPower(Z, T)`, ICRU49 (Ziegler-type) 5-parameter fit
     per element (Z 1-92); special carbon treatment below 40 keV (sqrt scaling); free-electron-gas
     sqrt(T/10 keV) scaling below 10 keV/amu for other elements.
  4. Compound listed in Ziegler & Manoyan (1988) table (53 molecules, by chemical formula): Bragg additivity
     of elemental fits times a "chemical factor" tied to experimental value at 125 keV
     (`MolecIsInZiegler1988`, `ChemicalFactor`).
  5. Any other compound: pure Bragg additivity (sum of elemental stopping weighted by atom density).
  6. Below `lowestKinEnergy` = 1 keV: dE/dx(1 keV)*sqrt(T/1 keV). Model valid down to MinKinEnergy 0.1 keV.
  7. Restricted dE/dx = tabulated electronic stopping + delta-ray term above cut (cut < Tmax); charge
     square factor applied.
- Release-note items about G4BraggModel for 10.1: spin correction added; "restore access to NIST stopping data
  by chemical formula, not only by material name" (21 Jul 2014, emstand-V10-00-38); static PSTAR pointer.
  Release notes: https://geant4.web.cern.ch/download/release-notes/notes-v10.1.0.html
  (History source: .../source/processes/electromagnetic/standard/History at tag v10.1.3).
- Status: [10.1 VERIFIED]. HIGH for code reading. MED for the application to our materials (item 3 of the
  headline list).
- Whether PSTAR tables contain exactly the same values as ICRU49 report tables: not checked (NIST PSTAR is
  built from ICRU49 for protons >= 1 keV; from memory, not verified here).

### 1.5 G4BetheBlochModel (> 2 MeV) and corrections
- Source: https://raw.githubusercontent.com/Geant4/geant4/v10.1.3/source/processes/electromagnetic/standard/src/G4BetheBlochModel.cc
  and .../utils/src/G4EmCorrections.cc.
- Statement (code): restricted Bethe-Bloch with spin-1/2 term, Sternheimer density correction (from material
  parameters), shell correction `-2*corr->ShellCorrection` (K + L + outer shells), and
  `HighOrderCorrections` = 2*(Barkas + Bloch) + Mott term (Ashley-Ritchie/Ahlen; comment says Barkas valid
  < 0.5 MeV but the correction is added for all energies in the model). Mean excitation energy I from
  `material->GetIonisation()` (the printed Imean).
  PRM (current release) formula: F = G - S + 2(zL1 + z^2 L2): Mott G = pi*alpha*z*beta, Barkas L1,
  Bloch z^2 L2 = -y^2 sum 1/(n(n^2+y^2)), finite-size S (> few hundred GeV); shell correction "about 10 %
  for protons at 2 MeV".
  https://geant4.web.cern.ch/documentation/dev/prm_html/PhysicsReferenceManual/electromagnetic/charged_hadron_incident/hion.html
  [LATER-RELEASE wording; consistent with code]. PRM also states: Bethe-Bloch within ~2 % above 10 MeV.
- Status: [10.1 VERIFIED] for code; PRM text LATER-RELEASE. HIGH/MED.
- Detail from PRM: the high-order term F is omitted from the dE/dx tables and applied at run time as an extra
  per-step loss (`dT' = 2 pi r_e^2 m c^2 n_el z^2/beta^2 F ds`). Only the PRM says this; I did not trace the
  10.1.3 code path for it. MED/LOW.

### 1.6 Smoothing between models (2 MeV)
- Source (code): https://raw.githubusercontent.com/Geant4/geant4/v10.1.3/source/processes/electromagnetic/utils/src/G4EmModelManager.cc
  (FillDEDXVector): at each model boundary `del = (dedx_low(E0)/dedx_high(E0) - 1)*E0` and
  `dedx_high *= (1 + del/E)` for E above E0.
- PRM formula: S(T) = S_H(T) + (S_L(T_lim) - S_H(T_lim)) T_lim/T (same URL as 1.5) [LATER-RELEASE, consistent].
- Status: [10.1 VERIFIED]. HIGH. Practical effect: Bethe-Bloch above 2 MeV is shifted by a term decaying as
  1/T; at 4 MeV the offset is half of the 2 MeV mismatch, at 20 MeV one tenth.

### 1.7 Low-energy ions / below ~100 keV
- 10.1.3 Bragg: see 1.4 (sqrt scaling below 1 keV; carbon-specific below 40 keV; free-electron-gas scaling
  elementally below 10 keV/amu). The protons tracked down to 0.1 keV table minimum.
- No G4NuclearStopping (section 2). No dedicated ion-solid model for protons in QBBC. PRM statement that
  energy loss of antiprotons is held constant below 10 keV is for antiprotons (ICRU73QO), irrelevant here.
- Status: [10.1 VERIFIED] code. HIGH.

---------------------------------------------------------------------------------------------------

## 2. Nuclear stopping

- [10.1 VERIFIED] 10.1.3 constructors:
  `grep NuclearStopping` hits only G4EmStandardPhysics_option3.cc (pnuc registered for ions/alpha/GenericIon,
  `pnuc->SetMaxKinEnergy(MeV)`), G4EmStandardPhysics_option4.cc (same) and G4EmLivermorePhysics.cc.
  G4EmStandardPhysics (default), option1 and option2: zero hits. => QBBC (default EM) has no nuclear stopping
  for protons or ions. Sources:
  https://raw.githubusercontent.com/Geant4/geant4/v10.1.3/source/physics_lists/constructors/electromagnetic/src/G4EmStandardPhysics.cc
  and `..._option3.cc`, `..._option4.cc` in the same directory. HIGH.
- Process history (standard/History at v10.1.3): G4NuclearStopping/G4ICRU49NuclearStoppingModel exist
  at least since 2012 (27 Jul 2012 emstand-V09-05-42: upper limit for protons reduced from 100 MeV to 1 MeV
  "for CPU performance reasons"). In options 3/4 the process is capped at 1 MeV by `SetMaxKinEnergy(MeV)`.
- Current PRM wording (hion.html, URL in 1.5): "G4NuclearStopping (since Geant4 v9.3) ... active by default,
  ICRU49 parameterisation, G4ICRU49NuclearStoppingModel." [LATER-RELEASE wording; for QBBC in 10.1.3 it
  is contradicted by the source above - "default" there refers to being part of options that include it].
  Treat as LOW for QBBC.
- Release notes 10.1 (https://geant4.web.cern.ch/download/release-notes/notes-v10.1.0.html): no EM-constructor
  item adding nuclear stopping to the default G4EmStandardPhysics was found in the part I could read
  (about 100 000 of 114 517 characters read; remainder not read). The summariser reported no nuclear stopping
  mention in the 10.1 or 10.2 release notes (10.2 notes https://geant4.web.cern.ch/download/release-notes/notes-v10.2.0.html,
  last 1 604 characters not read). Not a proof of absence. For 10.1.3 the source is the authority.
- Magnitude (plausibility only): for MeV protons nuclear stopping is of order 0.1 % or less of electronic;
  from memory of NIST PSTAR, NOT verified in this session. Do not cite as fact.
- MULASSIS-specific EM options: SPENVIS page says EM-only sources use "emstandard_opt3"; nothing found that
  adds nuclear stopping or changes EM params for QBBC runs. [NOT FOUND for ml-v01-26.]

---------------------------------------------------------------------------------------------------

## 3. Fluctuations, multiple scattering, cuts, delta electrons

### 3.1 Energy-loss fluctuations (10.1.3)
- Source: https://raw.githubusercontent.com/Geant4/geant4/v10.1.3/source/processes/electromagnetic/standard/src/G4UniversalFluctuation.cc
  and G4hIonisation.cc (1.3).
- Statement (code): proton Bethe-Bloch region (> 2 MeV) -> G4UniversalFluctuation (Urban/Glandz-type model,
  History: "08-08-10 width correction ... better results for thin targets", "06-02-11 correction for very
  small losses"). Gaussian (Bohr) regime only when mean loss >= 10 * Tmax (Tmax = max energy transfer below
  cut) and thick-target condition; otherwise the Poisson/excitation+ionisation sampling with `minLoss` 10 eV.
  Below 2 MeV (Bragg model) -> G4IonFluctuations (and G4BohrFluctuations is only included in headers).
  For a 0.6 um layer the mean loss (order a few keV at 10 MeV) is far below 10*Tmax (Tmax is itself
  limited by the cut) so the non-Gaussian regime applies; the mean is the restricted dE/dx*step by design
  (I did not verify mean-preservation by reading the full sampling code; MED).
- Release note 10.1: "G4UniversalFluctuations: adapted for vectorised use of random engine ... algorithm
  is unchanged." Same release-notes URL as above.
- Status: [10.1 VERIFIED]. HIGH for model selection, MED for mean preservation.
- Implication: MULASSIS dose in a thin layer is a Monte-Carlo mean of actual energy deposition (with range
  straggling and fluctuations through preceding layers), a CSDA model is a continuous-slowing-down mean
  with no straggling. Straggling matters most for protons near the end of range in the 5-100 um SiO2 stack
  (my reasoning, not a cited fact).

### 3.2 Multiple scattering for protons
- [10.1 VERIFIED] 10.1.3 G4EmStandardPhysics: G4WentzelVIModel (via G4MuMultipleScattering) + G4CoulombScattering
  for proton, pi, K, mu (see 1.2). Urban msc is used for e+- below 100 MeV, WentzelVI above. HIGH.
  Release 10.1 notes list changes to G4WentzelVIModel (single-scattering factor 1.5 -> 1.25, lateral
  displacement refinement, improved single-scattering transition) and G4UrbanMscModel.
  For normal incidence, msc mostly lengthens path (cos theta), small effect at MeV-GeV for 5-100 um, slightly
  larger path near end of range (reasoning, not cited).

### 3.3 Production cuts and delta electrons: what our macro actually did
- Our files: E:\...\diagnostics\benchmark_v7\native_exports\t025\t025_planar_macro.txt and
  t025_planar_mlr.txt.txt (also t025_dose_* identical in this respect).
- Macro: `/phys/cuts/global/default 1.000E-02 um` (10 nm), global gamma/e-/e+ 10 nm; then
  `/phys/region/add region_01`, `/phys/region/add layer region_01 N` (N=1..7),
  `/phys/cuts/region/setcut region_01 0.01 um`, and `cutperparticle region_01 gamma|e-|e+ 1 um`.
- Report (t025_planar_mlr.txt.txt "Physics Definition"): "Simulation scenario: QBBC", "Applied default cuts: 10 nm";
  `DefaultRegionForTheWorld` GammaCutLength = ElectronCutLength = PositronCutLength = **100 um**, and under it
  "Cuts in Energy" are listed for all seven materials: e- thresholds
  SiO2 120.07 keV, Au 349.5 keV, Graphene 127.6 keV, perovskite **88.14 keV**, MoS2 170.3 keV, FTO 131.0 keV;
  gamma 1.4-40 keV; p 10 keV. Regions `region_01` (1 um) and "layer region_01 1..7" (10 nm) are printed
  with an **empty** "Cuts in Energy:" list.
- Interpretation [MED-HIGH]: the energy thresholds actually used in the layers are those listed under the
  default region; the 1 um / 10 nm region cuts apply to regions that hold no material couples (the
  `/phys/region/add layer region_01 N` lines created regions literally named "layer region_01 N"). The
  intended 1 um/10 nm cuts did not take effect on the layers.
  I did not run anything; this is read directly from the printed report.
- Geant4 mechanics:
  * Range cut -> energy threshold per material-cuts couple (PRM setcuts page; cut in range converts to energy
    with a simple Seltzer-Berger-like range formula for e-/e+; absorption length for gammas; minimum
    energy limit 990 eV in the 10.1 report vs 1 keV in current PRM):
    https://geant4.web.cern.ch/documentation/dev/prm_html/PhysicsReferenceManual/electromagnetic/energy_loss/setcuts.html
    [LATER-RELEASE wording].
  * Delta electrons are only produced for energy transfers above the threshold; the rest of the
    collision loss is the "restricted" continuous loss, deposited along the step (energy-conserving local
    deposition). G4hIonisation default has no sub-cutoff regime (not enabled in constructor). [10.1 VERIFIED
    by reading G4hIonisation.cc: no SetSubCutoff]. HIGH for local deposition of sub-threshold transfers.
  * Proton Tmax (my calculation, kinematics): any delta production above the threshold requires
    Tmax > cut. For perovskite (88.14 keV) this starts at proton kinetic energy about 39.7 MeV; SiO2
    (120 keV) 53.6 MeV; graphene 56.9 MeV; FTO 58.4 MeV; MoS2 75.2 MeV; Au (349.5 keV) 148.8 MeV.
    So for T < ~40 MeV no deltas at all are produced in the perovskite layer.
  * Fraction of the collision loss in perovskite carried by delta rays above the 88.14 keV threshold
    (my calculation, ignoring density correction; I = 407 eV): 50 MeV 2 %, 100 MeV 7 %, 200 MeV 11 %,
    500 MeV 15 %, 1 GeV 17.5 %. Those electrons (range of an 88 keV e- is tens of um) mostly escape a
    0.6 um layer, so energy is carried out of the layer (partly offset by deltas entering from the
    neighbouring layers; net depends on the Z of neighbours). With the intended 1 um (e- threshold of the
    order of 10-30 keV in these materials; I have not computed it) or 10 nm cuts, far more deltas would be
    explicit.
  These are arithmetic from standard kinematics, not Geant4 outputs.
- Status: [10.1 VERIFIED] for hIonisation behaviour; the cut-region interpretation rests on our report only.

---------------------------------------------------------------------------------------------------

## 4. Hadronic physics in QBBC (plausibility only)

- Source: https://raw.githubusercontent.com/Geant4/geant4/v10.1.3/source/physics_lists/constructors/hadron_inelastic/src/G4HadronInelasticQBBC.cc
  and .../hadron_elastic/src/G4HadronElasticPhysicsXS.cc.
- Statement (code): proton inelastic = G4BGGNucleonInelasticXS cross section; models: Binary cascade (BIC)
  0-1.5 GeV, Bertini (BERT) 1-12 GeV (reduced to 4 GeV in 10.2 release notes: "upper limit of Bertini
  cascade was reduced from 12 GeV to 4 GeV" https://geant4.web.cern.ch/download/release-notes/notes-v10.2.0.html),
  FTFP above 3 GeV. So the answer to "BIC for p below 10 GeV" is: BIC only to 1.5 GeV; Bertini above (10.1.3).
  Proton elastic: G4HadronElasticPhysicsXS (G4BGGNucleonElasticXS with CHIPS-type elastic model).
- Status: [10.1 VERIFIED]. HIGH. (BGG elastic model detail not traced.)
- Order of magnitude: the nuclear interaction lengths printed in our report: SiO2 43.57 cm, Au 10.55 cm,
  graphene 35.6 cm, perovskite 83.9 cm, MoS2 28.5 cm, FTO 42.3 cm. Hence for 100 um SiO2 the
  interaction probability ~ 0.01 cm/43.6 cm ~ 2e-4; for the 0.6 um perovskite ~ 7e-7.
  (These Geant4-material "Nucl.Int.Length" values come from the report; their derivation not checked.)
  Conclusion: hadronic interactions are negligible for the 5-100 um SiO2 stack (< 1e-3) and cannot
  explain 5-45 % dose differences. Secondary-particle contributions (from nuclear events) are at the
  1e-4 level. Plausibility estimate, MED.

---------------------------------------------------------------------------------------------------

## 5. ESA MULASSIS manual (https://space-env.esa.int/Manuals/Mulassis/ml-v02-00/Analysis.html)

### 5.0 Reachability
- [UNREACHABLE] direct fetches of space-env.esa.int (Analysis.html, Commands.html, manual root, index) failed:
  WebFetch ECONNREFUSED 131.176.82.76:443; curl timed out; a text-proxy attempt also timed out. web.archive.org is
  blocked from this client. Everything below about the ESA manual is from search-engine result summaries of
  those two pages (Analysis.html and Commands.html) - i.e. second-hand, LOW-MED, and the two snippet
  summaries are not fully consistent (see 5.1). The user should read the pages directly before quoting.

### 5.1 Boundary numbering
- Search summaries of the ml-v02-00 pages report:
  * Analysis page: fluence, NIEL and SCREAM analyses apply "to the surface of a layer or boundary between two
    layers"; dose, dose-equivalent and PHS apply "to any layer". Fluence analysis "allows ... measurement of
    particle fluence spectra at the boundaries between the different layers"; "selecting layer one performs
    the fluence analysis at the incident surface"; for planar/slab geometry the index of "last layer +1" gives
    particles that penetrated the whole geometry (Commands page: layerIndex = nLayers+1 = surface immediately
    after the last layer); layerIndex = 0 means all layers.
  * Commands page summary for `/analysis/fluence/add`: "Selects the layer (denoted by layerIndex) immediately
    after which the particle fluence analysis is to be performed" - this single sentence, if taken
    literally, would conflict with "layer one = incident surface" (index N = boundary *before* layer N).
    The summaries are LLM paraphrases; the exact manual text must be read to resolve this.
  * SPENVIS help (https://www.spenvis.oma.be/help/models/mulassis_new.html): fluence is measured "at the
    boundaries between the different layers"; no numbering scheme given there.
- Reading consistent with "Boundary 4 = interface between Layers 3 and 4": fluence index 1 = incident surface
  (before Layer 1), index k = interface between Layer k-1 and Layer k, index nLayers+1 = exit surface. This is
  the reading implied by "layer one = incident surface" and "last layer + 1 = exit". Confidence MED (second-hand).
  Suggested wording for the thesis (to be checked against the manual text): "In MULASSIS, fluence boundary index
  k is the interface between layer k-1 and layer k (k = 1 is the incident surface, k = N+1 the rear surface);
  boundary 4 is therefore the interface between Layers 3 and 4." Cite
  https://space-env.esa.int/Manuals/Mulassis/ml-v02-00/Analysis.html and .../Commands.html.
- Empirical cross-check available without simulation: our t025 macro has `/analysis/fluence/add 1` and `4`; the
  incident fluence in the report is 8.5289e9 /cm2; compare boundary-4 spectra with the layer-3/4 interface
  (not done here).

### 5.2 Version
- URL path says `ml-v02-00` (manual version 2.00). Our reports are `tag ml-v01-26`. SPENVIS help page says
  SPENVIS runs "MULASSIS v1.23, compiled with geant4-09-05-patch-02" (page last updated 2018, older than our
  setup); NoM (nom.esa.int/models/mulassis) lists MULASSIS v1.27 and does not state a Geant4 version.
  Statements about differences between ml-v02-00 manual and tag ml-v01-26: [NOT FOUND].
  Sources: https://www.spenvis.oma.be/help/models/mulassis_new.html, https://nom.esa.int/models/mulassis
  (both fetched; MED-HIGH for what they say).

### 5.3 Physics scenarios, cuts (SPENVIS and NoM pages)
- SPENVIS help: EM-only sources (gamma, electron) use Geant4 Option 3 (emstandard_opt3, "optimised for medical
  and space applications"); other sources use QBBC ("BIC, BIC-Ion, BERT, CHIPS, QGSP and FTFP models" - the
  wording is the Geant4 list description). Scenario is selected automatically from the incident particle.
  Default global cut 1 um; region cuts off by default; advanced users can group layers into regions.
  NoM page: scenario default QBBC ("recommended for medical and space physics simulations"), other
  scenarios em, em_opt3, em_pen, leem, bertini, binary, radioactivedecay; default global cut 1 micron;
  suggests layer cut ~0.1 x layer thickness.
- No statement found on nuclear stopping or special EM parameters in MULASSIS. [NOT FOUND]

### 5.4 Dose quantity and fluence definitions
- SPENVIS help (mulassis_new.html): TID/energy deposition can be expressed in eV..PeV, rad, Gy; TID is
  normalised to the planar fluence of particles crossing the shield surface (the normalisation factor
  is the planar fluence through the front surface; our macro: `/analysis/normalise {NORM_FACTOR} cm2`);
  results are divided by the number of primary events; fluence histograms are "particles/cm2-bin"; default
  fluence energy binning log 1 keV-1 GeV, 60 bins; default angle bins 2 (0-90, 90-180 deg).
  "Planar fluence counts only boundary crossings" (suits count rates in planar detectors); "omni-directional
  fluence weights each crossing by the cosine of the incidence angle", "applicable to determination of dose
  using stopping powers and NIEL coefficients" (SPENVIS paraphrase; the page does not use the words
  "differential"/"integral" - the output is per-energy-bin, i.e. differential in bins, and there is no
  separate integral option mentioned).
  NoM page: TID "reported per layer", dose-depth curve is "absorbed dose in rad for a silicon detector" [LOW-MED;
  paraphrase of a model description, the dose-detector material is stated for the dose-depth output, not
  verified for per-layer dose in our materials].
- Our own macro: dose analysis `/analysis/dose/add 1..7`, `/analysis/dose/unit rad`
  (t025_dose_macro.txt) = dose per layer in rad, i.e. absorbed energy per mass of that layer's material.
- Fluence analysis in our planar macro: `/analysis/fluence/type PLANAR`, boundaries 1 and 4, log energy bins
  100 from 10 keV to 1 GeV, normalisation to the incident planar fluence.

---------------------------------------------------------------------------------------------------

## 6. Gap list / things not found
1. Exact text of ml-v02-00 Analysis.html and Commands.html (site unreachable). [UNREACHABLE]
2. 10.1 Physics Reference Manual itself (only current release docs read). [NOT FOUND]
3. Geant4 10.1.p01-p03 patch-notes pages (the tag's History files read instead; no EM-physics change relevant
   to proton stopping beyond 30 Apr 2015 emstand-V10-00-57 found). [NOT FOUND]
4. Whether MULASSIS sets a G4 chemical formula or NIST names on its materials (decides PSTAR vs
   ICRU49-elemental+Bragg-rule below 2 MeV). Source not inspected. [NOT FOUND]
5. Whether MULASSIS changes EM parameters (e.g. msc step limit, lowest energies) relative to the G4 QBBC
   defaults. [NOT FOUND]
6. 10.1 release notes: last ~14 500 characters not read, and the summariser is an LLM; the source-code
   findings are the authoritative ones.

## 7. Source list
- Geant4 10.1.3 source (GitHub tag v10.1.3):
  physics_lists/lists/src/QBBC.cc;
  physics_lists/constructors/electromagnetic/src/G4EmStandardPhysics.cc, ..._option3.cc, ..._option4.cc,
  .../History;
  physics_lists/constructors/hadron_inelastic/src/G4HadronInelasticQBBC.cc;
  physics_lists/constructors/hadron_elastic/src/G4HadronElasticPhysicsXS.cc;
  processes/electromagnetic/standard/src/{G4BraggModel,G4BetheBlochModel,G4hIonisation,G4UniversalFluctuation,G4PSTARStopping}.cc;
  processes/electromagnetic/standard/include/{G4NISTStoppingData,G4PSTARStopping}.hh;
  processes/electromagnetic/utils/src/{G4EmCorrections,G4EmModelManager,G4EmParameters}.cc;
  processes/electromagnetic/{standard,utils}/History.
  Base URL: https://raw.githubusercontent.com/Geant4/geant4/v10.1.3/source/
- Geant4 10.1 release notes: https://geant4.web.cern.ch/download/release-notes/notes-v10.1.0.html
- Geant4 10.2 release notes: https://geant4.web.cern.ch/download/release-notes/notes-v10.2.0.html
- Geant4 PRM (current release): .../prm_html/PhysicsReferenceManual/electromagnetic/charged_hadron_incident/hion.html,
  .../hadrons.html, .../energy_loss/setcuts.html under https://geant4.web.cern.ch/documentation/dev/prm_html/PhysicsReferenceManual/
- SPENVIS MULASSIS help: https://www.spenvis.oma.be/help/models/mulassis_new.html ; SMUL help:
  https://spenvis.oma.be/help/models/smul.html
- ESA NoM MULASSIS: https://nom.esa.int/models/mulassis
- ESA MULASSIS manual (unreachable here): https://space-env.esa.int/Manuals/Mulassis/ml-v02-00/Analysis.html and Commands.html
- Local: E:\An Integrated Radiation Damage Assessment Framework for Space Solar Cells\diagnostics\benchmark_v7\native_exports\t025\
  (t025_planar_macro.txt, t025_planar_mlr.txt.txt, t025_dose_macro.txt, t025_dose_mlr.txt.txt)
