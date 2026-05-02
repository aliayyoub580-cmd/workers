"""
Utility functions for worker processes
"""

import subprocess
import logging

logger = logging.getLogger(__name__)


def run_command(cmd, timeout=300):
    """
    Run a shell command and return result
    """
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            timeout=timeout,
            shell=isinstance(cmd, str)
        )
        return result
    except subprocess.TimeoutExpired:
        logger.error(f"Command timed out: {cmd}")
        raise
    except Exception as e:
        logger.error(f"Error running command: {str(e)}")
        raise
