from typing import List, Tuple
import numpy as np
import face_recognition as fr
from PIL import Image
import os

class ImageProcessor:
    def __init__(self):
        pass

    def _pil_to_np(self, img: Image.Image) -> np.ndarray:
        return np.array(img)

    def extract_face_encodings_pil(self, img: Image.Image) -> Tuple[List[np.ndarray], list]:
        npimg = self._pil_to_np(img)
        boxes = fr.face_locations(npimg, model="hog")
        encs = fr.face_encodings(npimg, boxes)
        faces_meta = [
            {
                "face_id": f"face-{i+1}",
                "bounding_box": {"top": t, "right": r, "bottom": b, "left": l},
                "quality_score": 0.9,
            }
            for i, (t, r, b, l) in enumerate(boxes)
        ]
        return encs, faces_meta

    def compare_against_directory(self, query_enc: np.ndarray, files: List[str], tracker, threshold: float, max_matches: int, rmgr) -> list:
        matches = []
        for idx, path in enumerate(files, start=1):
            tracker.update_progress(idx, path)
            try:
                img = fr.load_image_file(path)
                boxes = fr.face_locations(img, model="hog")
                if not boxes:
                    tracker.add_log("WARNING", "No faces detected in file", {"filename": path})
                    continue
                encs = fr.face_encodings(img, boxes)
                for enc, box in zip(encs, boxes):
                    dist = np.linalg.norm(query_enc - enc)
                    confidence = float(max(0.0, 1.0 - dist))
                    if confidence >= threshold:
                        match_id = rmgr.generate_id()
                        file_size = os.path.getsize(path)
                        rmgr.copy_matched_file(path, match_id)
                        rmgr.generate_thumbnail(path, match_id)
                        matches.append({
                            "filename": os.path.basename(path),
                            "confidence": round(confidence, 4),
                            "face_location": list(box),
                            "file_size": file_size,
                            "match_id": match_id,
                        })
                        tracker.add_match({"filename": path, "confidence": confidence})
                        if len(matches) >= max_matches:
                            return sorted(matches, key=lambda m: m["confidence"], reverse=True)
            except Exception as e:
                tracker.add_log("ERROR", "Processing error", {"filename": path, "error": str(e)})
                continue
        return sorted(matches, key=lambda m: m["confidence"], reverse=True)
