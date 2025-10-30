from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import random
from typing import List, Dict, Tuple
from geopy.distance import geodesic
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
from datetime import datetime, timedelta

# ----------------- App & CORS -----------------
app = FastAPI(title="Smart Waste Management API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # in dev; lock down in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------- Configuration -----------------
NUM_VEHICLES = 3
VEHICLE_CAPACITY = 10  # bins per vehicle

# Depot (GHMC office area - Nampally, Hyderabad)
DEPOT: Tuple[float, float] = (17.385044, 78.486671)

def random_bins(n: int, center: Tuple[float, float], radius_deg: float = 0.05):
    bins = []
    for i in range(n):
        lat_offset = random.uniform(-radius_deg, radius_deg)
        lon_offset = random.uniform(-radius_deg, radius_deg)
        bins.append({
            "id": i + 1,
            "lat": center[0] + lat_offset,
            "lon": center[1] + lon_offset,
            "status": random.choice(["FULL", "EMPTY"])
        })
    return bins

# In-memory data store
BINS: List[Dict] = random_bins(15, DEPOT)

# ----------------- Vans (simulated) -----------------
VANS = [
    {
        "id": 1,
        "name": "Van 1",
        "status": "FREE",  # FREE or BUSY
        "lat": DEPOT[0],
        "lon": DEPOT[1],
        "assigned_route": [],  # list of dicts {bin_id, eta_iso}
        "assigned_at": None,
    },
    {
        "id": 2,
        "name": "Van 2",
        "status": "FREE",
        "lat": DEPOT[0],
        "lon": DEPOT[1],
        "assigned_route": [],
        "assigned_at": None,
    },
    {
        "id": 3,
        "name": "Van 3",
        "status": "FREE",
        "lat": DEPOT[0],
        "lon": DEPOT[1],
        "assigned_route": [],
        "assigned_at": None,
    },
]

# ----------------- Models -----------------
class BinUpdate(BaseModel):
    id: int
    status: str  # "FULL" or "EMPTY"

# ----------------- Distance & Solver -----------------
def create_distance_matrix(locations: List[Tuple[float, float]]) -> Dict[int, Dict[int, int]]:
    size = len(locations)
    matrix: Dict[int, Dict[int, int]] = {}
    for i in range(size):
        matrix[i] = {}
        for j in range(size):
            if i == j:
                matrix[i][j] = 0
            else:
                # meters as integer cost
                matrix[i][j] = int(geodesic(locations[i], locations[j]).meters)
    return matrix

def solve_cvrp(distance_matrix: Dict[int, Dict[int, int]], num_vehicles: int, capacity: int):
    """
    Solve the Capacitated Vehicle Routing Problem (CVRP) using OR-Tools.
    Returns list of routes (each route is list of node indices), and total distance.
    """
    n = len(distance_matrix)
    manager = pywrapcp.RoutingIndexManager(n, num_vehicles, 0)  # depot index 0
    routing = pywrapcp.RoutingModel(manager)

    def distance_cb(from_index, to_index):
        return distance_matrix[manager.IndexToNode(from_index)][manager.IndexToNode(to_index)]

    transit_idx = routing.RegisterTransitCallback(distance_cb)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_idx)

    # Capacity constraint (each bin is demand 1)
    def demand_cb(from_index):
        node = manager.IndexToNode(from_index)
        return 1 if node != 0 else 0  # depot has no demand

    demand_idx = routing.RegisterUnaryTransitCallback(demand_cb)
    routing.AddDimensionWithVehicleCapacity(
        demand_idx,
        0,  # null capacity slack
        [capacity] * num_vehicles,  # vehicle capacities
        True,  # start cumul to zero
        'Capacity'
    )

    search_params = pywrapcp.DefaultRoutingSearchParameters()
    search_params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    search_params.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    search_params.time_limit.seconds = 30

    solution = routing.SolveWithParameters(search_params)
    if not solution:
        return [], 0

    # Extract routes
    routes = []
    total_distance = 0
    for vehicle_id in range(num_vehicles):
        index = routing.Start(vehicle_id)
        route = []
        route_distance = 0
        while not routing.IsEnd(index):
            node = manager.IndexToNode(index)
            route.append(node)
            prev_index = index
            index = solution.Value(routing.NextVar(index))
            route_distance += routing.GetArcCostForVehicle(prev_index, index, vehicle_id)
        route.append(manager.IndexToNode(index))  # end at depot
        routes.append(route)
        total_distance += route_distance

    return routes, total_distance

# ----------------- API -----------------
@app.get("/")
def home():
    return {"message": "Smart Waste Management API Running 🚛", "depot": DEPOT}

@app.get("/bins")
def get_bins():
    return BINS

@app.get("/full-bins")
def get_full_bins():
    return [b for b in BINS if b["status"].upper() == "FULL"]

@app.post("/update-bin")
def update_bin(data: BinUpdate):
    new_status = data.status.upper()
    if new_status not in {"FULL", "EMPTY"}:
        raise HTTPException(status_code=400, detail="status must be FULL or EMPTY")
    for b in BINS:
        if b["id"] == data.id:
            b["status"] = new_status
            return {"message": f"Bin {b['id']} updated to {b['status']}"}
    raise HTTPException(status_code=404, detail="Bin not found")

@app.post("/seed")
def reseed_statuses():
    for b in BINS:
        b["status"] = random.choice(["FULL", "EMPTY"])
    return {"message": "Randomized all bin statuses"}

