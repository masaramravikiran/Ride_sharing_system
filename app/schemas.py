from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Tuple

class DriverCreate(BaseModel):
    driver_id: str = Field(..., examples=["D1")
    x: int
    y: int

class DriverUpdateLocation(BaseModel):
    x: int
    y: int
    available: Optional[bool] = True

class GridConfig(BaseModel):
    width: int
    height: int
    blocked: Optional[List[Tuple[int, int]]] = []

class RideRequest(BaseModel):
    rider_id: str
    x: int
    y: int
    distance_mode: Optional[Literal["manhattan", "bfs"]] = "manhattan"

class RideMatch(BaseModel):
    rider_id: str
    driver_id: str
    rider_location: Tuple[int, int]
    driver_location: Tuple[int, int]
    distance: int
    pricing: dict
