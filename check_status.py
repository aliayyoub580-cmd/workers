#!/usr/bin/env python
"""Direct test of job claiming logic"""

import json
import sys
from pathlib import Path

store_path = Path('C:/Users/Atif/Desktop/docflow-pro/storage/local-db.json')
store = json.loads(store_path.read_text())

print(f"Total jobs: {len(store['conversion_jobs'])}")

# Check each job's status
for job_id, job in store['conversion_jobs'].items():
    status = job.get('status')
    print(f"  {job_id[:8]}... => status={repr(status)} (type={type(status).__name__})")
    if status == "queued":
        print(f"    ✓ This one is queued!")
        sys.exit(0)

print("\n❌ No queued jobs found!")
