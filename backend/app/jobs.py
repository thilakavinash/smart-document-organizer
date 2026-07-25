from typing import Optional
from datetime import datetime
import threading

_jobs: dict[str, dict] = {}
_lock = threading.Lock()


def create_job(batch_id: str, total: int) -> dict:
    with _lock:
        job = {
            "batch_id": batch_id,
            "status": "running",
            "total": total,
            "processed": 0,
            "duplicates": 0,
            "failed": 0,
            "current_file": "",
            "message": "",
            "started_at": datetime.utcnow(),
            "finished_at": None,
        }
        _jobs[batch_id] = job
        return job


def update_job(batch_id: str, **kwargs):
    with _lock:
        if batch_id in _jobs:
            _jobs[batch_id].update(kwargs)


def get_job(batch_id: str) -> Optional[dict]:
    return _jobs.get(batch_id)


def finish_job(batch_id: str, processed: int, duplicates: int, failed: int):
    with _lock:
        if batch_id in _jobs:
            _jobs[batch_id].update({
                "status": "done",
                "processed": processed,
                "duplicates": duplicates,
                "failed": failed,
                "current_file": "",
                "message": f"Complete - {processed} processed, {duplicates} duplicates, {failed} failed",
                "finished_at": datetime.utcnow(),
            })


def fail_job(batch_id: str, error: str):
    with _lock:
        if batch_id in _jobs:
            _jobs[batch_id].update({
                "status": "error",
                "message": error,
            })