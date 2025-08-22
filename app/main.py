from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from typing import Optional
from .schemas import DriverCreate, DriverUpdateLocation, GridConfig, RideRequest, RideMatch
from .store import DataStore
from .graph import GridGraph
from .matcher import Matcher

app = FastAPI(title="Ride Sharing Optimization System", version="1.0.0")

store = DataStore(demand_window_seconds=120)
graph = GridGraph(width=20, height=20, blocked=set())
matcher = Matcher(store, graph)

@app.get("/")
def root():
    return {"message": "Ride Sharing Optimization System is running", "docs": "/docs"}

@app.post("/drivers")
def add_driver(payload: DriverCreate):
    store.add_driver(payload.driver_id, payload.x, payload.y)
    return {"status": "ok", "driver": store.get_driver(payload.driver_id)}

@app.patch("/drivers/{driver_id}")
def update_driver(driver_id: str, payload: DriverUpdateLocation):
    try:
        store.update_driver(driver_id, x=payload.x, y=payload.y, available=payload.available)
    except KeyError:
        raise HTTPException(status_code=404, detail="Driver not found")
    return {"status": "ok", "driver": store.get_driver(driver_id)}

@app.post("/graph/grid")
def configure_grid(cfg: GridConfig):
    global graph, matcher
    blocked = set(tuple(b) for b in (cfg.blocked or []))
    graph = GridGraph(width=cfg.width, height=cfg.height, blocked=blocked)
    matcher.set_graph(graph)
    return {"status": "ok", "graph": {"width": cfg.width, "height": cfg.height, "blocked": list(blocked)}}

@app.post("/rides/request", response_model=RideMatch)
def request_ride(req: RideRequest):
    store.note_request()
    rider_loc = (req.x, req.y)
    result = matcher.match_nearest(rider_loc, req.distance_mode)
    if result is None:
        raise HTTPException(status_code=503, detail="No available drivers or path not found")
    driver_id, driver_loc, dist = result
    pricing = matcher.surge_pricing()
    return RideMatch(rider_id=req.rider_id, driver_id=driver_id, rider_location=rider_loc, driver_location=driver_loc, distance=dist, pricing=pricing)

@app.post("/rides/complete/{driver_id}")
def complete_ride(driver_id: str, x: Optional[int] = None, y: Optional[int] = None):
    # Optionally update driver location to rider location end (if provided), then mark available
    try:
        if x is not None or y is not None:
            existing = store.get_driver(driver_id)
            if existing is None:
                raise HTTPException(status_code=404, detail="Driver not found")
            nx = x if x is not None else existing["x"]
            ny = y if y is not None else existing["y"]
            store.update_driver(driver_id, x=nx, y=ny)
        store.mark_available(driver_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Driver not found")
    return {"status": "ok", "driver": store.get_driver(driver_id)}

@app.get("/state")
def state():
    stats = store.demand_stats()
    return {"drivers": store.drivers, "stats": stats}
