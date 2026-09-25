# MMX API layer

Run from the project root:

```powershell
python -m pip install -r requirements-api.txt
python -m uvicorn backend.api.main:app --reload
```

Then open `/docs`.

The API layer wraps the existing MMXProcessor and ExerciseSession. It does not replace
the tested kinematics pipeline. Uploaded videos are written to a temporary file and
removed after processing.
