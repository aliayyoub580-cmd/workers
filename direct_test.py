#!/usr/bin/env python
"""Test the exact logic of get_next_queued_job"""

import json
from pathlib import Path
from datetime import datetime

store_path = Path('C:/Users/Atif/Desktop/docflow-pro/storage/local-db.json')

def test_claiming():
    """Mimic the exact get_next_queued_job logic"""
    
    store = json.loads(store_path.read_text())
    print(f"Loaded store with {len(store['conversion_jobs'])} jobs")
    
    for job_id, job in store["conversion_jobs"].items():
        status = job.get("status")
        print(f"Checking {job_id[:8]}... status={repr(status)}")
        
        if status == "queued":
            print(f"  ✓ Found queued job!")
            
            # Apply status update
            job["status"] = "processing"
            job["updated_at"] = datetime.now().isoformat()
            job["started_at"] = datetime.now().isoformat()
            
            store["conversion_jobs"][job_id] = job
            
            # Write back
            store_path.write_text(json.dumps(store, indent=2))
            print(f"  ✓ Saved to store")
            print(f"  ✓ Returning job")
            return job
    
    print("❌ No queued jobs found")
    return None

result = test_claiming()
if result:
    print(f"\n✅ Result: Job {result['id'][:8]}... status={result['status']}")
else:
    print("\n❌ No result")
