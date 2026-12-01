# CAD model of the selected window-cleaning robot (Concept 1)

Three suction modules hang from a rack-and-pinion frame. The two end modules travel along the frame on carriages; the fixed centre module carries the battery, the water tank, the pump and the control electronics. Each module cleans with a sliding microfibre towel (no rotating brush).

All dimensions are in millimetres.

The separate STEP files use the same coordinates as the whole robot, so they line up when inserted at the origin of one assembly. Module 1 is shown at full extension, 500 from the frame centre.

| File | Contents |
|---|---|
| `Mechatronics_model.step` | 3D assembly with named, coloured parts. Open it in SolidWorks with File > Open and the file type set to STEP. |
| `Mechatronics_module1.step` | Module 1 with its carriage: suction module, steerable holder, guide blocks, pinion and traverse motor (58 parts). |
| `Mechatronics_upper_frame.step` | Upper rack frame only: two tubes, two racks, guide rails and end plates (10 parts). |
| `Mechatronics_module1_on_frame.step` | Module 1 with its carriage on the upper frame (68 parts). |
| `Mechatronics_drawing_sheet1_assembly.png` | Sheet 1 (A1, 1:2.5): general arrangement in front, top, right and isometric views, with the design data table. |
| `Mechatronics_drawing_sheet2_module.png` | Sheet 2 (A1, 1:1.5): end module with its carriage in front, top, right and isometric views, and a 1:1 detail of the rack-and-pinion drive. |
| `Mechatronics_drawings.pdf` | Both sheets as a PDF. |
| `Mechatronics_isometric.png` | Shaded isometric picture (used in the proposal). |
| `Mechatronics_views.png` | Top and front views with the principal dimensions (used in the proposal). |
| `model.py` | Parametric model (CadQuery). The parameters are at the top of the file. |
| `render.py`, `drawings.py` | Produce the pictures and drawing sheets from the model. |

## Where the dimensions come from

Values taken from the mechanical design calculation record:

| Item | Value |
|---|---|
| Suction chamber footprint | 100 x 200 (0.020 m2 per module) |
| Wheel | diameter 60 |
| Frame tube | 40 x 40 x 3 square hollow section, aluminium 6061 |
| End-module centre at full extension | 500 from the centre (0.5 m lever arm) |
| Rack and pinion | module 2, 20 teeth, pitch diameter 40, face width 10 |
| Lift actuator | 100 N, stroke 50 (provisional) |
| Holder bearing | 608ZZ (candidate) |
| Cleaning head | microfibre towel on a compliant backing, no motor |

The calculation record does not give the remaining dimensions. They are layout values chosen to fit around the values above, for example the frame length (1140), the gap between the tubes (90), the base plate (216 x 230), the carriage, the supply pods and all heights. Treat them as a first layout to be checked.

## Regenerating the files

```
pip install cadquery matplotlib pillow
python3 drawings.py            # all files, about three minutes
FAST=1 python3 drawings.py     # half resolution, no STEP file, for layout checks
python3 model.py               # the four STEP files only
python3 model.py --parts       # only the three separate STEP files
python3 model.py --check       # lists parts that overlap
```

The model was built with CadQuery, not SolidWorks, so there are no native SolidWorks part or assembly files.
