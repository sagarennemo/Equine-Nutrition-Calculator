from typing import Literal
from pathlib import Path
import tempfile

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi import UploadFile
from fastapi.middleware.cors import CORSMiddleware

import models
import requirement_calculations as calc
from file_reader import load_context
from ocr.hay_builder import build_hay_analysis
from ocr.text_extraction import process_all
from ocr.report_parser import extract_nutrients
from ocr.value_checks import check_nutrients
from ocr.hay_builder import fill_micronutrient_defaults
from optimizer import optimize_ration



app = FastAPI(title="Equinutr")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the dataset once when the server starts
ctx = load_context()

# allowed file types
ALLOWED_TYPES = [".pdf", ".jpg", ".jpeg", ".png"]
MAX_FILES = 5

# --- Request schemas: the JSON the API accepts ---

class AdvancedWorkload(BaseModel):
    walk_minutes: int = Field(ge=0)
    trot_canter_minutes: int = Field(ge=0)
    days_per_week: int = Field(ge=0, le=7)


class RationRequest(BaseModel):
    current_weight: int = Field(gt=0)
    ideal_weight: int = Field(gt=0)
    keeper_type: Literal["easy_keeper", "normal_keeper", "hard_keeper"]
    is_stallion: bool
    workload_level: Literal["maintenance", "light", "moderate", "hard", "very_hard", "advanced"]
    advanced_workload: AdvancedWorkload | None = None  # only when workload_level is "advanced"
    no_grain: bool
    meals: int = Field(ge=1)
    hay: dict[str, float | None]  # confirmed values, Swedish keys as in report_parser


# --- Endpoints ---

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ration")
def ration(request: RationRequest) -> models.RationResult:
    maintenance = calc.energy_maintenance(
        ctx, request.ideal_weight, request.keeper_type, request.is_stallion
    )
    if request.workload_level == "advanced":
        if request.advanced_workload is None:
            raise HTTPException(
                status_code=422,
                detail="advanced_workload is required when workload_level is 'advanced'",
            )
        workload = request.advanced_workload
        workload_percent = calc.advanced_workload_percent(
            request.current_weight,
            maintenance,
            workload.walk_minutes,
            workload.trot_canter_minutes,
            workload.days_per_week,
        )
    else:
        workload_percent = calc.workload_level_percent(ctx, request.workload_level)

    profile = models.HorseProfile(
        current_weight=request.current_weight,
        ideal_weight=request.ideal_weight,
        keeper_type=request.keeper_type,
        is_stallion=request.is_stallion,
        workload_percent=workload_percent,
        no_grain=request.no_grain,
        meals=request.meals,
    )
    try:
        hay = build_hay_analysis(request.hay)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))

    epdm = calc.calc_energy_protein_dm(ctx, profile)
    mn = calc.calc_micro_nutrients(ctx, profile)
    return optimize_ration(ctx, profile, hay, epdm, mn)


@app.get("/workload-levels")
def workload_levels():
    workload_levels = ["maintenance", "light", "moderate", "hard", "very_hard"]

    workload_percent = {}

    for level in workload_levels:
        workload_percent[level] = calc.workload_level_percent(ctx, level)
    
    return workload_percent

MAX_FILES = 5


@app.post("/hay-analysis")
def hay_analysis(files: list[UploadFile]):
    if len(files) > MAX_FILES:
        raise HTTPException(status_code=422, detail=f"Upload at most {MAX_FILES} pages.")

    texts = []
    for file in files:
        # --- once per file ---
        suffix = Path(file.filename).suffix.lower()
        if suffix not in ALLOWED_TYPES:
            raise HTTPException(
                status_code=422,
                detail=f"Unsupported file type: {file.filename}. Upload a PDF, JPG or PNG.",
            )

        contents = file.file.read()
        with tempfile.NamedTemporaryFile(suffix=suffix) as temp:
            temp.write(contents)
            temp.flush()
            result = process_all([temp.name])[0]

        if "error" in result:
            raise HTTPException(status_code=422, detail=f"{file.filename}: {result['error']}")

        texts.append(result["text"])

    # --- once, after all files are read: the pages together form one report ---
    text = "\n".join(texts)
    nutrients = extract_nutrients(text)
    checked = check_nutrients(nutrients)
    return fill_micronutrient_defaults(checked)

    





    



    

    


    
