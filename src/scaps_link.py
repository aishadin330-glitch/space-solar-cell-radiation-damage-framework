"""SCAPS-1D link: build a problem-definition file from layer parameters, run SCAPS from a script on its command line, read the I-V result.

Inputs use SCAPS's GUI units (cm, cm^-3, cm^2/Vs, cm/s, eV, nm); the definition file is written in SI as SCAPS expects. The definition is made from the blocks of a
definition file saved by SCAPS 3.3.12 (data/scaps/template_P04_mos2_in.def): only the numbers listed in a layer/interface/contact are replaced, every other SCAPS
setting (convergence, mesh, absorption law 'sqrt(hv-Eg) law (SCAPS traditional)') is the template's. Layers are listed from the BACK contact to the FRONT (light-entry) contact.
A private working copy of the SCAPS folder is used, so results and temporary files never touch C:\\Program Files."""
import re
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np

SCAPS_HOME = Path("C:/Program Files (x86)/Scaps3312")
TEMPLATE = Path(__file__).resolve().parent.parent / "data" / "scaps" / "template_P04_mos2_in.def"
NUM = r"[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?"


def _setline(block, key, values, fmt="%.6e"):
    """Replace the 7 numbers of a 'key :  v1 ... v7 flag flag [unit]' line, keeping flags and unit."""
    pat = re.compile(rf"^({re.escape(key)}\s*:)((?:\s+{NUM}){{7}})(\s.*)$", re.M)
    if not pat.search(block):
        raise KeyError(f"template line {key!r} not found")
    return pat.sub(lambda m: m.group(1) + "".join("\t " + fmt % v for v in values) + m.group(3), block, count=1)


def _setscalar(block, key, text):
    pat = re.compile(rf"^({re.escape(key)}\s*:\s*)(\S*)(.*)$", re.M)
    if not pat.search(block):
        raise KeyError(f"template line {key!r} not found")
    return pat.sub(lambda m: m.group(1) + text + m.group(3), block, count=1)


def _parts(text):
    """(head, back contact block, first layer block, first interface block, front contact block) of the template, LF line ends."""
    L = text.replace("\r", "").split("\n")
    idx = lambda s, start=0: next(i for i in range(start, len(L)) if L[i].strip() == s)  # noqa: E731
    ib, il, ii, ifr = idx("back contact"), idx("layer"), idx("interface properties"), idx("front contact")
    return "\n".join(L[:ib]), "\n".join(L[ib:il]), "\n".join(L[il:ii]), "\n".join(L[ii:idx("layer", ii)]), "\n".join(L[ifr:])


def layer_block(tpl, name, d_nm, eps, chi, eg, nc, nv, mu_n, mu_p, na, nd, nt, et_above_ev, sig_n, sig_p, vth=1e7, alpha0=1e5):
    """One layer in SCAPS GUI units: cm^-3 for nc, nv, na, nd, nt; cm^2/Vs mobilities; cm^2 capture cross-sections; cm/s thermal velocity; nm thickness."""
    b = _setscalar(tpl, "name", name)
    b = _setscalar(b, "d", "%.6e" % (d_nm * 1e-9))
    v7 = lambda v: [v, v, 10.0, 10.0, 10.0, v, v]  # noqa: E731  (value, pure-B placeholder, unused slots, grading ends)
    for key, v, f in (("v_th_n", vth * 1e-2, "%.6e"), ("v_th_p", vth * 1e-2, "%.6e"), ("eps", eps, "%.6f"), ("chi", chi, "%.6f"), ("Eg", eg, "%.6f"),
                      ("Nc", nc * 1e6, "%.6e"), ("Nv", nv * 1e6, "%.6e"), ("mu_n", mu_n * 1e-4, "%.6e"), ("mu_p", mu_p * 1e-4, "%.6e"),
                      ("Na(uniform)", na * 1e6, "%.6e"), ("Nd(uniform)", nd * 1e6, "%.6e")):
        b = _setline(b, key, v7(v), f)
    b = re.sub(r"^(A : )[-+\d.eE]+( \[/\(m\*sqrt\(eV\)\)\] \(line inserted for compatibility with SCAPS until 3.3.06\))$",
               lambda m: m.group(1) + "%.3e" % (alpha0 * 1e2 / np.sqrt(eg)) + m.group(2), b, count=1, flags=re.M)
    b = _setscalar(b, "absorption model A, value of parameter 1", "%.6e" % alpha0)     # alpha = alpha0 * sqrt(hv/Eg - 1), cm^-1 (SCAPS traditional law)
    b = _setline(b, "Nt(uniform)", [nt * 1e6, nt * 1e6, nt * 1e6, 1.0, 1.0, nt * 1e6, nt * 1e6])
    b = _setscalar(b, "Nleft", "%.3e" % (nt * 1e6))
    b = _setscalar(b, "Nright", "%.3e" % (nt * 1e6))
    b = _setscalar(b, "sigma_n", "%.3e" % (sig_n * 1e-4))
    b = _setscalar(b, "sigma_p", "%.3e" % (sig_p * 1e-4))
    return _setscalar(b, "Et", "%.3f" % et_above_ev)


def interface_block(tpl, name, n_cm2, sigma_cm2, et=0.6):
    b = re.sub(r"^interfacename :.*$", lambda m: "interfacename : " + name, tpl, count=1, flags=re.M)
    for k in ("sigma_nleft", "sigma_nright", "sigma_pleft", "sigma_pright"):
        b = _setscalar(b, k, "%.3e" % (sigma_cm2 * 1e-4))
    b = _setscalar(b, "N", "%.3e" % (n_cm2 * 1e4))
    return _setscalar(b, "Et", "%.2f" % et)


