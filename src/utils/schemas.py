from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class MatchItem(BaseModel):
    filename: str
    confidence: float
    face_location: List[int]
    file_size: int
    match_id: str

class MatchResponse(BaseModel):
    success: bool
    matches: List[MatchItem]
    count: int
    processing_time: float
    query_id: str

class MatchRequest(BaseModel):
    image: str
    confidence_threshold: float = Field(0.6, ge=0, le=1)
    max_matches: int = Field(10, ge=1, le=50)

class StatusResponse(BaseModel):
    status: str
    database_path: str
    total_photos: int
    last_scan: str
    version: str

class FaceBox(BaseModel):
    top: int; right: int; bottom: int; left: int

class FaceLandmarks(BaseModel):
    left_eye: List[int] | None = None
    right_eye: List[int] | None = None
    nose: List[int] | None = None
    mouth_left: List[int] | None = None
    mouth_right: List[int] | None = None

class DetectedFace(BaseModel):
    face_id: str
    bounding_box: FaceBox
    confidence: float | None = None
    face_crop_url: str | None = None
    landmarks: FaceLandmarks | None = None

class MatchDetail(BaseModel):
    filename: str
    confidence: float
    thumbnail_url: str
    full_image_url: str
    face_data: Dict[str, Any]
    copied_to_matched: bool
    timestamp: str

class ResultsResponse(BaseModel):
    query_id: str
    matches: List[MatchDetail]
    query_face_data: Dict[str, Any]
    total_scanned: int
    total_matches: int

class ProgressPayload(BaseModel):
    current_file: int
    total_files: int
    percentage: float
    current_filename: str
    matches_found: int
    processing_rate: str
    estimated_remaining: str

class ProgressResponse(BaseModel):
    query_id: str
    status: str
    progress: ProgressPayload
    logs: List[Dict[str, Any]] | None = None

class LogsResponse(BaseModel):
    query_id: str
    logs: List[Dict[str, Any]]
    summary: Dict[str, Any]

class ComparisonResponse(BaseModel):
    query_id: str
    match_id: str
    comparison_image_url: str
    side_by_side_url: str
    overlay_comparison_url: str
    similarity_heatmap_url: str
    face_analysis: Dict[str, Any]

class VisualizationResponse(BaseModel):
    query_id: str
    visualization_data: Dict[str, str]
    summary_stats: Dict[str, Any]
