"""
DocFlow Pro - Python Conversion Worker
Main worker process that consumes conversion jobs from Redis queue
"""

import asyncio
import logging
import os
import sys

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import conversion handlers
from converters import (
    pdf_to_word,
    word_to_pdf,
    pdf_to_excel,
    excel_to_pdf,
    image_to_pdf,
    pdf_to_image,
    image_converter,
    excel_to_csv,
    csv_to_excel,
    txt_to_pdf,
    pdf_to_txt,
    txt_to_docx,
    docx_to_txt
)

# Import services
from utils.database import update_job_status, get_job_record
from utils.logger import log_conversion

# Map tool IDs to conversion handlers
CONVERSION_HANDLERS = {
    "pdf-to-word": pdf_to_word.convert,
    "word-to-pdf": word_to_pdf.convert,
    "pdf-to-excel": pdf_to_excel.convert,
    "excel-to-pdf": excel_to_pdf.convert,
    "image-to-pdf": image_to_pdf.convert,
    "pdf-to-jpg": pdf_to_image.convert_to_jpg,
    "pdf-to-png": pdf_to_image.convert_to_png,
    "pdf-to-txt": pdf_to_txt.convert,
    "txt-to-pdf": txt_to_pdf.convert,
    "excel-to-csv": excel_to_csv.convert,
    "csv-to-excel": csv_to_excel.convert,
    "txt-to-docx": txt_to_docx.convert,
    "docx-to-txt": docx_to_txt.convert,
    "jpg-to-png": image_converter.jpg_to_png,
    "png-to-jpg": image_converter.png_to_jpg,
    "svg-to-png": image_converter.svg_to_png,
}


async def process_job(job):
    """Process a conversion job"""
    try:
        job_id = job.id
        data = job.data

        logger.info(f"Processing job {job_id}: {data['tool']}")

        # Update status to processing
        await asyncio.to_thread(update_job_status, job_id, "processing")

        tool = data.get("tool")
        input_path = data.get("inputPath")
        output_format = data.get("outputFormat")

        # Get conversion handler
        if tool not in CONVERSION_HANDLERS:
            raise ValueError(f"Unknown conversion tool: {tool}")

        handler = CONVERSION_HANDLERS[tool]

        # Run conversion
        output_path = await asyncio.to_thread(handler, input_path, output_format)

        # Update status to completed
        await asyncio.to_thread(update_job_status, job_id, "completed", {"outputPath": output_path})

        # Log successful conversion
        await asyncio.to_thread(
            log_conversion,
            job_id,
            tool,
            "completed",
            os.path.getsize(input_path),
            os.path.getsize(output_path)
        )

        logger.info(f"Job {job_id} completed successfully")
        return {"status": "completed", "outputPath": output_path}

    except Exception as e:
        logger.error(f"Error processing job {job.id}: {str(e)}")
        
        # Update status to failed
        try:
            await asyncio.to_thread(update_job_status, job.id, "failed", {"errorMessage": str(e)})
            await asyncio.to_thread(log_conversion, job.id, job.data.get("tool"), "failed", 0, 0)
        except Exception:
            pass

        raise


async def worker_loop(poll_interval=3):
    """
    Simple polling worker loop that claims jobs from Supabase and executes handlers.
    Falls back to direct Redis/BullMQ processing if available.
    """
    from utils.database import get_next_queued_job, update_job_status, update_job_progress

    logger.info("Starting DocFlow Pro polling worker loop")

    while True:
        try:
            # Call get_next_queued_job in a thread (it's a sync function)
            job = await asyncio.to_thread(get_next_queued_job)
            if not job:
                await asyncio.sleep(poll_interval)
                continue

            job_id = job.get("id")
            tool = job.get("tool")
            input_path = job.get("stored_input_path")
            output_format = job.get("output_format")

            logger.info(f"Claimed job {job_id} for tool {tool}")

            handler = CONVERSION_HANDLERS.get(tool)
            if not handler:
                await asyncio.to_thread(update_job_status, job_id, "failed", {"errorMessage": f"Unknown tool {tool}"})
                continue

            try:
                # Report initial progress
                await asyncio.to_thread(update_job_progress, job_id, 20)
                
                # Run conversion in thread
                result = await asyncio.to_thread(handler, input_path, output_format)
                
                # Report 80% progress after conversion completes
                await asyncio.to_thread(update_job_progress, job_id, 80)
                
                # Update status to completed
                await asyncio.to_thread(update_job_status, job_id, "completed", {"outputPath": result})
                
                # Report 100% progress
                await asyncio.to_thread(update_job_progress, job_id, 100)
                
                # Log successful conversion
                await asyncio.to_thread(
                    log_conversion,
                    job_id,
                    tool,
                    "completed",
                    os.path.getsize(input_path),
                    os.path.getsize(result)
                )
                logger.info(f"Job {job_id} completed via polling worker")
            except Exception as e:
                logger.error(f"Job {job_id} failed during conversion: {str(e)}")
                await asyncio.to_thread(update_job_status, job_id, "failed", {"errorMessage": str(e)})

        except Exception as e:
            logger.error(f"Worker loop error: {str(e)}")
            await asyncio.sleep(poll_interval)


async def main():
    logger.info("Starting DocFlow Pro Worker")
    # Use polling loop for cross-language compatibility
    await worker_loop()


if __name__ == "__main__":
    import asyncio
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Worker stopped")
        sys.exit(0)
