import os
import uuid
import json
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from .config import PipelineConfig
from .pipeline import run_pipeline
from .utils.image_io import validate_and_load_image

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOBS_DIR = os.path.join(BASE_DIR, 'jobs')
FRONTEND_DIR = os.path.join(BASE_DIR, 'frontend')

app = FastAPI(title="Paint-by-Number Generator")

# Mount static files
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/", response_class=HTMLResponse)
async def index():
    """Serve the main page."""
    index_path = os.path.join(FRONTEND_DIR, 'index.html')
    with open(index_path, 'r') as f:
        return f.read()


@app.post("/api/upload")
async def upload_image(
    file: UploadFile = File(...),
    num_colors: int = Form(default=24, ge=8, le=48),
    detail_level: str = Form(default="medium")
):
    """
    Upload an image and generate paint-by-number.

    Args:
        file: Image file
        num_colors: Number of colors (8-48)
        detail_level: low/medium/high for segment count
    """
    # Map detail level to segments
    detail_map = {
        "low": 400,
        "medium": 800,
        "high": 1400
    }
    n_segments = detail_map.get(detail_level, 800)

    # Create job
    job_id = str(uuid.uuid4())
    job_dir = os.path.join(JOBS_DIR, job_id)
    os.makedirs(job_dir, exist_ok=True)

    try:
        # Read and validate image
        file_bytes = await file.read()
        img = validate_and_load_image(file_bytes)

        # Configure pipeline
        config = PipelineConfig(
            num_colors=num_colors,
            n_segments=n_segments
        )

        # Save initial status
        with open(os.path.join(job_dir, 'metadata.json'), 'w') as f:
            json.dump({'status': 'processing'}, f)

        # Run pipeline synchronously
        result = run_pipeline(img, job_dir, config)

        return {
            "job_id": job_id,
            "status": "completed"
        }

    except ValueError as e:
        # Clean up on error
        with open(os.path.join(job_dir, 'metadata.json'), 'w') as f:
            json.dump({'status': 'error', 'error': str(e)}, f)
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        with open(os.path.join(job_dir, 'metadata.json'), 'w') as f:
            json.dump({'status': 'error', 'error': str(e)}, f)
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")


@app.get("/api/status/{job_id}")
async def get_status(job_id: str):
    """Get job status."""
    metadata_path = os.path.join(JOBS_DIR, job_id, 'metadata.json')

    if not os.path.exists(metadata_path):
        raise HTTPException(status_code=404, detail="Job not found")

    with open(metadata_path, 'r') as f:
        return json.load(f)


@app.get("/api/preview/{job_id}")
async def get_preview(job_id: str):
    """Get preview image."""
    preview_path = os.path.join(JOBS_DIR, job_id, 'preview.png')

    if not os.path.exists(preview_path):
        raise HTTPException(status_code=404, detail="Preview not found")

    return FileResponse(preview_path, media_type="image/png")


@app.get("/api/download/{job_id}")
async def download_pdf(job_id: str):
    """Download the generated PDF."""
    pdf_path = os.path.join(JOBS_DIR, job_id, 'result.pdf')

    if not os.path.exists(pdf_path):
        raise HTTPException(status_code=404, detail="PDF not found")

    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename="paint-by-number.pdf"
    )
