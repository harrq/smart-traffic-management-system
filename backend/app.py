from fastapi import FastAPI
from pydantic import BaseModel, Field

from src.congestion_analysis import analyze_congestion
from src.signal_controller import (
    allocate_signal,
    calculate_green_time
)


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

    return {
        "message": "Smart Traffic Management System API",
        "status": "Running"
    }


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