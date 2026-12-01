# CAD model of the Concept 1 cleaner

Three suction modules on a rack-and-pinion frame, with a fixed centre supply module.
All dimensions are in millimetres and are concept-stage values.

| File | Contents |
|---|---|
| `window_cleaner_concept1.step` | 3D assembly with named, coloured parts. Open it in SolidWorks with File > Open and the file type set to STEP. |
| `drawing_sheet1_assembly.png` | General arrangement: front, top, right and isometric views with dimensions (A2, 1:2.5). |
| `drawing_sheet2_module.png` | End module with carriage: front, top, right and isometric views with dimensions (A3, 1:2). |
| `drawings.pdf` | Both sheets as a PDF. |
| `isometric.png` | Shaded isometric picture. |
| `model.py` | Parametric model (CadQuery). Change the parameters at the top to resize the design. |
| `render.py`, `drawings.py` | Produce the pictures and drawing sheets from the model. |

To regenerate everything: `pip install cadquery matplotlib pillow`, then `python3 drawings.py`.

The model was built with CadQuery, not SolidWorks, so there are no native SolidWorks part or assembly files.
