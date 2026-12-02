# Build the wire-shortener catalogue

The two dimensions are defined in `working_oomp_populate.py`; `working_scad.py` produces the three-piece OpenSCAD design. Production STL files are published alongside the CAD in each `parts/<part-id>/` folder. The base, winding insert and cover are separate closed meshes in the STL.

Install the OOBB and OOMP v5 Python libraries, OpenSCAD, Blender, Bambu Studio and `components/print_profiles/requirements.txt`, plus ReportLab, PyMuPDF and svglib. From this repository run:

```powershell
python action_make_all.py --no-native --slice
```

Omit `--no-native` to also run the existing SolidCraft route. The normal build does not launch the optional CorelDRAW desktop actions. `--filter <part-id-fragment>` rebuilds one design. After CAD export, `working_assembly.py` renders the assembly book and catalogue image; `working_navigation.py` writes the README pages and verifies the navigation STL copies; `working_3mf.py` publishes the P1S projects and plate indexes. Existing files in the navigation tree are preserved.

The combined print project and its description are in `output/main/`; each design also has its own `working.3mf` and `plates.yaml` beside its STL. Each plate has three independently selectable pieces: a black winding insert and teal base and cover. The larger design is rearranged on the bed to fit. Run `python working_3mf.py --slice` to validate all plates in Bambu Studio.

Each part's `assembly/` folder contains the illustrated PDF, a self-contained viewer, the source-hash manifest and the parts inventory. The viewer starts on the cover; the parts inventory is on page 3 and the cumulative steps follow on page 4. GitHub Pages is published by `.github/workflows/assembly-viewer.yml`. Check a physical print and wire routing before use.

For either size, install six M3 nuts in the base pockets and use two M3 × 25 countersunk screws to fasten the winding insert before fitting the cover. The cover uses four socket-cap screws: M3 × 25 for the 3 × 5 design and M3 × 35 for the 5 × 8 design. These lengths and positions follow `working_scad.py`; verified OOMP references are recorded in `source_file/wire_hardware_checks.json`. Rerun `python working_assembly.py` followed by `python working_navigation.py` after revising the guide.
