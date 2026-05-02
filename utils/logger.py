"""
Logger utility for conversions
"""

import logging
import os
from datetime import datetime
from supabase import create_client

logger = logging.getLogger(__name__)

# Initialize Supabase client
supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

if supabase_url and supabase_key:
    supabase = create_client(supabase_url, supabase_key)
else:
    supabase = None


def log_conversion(job_id, tool, status, input_size, output_size):
    """
    Log conversion activity
    """
    if not supabase:
        return

    try:
        supabase.table("usage_logs").insert({
            "job_id": job_id,
            "tool": tool,
            "status": status,
            "input_size": input_size,
            "output_size": output_size,
            "created_at": datetime.now().isoformat()
        }).execute()
    except Exception as e:
        logger.error(f"Error logging conversion: {str(e)}")
