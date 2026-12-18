# Reproducing the turret revision

Run from the repository root in a full checkout. The archived engineering tree provides the input STEP files, print transforms, kinematics, guide curves and original projects. The reference environment used Python 3.12, CadQuery 2.8.0, cadquery-ocp 7.9.3.1.1, NumPy 2.5.5, trimesh 5.2.5, SciPy 1.18.1, VTK 9.6.2, scikit-image 0.26.0, rtree 1.4.1, NetworkX 3.7, python-fcl 0.7.0.11 and Shapely 2.2.0. Keep Python assertions enabled.

~~~sh
python -B print/v0.2.1/src/verify.py
python -B print/v0.2.1/src/rebuild.py scratch/turrets
python -B print/v0.2.1/src/check_motion.py scratch/turrets
python -B print/v0.2.1/src/wires.py scratch/turrets
~~~

The verifier reads the manifest and checks the six corrected 3MF instances against the two STL files and the baseline settings. The rebuild needs a fresh output directory. It uses the shared leader and follower design, checks the original print meshes for identity, adds the loft defined in [turret.py](turret.py), round-trips STEP and tessellates in the original print frame. The PLY output is the added stock used for clearance checks. The CAD export can vary in timestamps or tessellation order between library versions.

[project.py](project.py) replaces only the turret triangles and face counts in the original project seeds. In Bambu Studio 02.08.02.61, regenerate plate previews and save the two centred, single-part seeds as editable projects. For each larger project, export a temporary copy without cached PNGs and transfer the refreshed previews of the affected plates back into the seed, preserving the original configuration and build transforms. Leave 02 and 04 unchanged. Use the CLI with `--arrange 0 --slice 0 --export-3mf slice0.3mf` followed by the saved project filename in a separate working directory per project. Keep the resulting verification archives outside the published folder.

The optional diagnostics write to the working directory. Run them from a scratch directory using paths to these scripts.

- Run [scan.py](scan.py) with `old` and then `fixed`. Run [refine.py](refine.py) with the same two arguments in separate calls. Review candidate sections, including the intentional clearance features on the base, arm, wrist, guide frame and racks.
- [check_motion.py](check_motion.py) checks the added stock against the rigid base with the original link transforms. [wires.py](wires.py) checks the nearby bus and camera spans at stored yaw samples. It expands the stock box by 0.1 mm, subtracts half the maximum segment length and uses wire radii of 1.6 and 2.0 mm. The camera check samples selected arm lifts and the auxiliary curve at 90°. The latter is a route reference.
- [bead.py](bead.py) accepts one or more project subdirectory names, each containing a single Bambu Studio verification archive named `slice0.3mf` and its `slice0.json` CLI report. It uses the shared first-layer footprint to locate the turret and a 0.16 mm path buffer. It checks model paths across the former gap. The buffer serves only as a connectivity test.
- [checks](../checks/) contains the measured reference results. Slice estimates and net filament masses can vary slightly with Studio version and wall ordering.
