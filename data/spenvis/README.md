# Put the real SPENVIS download here as `protons.dat` (unchanged)

SPENVIS (spenvis.oma.be, free registration): new project -> Spacecraft trajectory -> Earth orbit
(ISS: circular, ~410 km, inclination 51.6 deg, your epoch and duration) -> Radiation sources and
effects -> trapped protons (AP-8/AP-9) [+ solar protons, optional] for the mission duration ->
Output: the differential spectrum as text/ASCII.

One spectrum per file (the parser refuses files whose energy column goes back down - split sections).
Check the file's units, then set `energy_scale` / `value_scale` and the `type` in `iss.yaml`.
