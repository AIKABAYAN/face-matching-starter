import os, shutil, time, uuid
from typing import List, Dict, Any

class ResultsManager:
    def __init__(self, matched_path: str, logs_path: str, thumbs: str, crops: str, annotated: str, comps: str, queries: str, charts: str):
        self.matched_path = matched_path
        self.logs_path = logs_path
        self.thumbs = thumbs
        self.crops = crops
        self.annotated = annotated
        self.comps = comps
        self.queries = queries
        self.charts = charts
        for p in [matched_path, logs_path, thumbs, crops, annotated, comps, queries, charts]:
            os.makedirs(p, exist_ok=True)

    def generate_id(self) -> str:
        return str(uuid.uuid4())

    def copy_matched_file(self, source_path: str, match_id: str) -> str:
        dest = os.path.join(self.matched_path, f"{match_id}-" + os.path.basename(source_path))
        shutil.copy2(source_path, dest)
        return dest

    def generate_thumbnail(self, image_path: str, match_id: str) -> str:
        thumb_path = os.path.join(self.thumbs, f"{match_id}.jpg")
        if not os.path.exists(thumb_path):
            shutil.copy2(image_path, thumb_path)
        return thumb_path

    def save_query_image(self, query_id: str, pil_img) -> str:
        path = os.path.join(self.queries, f"{query_id}.jpg")
        pil_img.save(path, format="JPEG", quality=92)
        return path

    def build_results_payload(self, query_id: str, payload: dict) -> dict:
        matches = []
        for m in payload["matches"]:
            mid = m["match_id"]
            matches.append({
                "filename": m["filename"],
                "confidence": m["confidence"],
                "thumbnail_url": f"/thumbnails/{mid}.jpg",
                "full_image_url": f"/matched/{mid}-" + m["filename"],
                "face_data": {
                    "detected_faces": [
                        {
                            "face_id": "face-1",
                            "bounding_box": {"top": m["face_location"][0], "right": m["face_location"][1], "bottom": m["face_location"][2], "left": m["face_location"][3]},
                            "confidence": m["confidence"],
                            "face_crop_url": f"/face_crops/{mid}.jpg",
                            "landmarks": None
                        }
                    ],
                    "annotated_image_url": f"/annotated/{mid}.jpg"
                },
                "copied_to_matched": True,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            })
        qfaces = payload.get("query_faces", [])
        qid = query_id
        return {
            "query_id": qid,
            "matches": matches,
            "query_face_data": {
                "original_image_url": f"/query_images/{qid}.jpg",
                "detected_faces": qfaces,
                "annotated_image_url": f"/annotated/{qid}-annotated.jpg"
            },
            "total_scanned": payload.get("total_scanned", 0),
            "total_matches": len(matches)
        }

    def build_comparison_assets(self, query_id: str, match_id: str) -> dict:
        return {
            "query_id": query_id,
            "match_id": match_id,
            "comparison_image_url": f"/comparisons/{query_id}-{match_id}.jpg",
            "side_by_side_url": f"/comparisons/side-by-side-{match_id}.jpg",
            "overlay_comparison_url": f"/comparisons/overlay-{match_id}.jpg",
            "similarity_heatmap_url": f"/comparisons/heatmap-{match_id}.jpg",
            "face_analysis": {
                "query_face": {
                    "quality_metrics": {"brightness": 0.7, "contrast": 0.8, "sharpness": 0.9, "face_angle": 4.2},
                    "face_attributes": {"estimated_age": "25-35", "gender_confidence": 0.85, "emotion_detected": "neutral"}
                },
                "match_face": {
                    "quality_metrics": {"brightness": 0.6, "contrast": 0.7, "sharpness": 0.8, "face_angle": 6.1},
                    "similarity_score": 0.87,
                    "matching_features": ["eye_distance", "nose_shape", "face_outline"]
                }
            }
        }

    def build_visualizations(self, query_id: str, payload: dict) -> dict:
        return {
            "query_id": query_id,
            "visualization_data": {
                "confidence_distribution_chart": f"/charts/conf-dist-{query_id}.png",
                "match_timeline_chart": f"/charts/timeline-{query_id}.png",
                "face_quality_scatter": f"/charts/quality-{query_id}.png",
                "processing_performance_chart": f"/charts/perf-{query_id}.png",
            },
            "summary_stats": {
                "total_faces_detected": len(payload.get("query_faces", [])),
                "avg_confidence": round(sum([m["confidence"] for m in payload["matches"]])/max(1,len(payload["matches"])), 3) if payload.get("matches") else 0.0,
                "highest_confidence": max([m["confidence"] for m in payload["matches"]], default=0.0),
                "processing_time_total": f"{payload.get('processing_time', 0.0)}s",
                "faces_per_second": 0.0
            }
        }

    def build_logs(self, query_id: str, tracker) -> dict:
        logs = tracker.logs
        info = sum(1 for l in logs if l["level"] == "INFO")
        warn = sum(1 for l in logs if l["level"] == "WARNING")
        err = sum(1 for l in logs if l["level"] == "ERROR")
        return {
            "query_id": query_id,
            "logs": logs,
            "summary": {
                "total_logs": len(logs),
                "info_count": info,
                "warning_count": warn,
                "error_count": err,
                "processing_duration": "N/A"
            }
        }
