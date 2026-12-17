# Contributing to SO-ARM103

We welcome measured fit reports, improved mechanisms, corrections to the translations and reproducible analysis. Use a branch and a pull request. Start with the smallest change that addresses a specific observation.

## Reporting a print or assembly issue

1. Identify the release, colour project, local plate, part codes and orientation. A suffix L or R on a jaw is significant. Identify the standard H or alternate 0.16 mm snap.
2. Describe your printer, nozzle, material and drying, plate, slicer version, temperature, flow and any overrides. Include measured shaft, flange and printed dimensions with units. For latch issues include Q12/Q13 and the number of cycles.
3. Describe the pose, power state, load and whether a camera was fitted. Separate simulated quantities from measurements. Stop testing on cracking, overheating, binding, gear skipping or cable tension.
4. Attach a sketch, readings or a cropped photo if helpful. Omit personal paths, unredacted machine logs, network settings, serial numbers and credentials.

## Development

- Read [the English engineering notes](docs/ENGINEERING.md) or [the original reconstruction procedure](engineering/src/README.md). Work on a copy. Keep the reference release intact while exploring a change.
- Run `python -B engineering/src/verify.py` on a clean checkout and `python -B tools/check_publication.py` for the public files. Use Python 3.12 or later for these checks. A changed design needs updated results, checksums and a new revision. Explain failed criteria rather than weakening existing checks.
- A geometry change can affect fasteners, tools, wiring, supports, part mass, torque and the URDF. Provide sufficient evidence for the affected interfaces. Do not commit printer-ready machine code, credentials, temporary paths, compiled caches or measurements containing personal information.
- Keep the three pages for each locale under `docs/<language>/` aligned on codes, quantities, risk statements and units. Use the existing language selector. The root overview mirrors English with adjusted relative paths. Instructions for regenerating the catalogue are in [tools](tools/README.md).
- For original and derived work preserve provenance, dated modification notices and [applicable licences](LICENSING.md). Only submit material you are entitled to contribute.
