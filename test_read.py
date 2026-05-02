#!/usr/bin/env python
"""Test _read_local_store"""
from utils.database import _read_local_store

store = _read_local_store()
print(f"Store keys: {list(store.keys())}")
print(f"Total jobs: {len(store['conversion_jobs'])}")

for job_id in list(store['conversion_jobs'].keys())[:3]:
    print(f"  {job_id[:8]}... status={store['conversion_jobs'][job_id]['status']}")