def contact_block(tpl, phi_m, s_cm_s):
    b = _setscalar(tpl, "Fi_m", "%.6f" % phi_m)
    b = _setscalar(b, "Sn", "%.3e" % (s_cm_s * 1e-2))
    return _setscalar(b, "Sp", "%.3e" % (s_cm_s * 1e-2))


def build_def(layers, interfaces, back, front, template=TEMPLATE):
    """layers: dicts (kwargs of layer_block) from back to front; interfaces: dicts (name, n_cm2, sigma_cm2) between consecutive layers; back, front: dicts
    (phi_m, s_cm_s). Returns the definition text with CRLF line ends."""
    if len(interfaces) != len(layers) - 1:
        raise ValueError("need one interface between each pair of consecutive layers")
    head, b_t, l_t, i_t, f_t = _parts(Path(template).read_text(encoding="latin-1"))
    out = [head.rstrip("\n"), "", contact_block(b_t, **back).rstrip("\n"), ""]
    for k, L in enumerate(layers):
        out += [layer_block(l_t, **L).rstrip("\n"), ""]
        if k < len(interfaces):
            out += [interface_block(i_t, **interfaces[k]).rstrip("\n"), "", ""]
    out += [contact_block(f_t, **front).rstrip("\n"), ""]
    return "\r\n".join("\n".join(out).split("\n"))


def prepare_scaps_copy(dst, src=SCAPS_HOME):
    """A private working copy of the SCAPS folder (15 MB); returns the exe path."""
    dst = Path(dst)
    if not (dst / "scaps3312.exe").exists():
        shutil.copytree(src, dst, dirs_exist_ok=True)
    return dst / "scaps3312.exe"


def iv_script(def_name, out_prefix, densities=(("base", None),), defect_layer=2, rs=4.0, rsh=1e3, temperature=300, spectrum="AM0.spe", v_stop=1.8, dv=0.01):
    """Script text: load the definition, set series/shunt resistance (ohm cm2), AM0 light, temperature (K), an I-V sweep to Voc, the bulk trap density of layer `defect_layer`
    (counted from the back contact; cm^-3; None = keep the definition's value), calculate, and save <out_prefix>_<tag>.iv.
    USE ONE DENSITY PER SCRIPT/SESSION: verified that SCAPS applies `set` commands only before its first calculation of a session (a second density in the same session, even after
    reloading the definition, silently returns the first result)."""
    s = ["// generated by src/scaps_link.py", "set quitscript quitSCAPS", "set errorhandling.overwritefile"]
    for tag, n_t in densities:
        s += [f"load definitionfile {def_name}", f"set external.Rs {rs:g}", f"set external.Rsh {rsh:g}", "action light", f"action spectrumfile {spectrum}", "clear actions",
              f"action workingpoint.temperature {temperature:g}",     # after 'clear actions', which resets the temperature to 300 K
              "action iv.startV 0", f"action iv.stopV {v_stop:g}", f"action iv.increment {dv:g}", "action iv.doiv", "action iv.stopafterVoc"]
        if n_t is not None:
            s.append(f"set layer{defect_layer}.defect1.Ntotal {n_t:.6e}")
        s += ["calculate singleshot", f"save results.iv {out_prefix}_{tag}.iv"]
    return "\n".join(s) + "\n"


def run_scaps(exe, script_path, cwd, expect, timeout=900, settle=1.5):
    """Start SCAPS with the script on its command line and wait until every file in `expect` (paths under cwd) exists and has stopped growing; SCAPS stays open
    after its script (it does not honour quitscript here), so it is then closed. Raises TimeoutError after `timeout` s. Returns elapsed seconds."""
    t0, exp = time.time(), [Path(cwd) / e for e in expect]
    for e in exp:
        e.unlink(missing_ok=True)                                # a stale result must never be mistaken for a new one
    p = subprocess.Popen([str(exe), str(script_path)], cwd=str(cwd), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        while time.time() - t0 < timeout:
            if p.poll() is not None or all(e.exists() for e in exp):
                time.sleep(settle)
                sizes = [e.stat().st_size if e.exists() else -1 for e in exp]
                time.sleep(settle)
                if sizes == [e.stat().st_size if e.exists() else -1 for e in exp]:
                    break
            time.sleep(0.5)
        else:
            raise TimeoutError(f"SCAPS did not produce {[e.name for e in exp]} within {timeout} s")
    finally:
        if p.poll() is None:
            p.kill()
    missing = [e.name for e in exp if not e.exists()]
    if missing:
        raise RuntimeError(f"SCAPS ended without writing {missing}")
    return time.time() - t0


def read_iv(path):
    """Voc (V), Jsc (mA/cm2, positive), FF (fraction), eta (%), Pmax (mW/cm2), incident power (mW/cm2) from a SCAPS .iv result file: the sweep table
    (SCAPS stops it at Voc) and the incident power printed in the header."""
    txt = Path(path).read_text(encoding="latin-1")
    pin = float(re.search(r"Incident power on solar cell structure\s+(" + NUM + r")", txt).group(1))
    got = {}
    for key in ("Voc", "Jsc", "FF", "eta"):                    # SCAPS's own deduction from the I-V curve (the table starts at a slightly negative voltage with Rs)
        m = re.search(rf"^{key} =\s+({NUM})", txt, re.M)
        if not m:
            raise ValueError(f"{path}: no '{key} =' line: the sweep did not reach Voc or the run failed")
        got[key] = float(m.group(1))
    return {"Voc_V": got["Voc"], "Jsc_mA_cm2": got["Jsc"], "FF": got["FF"] / 100, "Pmax_mW_cm2": got["eta"] / 100 * pin, "eta_pct": got["eta"], "Pin_mW_cm2": pin}
