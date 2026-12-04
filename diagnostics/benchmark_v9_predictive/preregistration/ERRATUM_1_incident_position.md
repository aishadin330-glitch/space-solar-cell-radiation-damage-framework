# Erratum 1 (2026-12-03T23:16:21Z UTC) to ACCEPTANCE_CRITERIA.md, section 8 item 3

**Error found by the author before any MULASSIS result of T010/T075 existed.** Section 8 item 3 of the locked acceptance criteria states the expected incident position as -0.0052 mm (T010) and -0.0377 mm (T075). These values were computed with a wrong sum of the six thin layers (0.435 um instead of 1.435 um).
The correct total thicknesses are 11.435 um (T010) and 76.435 um (T075).

**Rule (verified on the reference reports):** SPENVIS places the incident position at the front surface of Layer 1, z = -(total stack thickness)/2 (the printed Layer-1 start equals -total/2 in all four reference reports), and prints it in mm with four decimals. For 5, 25 and 50 um the printed position equals the rule rounded to four decimals; **for 100 um it is -0.0508 mm against a rule value of -0.0507 mm (one unit in the last printed digit, 0.1 um)**, which I cannot explain. The acceptance tolerance for the printed incident position is therefore +-0.0001 mm around the rule value, with the printed Layer-1 start (which must equal -total/2 within 0.0002 um) as the authoritative check.

| reference run (glass um) | total stack (um) | printed Layer-1 start (um) | -total/2 (um) | printed incident z (mm) | rule, rounded (mm) |
|---|---|---|---|---|---|
| 5 | 6.435 | -3.2175 | -3.2175 | -0.0032 | -0.0032 |
| 25 | 26.435 | -13.2175 | -13.2175 | -0.0132 | -0.0132 |
| 50 | 51.435 | -25.7175 | -25.7175 | -0.0257 | -0.0257 |
| 100 | 101.435 | -50.7175 | -50.7175 | -0.0508 | -0.0507 |

**Corrected expectations:** T010: total 11.435 um, Layer-1 start -5.7175 um, incident position **(0.0000, 0.0000, -0.0057) mm**; T075: total 76.435 um, Layer-1 start -38.2175 um, incident position **(0.0000, 0.0000, -0.0382) mm**.
The expected macros and the guides already use the corrected values (they are generated from the layer table; the macro comment 'Total thickness' reads 0.011 mm and 0.076 mm).

**Scope of the erratum.** It changes one configuration expectation of the acceptance check. It does not change any target, definition, outcome rule, model, configuration or prediction (the predictions used the thicknesses 10 and 75 um and the unchanged stack). The locked file `ACCEPTANCE_CRITERIA.md` is kept byte-for-byte; this erratum supersedes its item 3 value and is recorded in the ledger with its hash.
