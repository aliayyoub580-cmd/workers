"""
Database utility for Python workers.
Uses Supabase when configured, otherwise a local JSON store for offline smoke tests.
"""

import json
import logging
import os
from datetime import datetime
from pathlib import Path

from supabase import create_client

logger = logging.getLogger(__name__)

supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
# Path from utils/database.py -> utils -> workers -> docflow-pro/backend (use parents[2])
local_store_path = Path(__file__).resolve().parents[2] / "backend" / "storage" / "local-db.json"

if not supabase_url or not supabase_key:
    logger.warning("Supabase credentials not configured")
    supabase = None
else:
    supabase = create_client(supabase_url, supabase_key)


def _ensure_local_store():
    local_store_path.parent.mkdir(parents=True, exist_ok=True)
    if not local_store_path.exists():
        local_store_path.write_text(json.dumps({"conversion_jobs": {}, "usage_logs": []}, indent=2), encoding="utf-8")


def _read_local_store():
    _ensure_local_store()
    return json.loads(local_store_path.read_text(encoding="utf-8"))


def _write_local_store(store):
    _ensure_local_store()
    local_store_path.write_text(json.dumps(store, indent=2), encoding="utf-8")


def _apply_status_update(job, status, data=None):
    job["status"] = status
    job["updated_at"] = datetime.now().isoformat()
    if status == "processing":
        job["started_at"] = datetime.now().isoformat()
    elif status == "completed":
        job["completed_at"] = datetime.now().isoformat()
        if data and "outputPath" in data:
            job["stored_output_path"] = data["outputPath"]
    elif status == "failed" and data and "errorMessage" in data:
        job["error_message"] = data["errorMessage"]
    return job


def update_job_status(job_id, status, data=None):
    """Update job status in database."""
    if not supabase:
        logger.warning("Supabase not configured, using local store for status update")
        store = _read_local_store()
        job = store["conversion_jobs"].get(job_id)
        if not job:
            return None
        store["conversion_jobs"][job_id] = _apply_status_update(job, status, data)
        _write_local_store(store)
        return store["conversion_jobs"][job_id]

    try:
        update_data = {"status": status}
        if status == "processing":
            update_data["started_at"] = datetime.now().isoformat()
        elif status == "completed":
            update_data["completed_at"] = datetime.now().isoformat()
            if data and "outputPath" in data:
                update_data["stored_output_path"] = data["outputPath"]
        elif status == "failed" and data and "errorMessage" in data:
            update_data["error_message"] = data["errorMessage"]

        supabase.table("conversion_jobs").update(update_data).eq("id", job_id).execute()
        logger.info(f"Updated job {job_id} status to {status}")
    except Exception as e:
        logger.error(f"Error updating job status: {str(e)}")


def update_job_progress(job_id, progress):
    """Update job progress (0-100)."""
    try:
        if not supabase:
            store = _read_local_store()
            job = store["conversion_jobs"].get(job_id)
            if job:
                job["progress"] = progress
                job["updated_at"] = datetime.now().isoformat()
                store["conversion_jobs"][job_id] = job
                _write_local_store(store)
            return

        supabase.table("conversion_jobs").update({"progress": progress}).eq("id", job_id).execute()
    except Exception as e:
        logger.error(f"Error updating job progress: {str(e)}")


def get_job_record(job_id):
    """Get job record from database."""
    if not supabase:
        logger.warning("Supabase not configured, reading from local store")
        store = _read_local_store()
        return store["conversion_jobs"].get(job_id)

    try:
        response = supabase.table("conversion_jobs").select("*").eq("id", job_id).execute()
        if response.data:
            return response.data[0]
        return None
    except Exception as e:
        logger.error(f"Error getting job record: {str(e)}")
        return None


def get_next_queued_job():
    """Return the next queued job, claiming it in the local store or Supabase."""
    if not supabase:
        logger.warning("Supabase not configured, using local store queue")
        store = _read_local_store()
        
        for job_id, job in store["conversion_jobs"].items():
            if job.get("status") == "queued":
                logger.info(f"Claiming queued job {job_id[:8]}...")
                updated_job = _apply_status_update(job, "processing")
                store["conversion_jobs"][job_id] = updated_job
                _write_local_store(store)
                logger.info(f"Claimed job {job_id[:8]}... updated status to processing")
                return updated_job
        
        return None

    try:
        resp = supabase.table("conversion_jobs").select("*").eq("status", "queued").limit(1).execute()
        if not resp.data:
            return None

        job = resp.data[0]
        job_id = job.get("id")
        claim_resp = supabase.table("conversion_jobs").update({"status": "processing", "started_at": datetime.now().isoformat()}).eq("id", job_id).eq("status", "queued").select().execute()
        if claim_resp and claim_resp.data:
            return claim_resp.data[0]

        return None
    except Exception as e:
        logger.error(f"Error fetching next queued job: {str(e)}")
        return None
