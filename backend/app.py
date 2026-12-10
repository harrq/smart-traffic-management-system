from fastapi import FastAPI
from pydantic import BaseModel, Field
import cv2
import numpy as np
import base64
import threading
from fastapi.staticfiles import StaticFiles
from src.image_simulation import build_signal_schedule
from fastapi import UploadFile, File, HTTPException
from pathlib import Path
from fastapi.responses import FileResponse

from src.vehicle_detection import detect_vehicles
from src.vehicle_counting import count_vehicles
from src.congestion_analysis import analyze_congestion
from src.signal_controller import (
    allocate_signal,
    calculate_green_time
)

model_lock = threading.Lock()

MAX_IMAGE_SIZE = 10 * 1024 * 1024


app = FastAPI(
    title="Smart Traffic Management System",
    description="AI-powered adaptive traffic management",
    version="1.0.0"
)


class TrafficData(BaseModel):

    road1: int = Field(ge=0)
    road2: int = Field(ge=0)
    road3: int = Field(ge=0)
    road4: int = Field(ge=0)


@app.get("/")
def home():

    return FileResponse(
        BASE_DIR / "frontend" / "index.html",
        media_type="text/html"
    )


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


@app.post("/analyze-traffic")
def analyze_traffic(data: TrafficData):

    traffic_data = data.model_dump()

    selected_road, vehicle_count = analyze_congestion(
        traffic_data
    )

    signals = allocate_signal(
        traffic_data, selected_road
    )

    green_time = calculate_green_time(vehicle_count)

    return {
        "traffic_data": traffic_data,
        "selected_road": selected_road,
        "vehicle_count": vehicle_count,
        "signals": signals,
        "green_time": green_time
    }

def process_uploaded_image(file: UploadFile):

    # Step 1: Read uploaded image
    image_bytes = file.file.read(MAX_IMAGE_SIZE + 1)

    # Step 2: Validate file size
    if len(image_bytes) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image size must not exceed 10 MB"
        )

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty"
        )

    # Step 3: Convert bytes into NumPy array
    image_array = np.frombuffer(
        image_bytes,
        dtype=np.uint8
    )

    # Step 4: Decode image
    image = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid image: {file.filename}"
        )

    # Step 5: Detect and count vehicles
    with model_lock:

        result = detect_vehicles(image)

        category_count, total = count_vehicles(result)

        annotated_image = result.plot()

    # Step 6: Encode processed image
    success, buffer = cv2.imencode(
        ".jpg",
        annotated_image
    )

    if not success:
        raise HTTPException(
            status_code=500,
            detail="Unable to encode processed image"
        )

    # Step 7: Convert image into Base64
    encoded_image = base64.b64encode(
        buffer.tobytes()
    ).decode("utf-8")

    # Step 8: Return result
    return {
        "vehicle_count": total,
        "categories": dict(category_count),
        "green_time": calculate_green_time(total),
        "processed_image": (
            f"data:image/jpeg;base64,{encoded_image}"
        )
    }

@app.post("/analyze-images")
def analyze_images(

    road1: UploadFile = File(...),
    road2: UploadFile = File(...),
    road3: UploadFile = File(...),
    road4: UploadFile = File(...)

):

    roads = {
        "road1": road1,
        "road2": road2,
        "road3": road3,
        "road4": road4
    }

    results = {}

    traffic_data = {}

    # Process all four uploaded images
    for road, file in roads.items():

        image_result = process_uploaded_image(file)

        results[road] = image_result

        traffic_data[road] = image_result["vehicle_count"]

    # Analyze congestion
    selected_road, vehicle_count = analyze_congestion(
        traffic_data
    )

    # Allocate traffic signals
    signals = allocate_signal(
        traffic_data,
        selected_road
    )

    # Calculate green duration
    green_time = calculate_green_time(vehicle_count)

    return {
        "status": "success",
        "total_vehicles": sum(traffic_data.values()),
        "traffic_data": traffic_data,
        "selected_road": selected_road,
        "signals": signals,
        "green_time": green_time,
        "roads": results,
        "schedule": build_signal_schedule(traffic_data)
    }

BASE_DIR = Path(__file__).resolve().parent.parent
app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "frontend"),
    name="static"
)


@app.get("/image")
def image_page():

    return FileResponse(
        BASE_DIR / "frontend" / "image.html",
        media_type="text/html"
    )