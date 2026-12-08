# LU3 — Architecture Modeling Tools

This ArchiMate model describes a two-drive conveyor cell and maps its elements to RAMI 4.0. It has three views covering the six RAMI layers, telemetry and local control, and the technician's maintenance decision.

- **LU3_Conveyor_Architecture.archimate** is the editable Archi model. Open it in Archi.
- **LU3_Conveyor_Architecture.xml** is the ArchiMate Open Exchange export. In Archi, use **File → Import → Open Exchange XML Model**.
- **generate_model.py** generates the seed Exchange XML with Python 3.10 or later. Run `python generate_model.py conveyor-model.xml` and import that file into Archi.

Archi imported the generated seed model and exported the final XML with schema validation. The Word specification uses the exported model's element names, RAMI layer properties and relationship descriptions.
