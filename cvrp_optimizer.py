"""
Capacitated Vehicle Routing Problem (CVRP) Optimizer for Smart Waste Collection System

This script solves the CVRP using Google OR-Tools to optimize routes for multiple vans
collecting waste from bins, starting and ending at a depot, with capacity constraints.

Features:
- Dynamic number of bins and vans
- Road-based distances (fallback to geodesic)
- Capacity constraints per van
- Depot as start/end for all vans
- Optional Folium map visualization

Requirements:
- ortools
- geopy
- folium (optional for visualization)
- requests (if using API for distances)

Usage:
    python cvrp_optimizer.py
"""

import math
from ortools.constraint_solver import pywrapcp
from ortools.constraint_solver import routing_enums_pb2
import geopy.distance
import folium
import random

# Configuration
NUM_BINS = 20  # Number of bins
NUM_VEHICLES = 3  # Number of vans
VEHICLE_CAPACITY = 10  # Bins per van
DEPOT_LAT = 17.385044  # Depot coordinates (Hyderabad example)
DEPOT_LON = 78.486671
SERVICE_TIME_PER_BIN = 5  # Minutes per bin

# Generate random bin locations within 15km radius
def generate_bins(num_bins, depot_lat, depot_lon, radius_km=15):
    bins = []
    for i in range(num_bins):
        # Random angle and distance
        angle = random.uniform(0, 2 * math.pi)
        distance = random.uniform(0, radius_km)
        # Convert to lat/lon (approximate)
        lat = depot_lat + (distance / 111.32) * math.cos(angle)  # 1 degree lat ~ 111.32 km
        lon = depot_lon + (distance / (111.32 * math.cos(math.radians(depot_lat)))) * math.sin(angle)
        bins.append((lat, lon))
    return bins

# Create distance matrix using geodesic distance (fallback)
def create_distance_matrix(locations):
    """
    Create a distance matrix in meters using geodesic distance.
    locations: list of (lat, lon) tuples, depot first.
    """
    n = len(locations)
    distance_matrix = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                dist = geopy.distance.geodesic(locations[i], locations[j]).meters
                distance_matrix[i][j] = int(dist)  # OR-Tools expects integers
    return distance_matrix

# Solve CVRP
def solve_cvrp(distance_matrix, num_vehicles, depot, capacity):
    """
    Solve the CVRP using OR-Tools.
    distance_matrix: 2D list of distances
    num_vehicles: int
    depot: index of depot (0)
    capacity: int, bins per vehicle
    Returns: solution object, manager, routing
    """
    manager = pywrapcp.RoutingIndexManager(len(distance_matrix), num_vehicles, depot)
    routing = pywrapcp.RoutingModel(manager)

    # Distance callback
    def distance_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return distance_matrix[from_node][to_node]

    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    # Capacity constraint (each bin is demand 1)
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return 1 if from_node != depot else 0  # Depot has no demand

    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,  # null capacity slack
        [capacity] * num_vehicles,  # vehicle capacities
        True,  # start cumul to zero
        'Capacity'
    )

    # Search parameters
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )
    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    )
    search_parameters.time_limit.seconds = 30  # 30 seconds limit

    # Solve
    solution = routing.SolveWithParameters(search_parameters)
    return solution, manager, routing

# Display routes
def display_routes(solution, manager, routing, distance_matrix, locations):
    """
    Print the routes and total distances.
    """
    total_distance = 0
    routes = []
    for vehicle_id in range(routing.vehicles()):
        index = routing.Start(vehicle_id)
        route = []
        route_distance = 0
        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            route.append(node_index)
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            route_distance += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
        route.append(manager.IndexToNode(index))  # End at depot
        routes.append(route)
        print(f"Vehicle {vehicle_id + 1}: Route: {route}, Distance: {route_distance} meters")
        total_distance += route_distance
    print(f"Total Distance: {total_distance} meters")
    return routes, total_distance

# Plot routes on Folium map
def plot_routes_on_map(routes, locations, depot_index=0):
    """
    Visualize routes on a Folium map with colored polylines.
    """
    center = locations[depot_index]
    m = folium.Map(location=center, zoom_start=12)

    # Depot
    folium.Marker(center, popup="Depot", icon=folium.Icon(color="blue", icon="home")).add_to(m)

    # Bins
    for i, loc in enumerate(locations):
        if i != depot_index:
            folium.Marker(loc, popup=f"Bin {i}", icon=folium.Icon(color="red", icon="trash")).add_to(m)

    # Routes
    colors = ['red', 'blue', 'green', 'purple', 'orange', 'darkred', 'lightred', 'beige', 'darkblue', 'darkgreen']
    for vehicle_id, route in enumerate(routes):
        color = colors[vehicle_id % len(colors)]
        route_coords = [locations[node] for node in route]
        folium.PolyLine(route_coords, color=color, weight=4, opacity=0.7, popup=f"Vehicle {vehicle_id + 1}").add_to(m)

    return m

# Main function
def main():
    # Generate data
    bins = generate_bins(NUM_BINS, DEPOT_LAT, DEPOT_LON)
    locations = [(DEPOT_LAT, DEPOT_LON)] + bins  # Depot first

    # Distance matrix
    distance_matrix = create_distance_matrix(locations)

    # Solve CVRP
    solution, manager, routing = solve_cvrp(distance_matrix, NUM_VEHICLES, 0, VEHICLE_CAPACITY)

    if solution:
        routes, total_distance = display_routes(solution, manager, routing, distance_matrix, locations)

        # Optional: Plot on map
        m = plot_routes_on_map(routes, locations)
        m.save('cvrp_routes.html')
        print("Map saved as cvrp_routes.html")
    else:
        print("No solution found.")

if __name__ == "__main__":
    main()