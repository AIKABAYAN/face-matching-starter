import time

class ProgressTracker:
    def __init__(self, query_id: str, total_files: int):
        self.query_id = query_id
        self.total_files = total_files
        self.current_file = 0
        self.matches_found = 0
        self.start_time = time.time()
        self.status = "processing"
        self.current_filename = ""
        self.logs = []

    def update_progress(self, current_file: int, filename: str):
        self.current_file = current_file
        self.current_filename = filename

    def add_match(self, match_data: dict):
        self.matches_found += 1
        self.add_log("INFO", "Match found", match_data)

    def add_log(self, level: str, message: str, metadata: dict | None = None):
        self.logs.append({
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "level": level,
            "message": message,
            "metadata": metadata or {}
        })

    def _rate(self) -> float:
        elapsed = time.time() - self.start_time
        return self.current_file / elapsed if elapsed > 0 else 0.0

    def _eta(self) -> str:
        rate = self._rate()
        if rate <= 0:
            return "unknown"
        remaining = max(self.total_files - self.current_file, 0)
        secs = int(remaining / rate)
        return f"{secs} seconds"

    def get_progress_api(self) -> dict:
        pct = (self.current_file / self.total_files * 100.0) if self.total_files else 0.0
        return {
            "query_id": self.query_id,
            "status": self.status,
            "progress": {
                "current_file": self.current_file,
                "total_files": self.total_files,
                "percentage": round(pct, 2),
                "current_filename": self.current_filename,
                "matches_found": self.matches_found,
                "processing_rate": f"{self._rate():.2f} files/sec",
                "estimated_remaining": self._eta(),
            },
            "logs": self.logs[-50:],
        }

    def mark_completed(self):
        self.status = "completed"
