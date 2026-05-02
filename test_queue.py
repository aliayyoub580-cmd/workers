#!/usr/bin/env python
"""Test script to debug queue claiming"""

import json
from pathlib import Path
from utils.database import get_next_queued_job, update_job_progress

store_path = Path('C:/Users/Atif/Desktop/docflow-pro/storage/local-db.json')

# Check initial state
store = json.loads(store_path.read_text())
queued = [j for j in store['conversion_jobs'].values() if j.get('status') == 'queued']
print(f"📦 Found {len(queued)} queued jobs")

# Try to claim a job
print("\n🔍 Attempting to claim next job...")
job = get_next_queued_job()

if job:
    print(f"✅ Claimed job: {job['id'][:8]}...")
    print(f"   Status: {job['status']}")
    print(f"   Tool: {job['tool']}")
    
    # Check progress
    print(f"\n📊 Updating progress...")
    update_job_progress(job['id'], 25)
    print("✅ Progress updated")
else:
    print("❌ No jobs claimed")
    
    # Double-check store
    store = json.loads(store_path.read_text())
    print(f"\n📋 Recheck: {len([j for j in store['conversion_jobs'].values() if j.get('status') == 'queued'])} queued jobs")
    if queued:
        print(f"   First job status: {queued[0]['status']}")
