from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import base64, io, os, time, uuid
from PIL import Image
from src.services.image_processor import ImageProcessor
from src.services.database_scanner import DatabaseScanner
from src.services.results_manager import ResultsManager
from src.services.progress_tracker import ProgressTracker
from src.utils.schemas import MatchResponse, MatchRequest, StatusResponse, ResultsResponse, ProgressResponse, LogsResponse, ComparisonResponse, VisualizationResponse

DATA_DIR = os.environ.get("DATA_DIR", "/app/data")
MATCHED_DIR = os.environ.get("MATCHED_DIR", "/app/matched")
LOGS_DIR = os.environ.get("LOGS_DIR", "/app/logs")
THUMBS_DIR = os.environ.get("THUMBS_DIR", "/app/thumbnails")
CROPS_DIR = os.environ.get("CROPS_DIR", "/app/face_crops")
ANNOTATED_DIR = os.environ.get("ANNOTATED_DIR", "/app/annotated")
COMPARISONS_DIR = os.environ.get("COMPARISONS_DIR", "/app/comparisons")
QUERY_DIR = os.environ.get("QUERY_DIR", "/app/query_images")
CHARTS_DIR = os.environ.get("CHARTS_DIR", "/app/charts")

app = FastAPI(title="Face Matching API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

progress_map = {}
results_map = {}
logs_map = {}

iproc = ImageProcessor()
scanner = DatabaseScanner(DATA_DIR)
rmgr = ResultsManager(MATCHED_DIR, LOGS_DIR, THUMBS_DIR, CROPS_DIR, ANNOTATED_DIR, COMPARISONS_DIR, QUERY_DIR, CHARTS_DIR)

@app.get("/status", response_model=StatusResponse)
def status():
    total = scanner.count_files()
    return StatusResponse(status="healthy", database_path=DATA_DIR, total_photos=total, last_scan=scanner.last_scan_iso(), version="1.0.0")

@app.post("/match", response_model=MatchResponse)
def match(req: MatchRequest):
    try:
        t0 = time.time()
        query_id = str(uuid.uuid4())
        img_data = base64.b64decode(req.image.split(",")[-1])
        img = Image.open(io.BytesIO(img_data)).convert("RGB")
        rmgr.save_query_image(query_id, img)

        files = scanner.scan_directory()
        tracker = ProgressTracker(query_id=query_id, total_files=len(files))
        progress_map[query_id] = tracker
        logs_map[query_id] = []

        encodings, q_faces = iproc.extract_face_encodings_pil(img)
        if not encodings:
            raise HTTPException(status_code=400, detail="No faces detected in uploaded image")

        matches = iproc.compare_against_directory(encodings[0], files, tracker, req.confidence_threshold, req.max_matches, rmgr)
        processing_time = round(time.time() - t0, 3)
        results_map[query_id] = {"matches": matches, "query_faces": q_faces, "processing_time": processing_time}
        tracker.mark_completed()

        return MatchResponse(success=True, matches=matches[:req.max_matches], count=len(matches), processing_time=processing_time, query_id=query_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/results/{query_id}", response_model=ResultsResponse)
def results(query_id: str):
    if query_id not in results_map:
        raise HTTPException(status_code=404, detail="query_id not found")
    payload = results_map[query_id]
    return rmgr.build_results_payload(query_id, payload)

@app.get("/face_comparison/{query_id}/{match_id}", response_model=ComparisonResponse)
def face_comparison(query_id: str, match_id: str):
    if query_id not in results_map:
        raise HTTPException(status_code=404, detail="query_id not found")
    return rmgr.build_comparison_assets(query_id, match_id)

@app.get("/visualize/{query_id}", response_model=VisualizationResponse)
def visualize(query_id: str):
    if query_id not in results_map:
        raise HTTPException(status_code=404, detail="query_id not found")
    return rmgr.build_visualizations(query_id, results_map[query_id])

@app.get("/progress/{query_id}", response_model=ProgressResponse)
def progress(query_id: str):
    tracker = progress_map.get(query_id)
    if not tracker:
        raise HTTPException(status_code=404, detail="query_id not found")
    return tracker.get_progress_api()

@app.get("/logs/{query_id}", response_model=LogsResponse)
def logs(query_id: str):
    tracker = progress_map.get(query_id)
    if not tracker:
        raise HTTPException(status_code=404, detail="query_id not found")
    return rmgr.build_logs(query_id, tracker)