@app.get("/route")
def get_route():
    full_bins = [b for b in BINS if b["status"].upper() == "FULL"]
    if not full_bins:
        return {"message": "No bins full right now", "routes": [], "total_distance_km": 0}

    # Locations: depot (index 0) + full bin coords
    locations = [DEPOT] + [(b["lat"], b["lon"]) for b in full_bins]
    dist_matrix = create_distance_matrix(locations)
    routes, total_m = solve_cvrp(dist_matrix, NUM_VEHICLES, VEHICLE_CAPACITY)

    if not routes:
        return {"message": "No solution found", "routes": [], "total_distance_km": 0}

    # Map back to depot/bin data for each route
    routes_output = []
    for vehicle_id, route_idxs in enumerate(routes):
        route_output = []
        ordered_bin_ids = []
        for idx in route_idxs:
            if idx == 0:
                route_output.append({"type": "Depot", "location": list(DEPOT)})
            else:
                bin_info = full_bins[idx - 1]
                route_output.append({
                    "type": f"Bin {bin_info['id']}",
                    "bin_id": bin_info["id"],
                    "location": [bin_info["lat"], bin_info["lon"]]
                })
                ordered_bin_ids.append(bin_info["id"])
        routes_output.append({
            "vehicle_id": vehicle_id + 1,
            "route": route_output,
            "ordered_bin_ids": ordered_bin_ids
        })

    return {
        "routes": routes_output,
        "total_distance_km": round(total_m / 1000, 2)
    }


@app.get("/vans")
def get_vans():
    # return a copy so callers don't mutate server-side state
    return VANS


@app.post("/allocate")
def allocate_route():
    """Allocate optimized routes to all free vans.
    Computes CVRP routes and assigns each route to a free van.
    """
    full_bins = [b for b in BINS if b["status"].upper() == "FULL"]
    if not full_bins:
        return {"message": "No bins to allocate", "allocated": False}

    free_vans = [v for v in VANS if v["status"] == "FREE"]
    if not free_vans:
        raise HTTPException(status_code=400, detail="No free vans available")

    num_free = len(free_vans)
    if num_free > NUM_VEHICLES:
        num_free = NUM_VEHICLES  # cap at configured

    # compute optimized routes
    locations = [DEPOT] + [(b["lat"], b["lon"]) for b in full_bins]
    dist_matrix = create_distance_matrix(locations)
    routes, total_m = solve_cvrp(dist_matrix, num_free, VEHICLE_CAPACITY)
    if not routes:
        raise HTTPException(status_code=500, detail="Failed to compute routes")

    # Assign routes to free vans
    allocations = []
    for i, route_idxs in enumerate(routes):
        van = free_vans[i]
        van["status"] = "BUSY"
        van["assigned_at"] = datetime.utcnow().isoformat()

        # Compute schedule for this route
        SPEED_KMPH = 25.0
        SPEED_M_PER_H = SPEED_KMPH * 1000.0
        schedule = []
        cumulative_m = 0
        prev_loc = locations[route_idxs[0]]
        for idx in route_idxs[1:]:
            loc = locations[idx]
            step_m = geodesic(prev_loc, loc).meters
            cumulative_m += step_m
            minutes = (cumulative_m / SPEED_M_PER_H) * 60.0
            if idx == 0:
                schedule.append({"type": "Depot", "location": list(loc), "eta_minutes": round(minutes, 1)})
            else:
                binfo = full_bins[idx - 1]
                schedule.append({
                    "type": f"Bin {binfo['id']}",
                    "bin_id": binfo["id"],
                    "location": [binfo["lat"], binfo["lon"]],
                    "eta_minutes": round(minutes, 1),
                })
            prev_loc = loc
        van["assigned_route"] = schedule
        allocations.append({
            "van": van,
            "route": schedule,
        })

    return {
        "allocated": True,
        "allocations": allocations,
        "total_distance_km": round(total_m / 1000, 2),
    }


@app.get("/eta/{bin_id}")
def get_eta(bin_id: int):
    """Return ETA (minutes) for a given bin id. If a van is already assigned with that bin in route,
    return the ETA from that van schedule. Otherwise estimate ETA from nearest free van (direct).
    """
    # First check assigned vans
    for v in VANS:
        if v["status"] == "BUSY" and v.get("assigned_route"):
            for stop in v["assigned_route"]:
                if stop.get("bin_id") == bin_id:
                    # return eta minutes relative to now
                    assigned_at = v.get("assigned_at")
                    if assigned_at:
                        assigned_dt = datetime.fromisoformat(assigned_at)
                        eta_minutes = stop["eta_minutes"]
                        eta_time = assigned_dt + timedelta(minutes=eta_minutes)
                        return {"van_id": v["id"], "eta_minutes": eta_minutes, "eta_iso": eta_time.isoformat()}

    # otherwise estimate from nearest free van (or any van, as fallback)
    # find bin coordinates
    target = None
    for b in BINS:
        if b["id"] == bin_id:
            target = (b["lat"], b["lon"])
            break
    if not target:
        raise HTTPException(status_code=404, detail="Bin not found")

    candidate_vans = [v for v in VANS if v["status"] == "FREE"]
    if not candidate_vans:
        candidate_vans = VANS

    best = None
    best_m = None
    for v in candidate_vans:
        d = geodesic((v["lat"], v["lon"]), target).meters
        if best_m is None or d < best_m:
            best_m = d
            best = v

    SPEED_KMPH = 25.0
    SPEED_M_PER_H = SPEED_KMPH * 1000.0
    minutes = (best_m / SPEED_M_PER_H) * 60.0 if best_m is not None else None
    eta_time = (datetime.utcnow() + timedelta(minutes=minutes)).isoformat() if minutes is not None else None
    return {"van_id": best["id"], "eta_minutes": round(minutes, 1) if minutes is not None else None, "eta_iso": eta_time}
