import os, time
from typing import List

class DatabaseScanner:
    def __init__(self, data_path: str):
        self.data_path = data_path
        self.supported = {".jpg", ".jpeg", ".png", ".bmp"}
        self._last_scan = time.time()

    def scan_directory(self) -> List[str]:
        files = []
        for root, _, fs in os.walk(self.data_path):
            for f in fs:
                if os.path.splitext(f)[1].lower() in self.supported:
                    files.append(os.path.join(root, f))
        self._last_scan = time.time()
        return files

    def count_files(self) -> int:
        return len(self.scan_directory())

    def last_scan_iso(self) -> str:
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(self._last_scan))
