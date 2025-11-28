#!/usr/bin/env python3
"""
Intelligent Route Finder for OpenStreetMap
==========================================

Group members:Yonada G/medhen, Zelalem Fisseha 
Date: 2025-11-28
Dependencies: osmnx, networkx, matplotlib, geopy
"""

import heapq
import math
from collections import deque
from typing import Dict, List, Optional, Tuple

import osmnx as ox
import re


class RouteSearchSystem:
    """Intelligent pathfinding for real-world street networks.
    
    Loads map data from OpenStreetMap and uses smart algorithms
    to calculate the best routes between any two points.
    """
    
    # Constraint thresholds
    MAX_DISTANCE_KM = 50
    MIN_DISTANCE_M = 100
    MAX_INPUT_LENGTH = 200
    MAX_PATH_NODES = 500
    MAX_EXPLORED_NODES = 100000
    MAX_ALTERNATIVE_PATHS = 2  # Find up to 2 optimal paths


    def __init__(self, place_name: str = "Addis Ababa, Ethiopia"):
        """
        Set up the pathfinding system with map data.

        Args:
            place_name: Location to load the street network for
        """
        print(f"Loading road network for {place_name}...")

        try:
            # Fetch the street network from OpenStreetMap
            # Using 'drive' mode to get all drivable streets
            self.graph_unprojected = ox.graph_from_place(
                place_name, network_type="drive", simplify=True
            )

            print(
                f"[OK] Successfully loaded {len(self.graph_unprojected.nodes)} nodes and {len(self.graph_unprojected.edges)} edges"
            )

            # Store the original graph for coordinate work
            # Create a projected version for precise distance measurements
            self.graph = ox.project_graph(self.graph_unprojected)

            print("[OK] Map data processed for accurate distance calculations")

        except Exception as e:
            raise RuntimeError(f"Failed to load road network: {e}")

    def get_places_from_graph(self, limit: int = 50) -> Dict[str, Tuple[float, float]]:
        """
        Extract places from the map data.

        Args:
            limit: Maximum number of places to return

        Returns:
            Dictionary mapping place names to coordinates
        """
        places = {}
        
        # Tags that indicate a place is worth showing
        place_tags = {
            'amenity', 'tourism', 'historic', 'shop', 'office', 
            'public_transport', 'building', 'landmark', 'place'
        }

        try:
            # Try to get places from the unprojected graph
            for node_id, data in self.graph_unprojected.nodes(data=True):
                # Check if node has a name tag
                if "name" in data and data["name"]:
                    name = data["name"]
                    
                    # Check if it has relevant tags indicating it's a place
                    has_place_tag = any(tag in data for tag in place_tags)
                    
                    # Include if it has a place tag OR if it's a named intersection/area
                    if has_place_tag or len(name) > 3:  # Avoid single letters/numbers
                        lat = data["y"]
                        lon = data["x"]
                        
                        # Avoid duplicates and overly technical names
                        if name not in places and len(name) < 60:
                            places[name] = (lat, lon)
                            
                            if len(places) >= limit:
                                break
        except Exception as e:
            print(f"[WARNING] Error extracting places from graph: {e}")
            return {}

        return places

    def display_available_locations(self):
        """
        Display available locations in Addis Ababa.
        """
        print("\n" + "=" * 70)
        print("AVAILABLE LOCATIONS IN ADDIS ABABA")
        print("=" * 70)

        # Popular spots and neighborhoods in Addis Ababa
        common_locations = [
            "Meskel Square",
            "Bole Airport",
            "Merkato",
            "Piazza",
            "Arat Kilo",
            "Lideta",
            "Arada",
            "Bole",
            "Kirkos",
            "Yeka",
            "Gulele",
            "Addis Ketema",
            "Kolfe Keranio",
            "Nifas Silk",
            "Akaki Kality",
            "Entoto Mountain",
            "Holy Trinity Cathedral",
            "St. George Cathedral",
            "National Palace",
            "Addis Ababa University",
            "Ethnological Museum",
            "Addis Ababa Museum",
            "Gullele Botanical Garden",
            "Menelik Palace",
            "Derg Monument",
            "Sheraton Hotel",
            "Hilton Hotel",
            "Radisson Blu Hotel",
            "Taitu Hotel",
            "Lemi Kura",
        ]

        print(f"\n[OK] Common locations in Addis Ababa:")
        print()

        # Display in two columns
        mid = (len(common_locations) + 1) // 2

        for i in range(mid):
            left = f"  • {common_locations[i]}"
            if i + mid < len(common_locations):
                right = f"  • {common_locations[i + mid]}"
                print(f"{left:<35} {right}")
            else:
                print(left)

        print("\n" + "=" * 70)
        print("\n[INFO] Tips:")
        print("   • Use the exact names shown above")
        print("   • Or use general area names: 'Bole', 'Merkato', 'Piazza'")
        print("   • Add 'Addis Ababa' for better results: 'Bole, Addis Ababa'")
        print("   • You can also use coordinates: '9.0320, 38.7469'")
        print("=" * 70)

    def geocode_location(self, location: str, verbose: bool = True) -> Optional[int]:
        """Convert location name to map node."""
        try:
            if "Addis Ababa" not in location and "Ethiopia" not in location:
                search_queries = [
                    f"{location}, Addis Ababa, Ethiopia",
                    f"{location} neighborhood, Addis Ababa, Ethiopia",
                    f"{location} area, Addis Ababa, Ethiopia",
                ]
            else:
                search_queries = [location]

            point = None
            used_query = None

            for query in search_queries:
                try:
                    point = ox.geocode(query)
                    used_query = query
                    break
                except Exception:
                    continue

            if point is None:
                raise ValueError(f"Could not geocode any variant of '{location}'")

            lat, lon = point

            nearest_node = ox.distance.nearest_nodes(
                self.graph_unprojected,
                lon,
                lat,
            )

            # Get node coordinates
            node_data = self.graph_unprojected.nodes[nearest_node]
            node_lat, node_lon = node_data["y"], node_data["x"]

            distance = ox.distance.great_circle(lat, lon, node_lat, node_lon)

            if verbose:
                print(f"   '{location}':")
                print(f"      Query: {used_query}")
                print(f"      Geocoded: ({lat:.6f}, {lon:.6f})")
                print(f"      Nearest node: {nearest_node}")
                print(f"      Node location: ({node_lat:.6f}, {node_lon:.6f})")
                print(f"      Distance: {distance:.1f}m")

            if distance > 1000:
                print(f"   [WARNING] Nearest road is {distance:.0f}m away")
                print(f"      Try being more specific")

            return nearest_node

        except Exception as e:
            print(f"Error geocoding '{location}': {e}")
            return None

    def get_node_coordinates(self, node_id: int) -> Tuple[float, float]:
        """
        Get coordinates for a node.
        """
        node_data = self.graph_unprojected.nodes[node_id]
        return (node_data["y"], node_data["x"])

    def haversine_distance(self, node1: int, node2: int) -> float:
        """
        Calculate straight-line distance between two nodes.
        """
        lat1, lon1 = self.get_node_coordinates(node1)
        lat2, lon2 = self.get_node_coordinates(node2)

        R = 6371000
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)

        a = (
            math.sin(delta_phi / 2) ** 2
            + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
        )
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

        return R * c

    def get_edge_length(self, node1: int, node2: int, edge_key: int = 0) -> float:
        """
        Get distance between two connected nodes.
        """
        try:
            edge_data = self.graph.get_edge_data(node1, node2, edge_key)
            return edge_data.get("length", 0)
        except:
            return 0

    # Search Algorithms
    def bfs_search(self, start: int, goal: int) -> Tuple[Optional[List[int]], Dict]:
        """
        Breadth-First Search - finds path with fewest turns.
        """
        if start == goal:
            return [start], {"nodes_explored": 0, "algorithm": "BFS", "explored_nodes": [start]}

        # Track nodes to visit
        queue = deque([start])

        visited = {start}
        parent = {start: None}
        nodes_explored = 0
        explored_nodes = []

        while queue:
            current = queue.popleft()
            nodes_explored += 1
            explored_nodes.append(current)
            
            # Safety check: prevent excessive exploration
            if nodes_explored > RouteSearchSystem.MAX_EXPLORED_NODES:
                print(f"\n[WARNING] BFS explored too many nodes, stopping search")
                return None, {"nodes_explored": nodes_explored, "algorithm": "BFS", "explored_nodes": explored_nodes}

            # Check if we reached the goal
            if current == goal:
                # Reconstruct path
                path = []
                node = goal
                while node is not None:
                    path.append(node)
                    node = parent[node]
                path.reverse()

                return path, {"nodes_explored": nodes_explored, "algorithm": "BFS", "explored_nodes": explored_nodes}

            for neighbor in self.graph.successors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    parent[neighbor] = current
                    queue.append(neighbor)

        return None, {"nodes_explored": nodes_explored, "algorithm": "BFS", "explored_nodes": explored_nodes}

    def uniform_cost_search(
        self, start: int, goal: int
    ) -> Tuple[Optional[List[int]], Dict]:
        """
        Uniform Cost Search - finds shortest distance path.
        """
        if start == goal:
            return [start], {"nodes_explored": 0, "algorithm": "UCS", "path_cost": 0, "explored_nodes": [start]}

        # Priority queue
        pq = [(0, start)]

        cost_so_far = {start: 0}
        parent = {start: None}
        nodes_explored = 0
        explored_nodes = []

        while pq:
            current_cost, current = heapq.heappop(pq)
            nodes_explored += 1
            explored_nodes.append(current)
            
            # Safety check: prevent excessive exploration
            if nodes_explored > RouteSearchSystem.MAX_EXPLORED_NODES:
                print(f"\n[WARNING] UCS explored too many nodes, stopping search")
                return None, {"nodes_explored": nodes_explored, "algorithm": "UCS", "explored_nodes": explored_nodes}

            # Check if we reached the goal
            if current == goal:
                # Reconstruct path
                path = []
                node = goal
                while node is not None:
                    path.append(node)
                    node = parent[node]
                path.reverse()

                return path, {
                    "nodes_explored": nodes_explored,
                    "algorithm": "UCS",
                    "path_cost": current_cost,
                    "explored_nodes": explored_nodes,
                }

            if current_cost > cost_so_far.get(current, float("inf")):
                continue
            for neighbor in self.graph.successors(current):
                edge_length = self.get_edge_length(current, neighbor)
                new_cost = current_cost + edge_length
                if new_cost < cost_so_far.get(neighbor, float("inf")):
                    cost_so_far[neighbor] = new_cost
                    parent[neighbor] = current
                    heapq.heappush(pq, (new_cost, neighbor))

        return None, {"nodes_explored": nodes_explored, "algorithm": "UCS", "explored_nodes": explored_nodes}

    def astar_search(self, start: int, goal: int) -> Tuple[Optional[List[int]], Dict]:
        """
        A* Search - smart pathfinding with distance estimation.
        """
        if start == goal:
            return [start], {"nodes_explored": 0, "algorithm": "A*", "path_cost": 0, "explored_nodes": [start]}
        h_start = self.haversine_distance(start, goal)
        pq = [(h_start, start)]

        g_score = {start: 0}
        parent = {start: None}
        nodes_explored = 0
        explored_nodes = []

        while pq:
            f_score, current = heapq.heappop(pq)
            nodes_explored += 1
            explored_nodes.append(current)
            
            # Safety check: prevent excessive exploration
            if nodes_explored > RouteSearchSystem.MAX_EXPLORED_NODES:
                print(f"\n[WARNING] A* explored too many nodes, stopping search")
                return None, {"nodes_explored": nodes_explored, "algorithm": "A*", "explored_nodes": explored_nodes}

            if current == goal:
                path = []
                node = goal
                while node is not None:
                    path.append(node)
                    node = parent[node]
                path.reverse()

                return path, {
                    "nodes_explored": nodes_explored,
                    "algorithm": "A*",
                    "path_cost": g_score[goal],
                    "explored_nodes": explored_nodes,
                }

            current_g = g_score.get(current, float("inf"))
            if f_score > current_g + self.haversine_distance(current, goal):
                continue
            for neighbor in self.graph.successors(current):
                edge_length = self.get_edge_length(current, neighbor)
                tentative_g = current_g + edge_length
                if tentative_g < g_score.get(neighbor, float("inf")):
                    g_score[neighbor] = tentative_g
                    h_score = self.haversine_distance(neighbor, goal)
                    f_score = tentative_g + h_score
                    parent[neighbor] = current
                    heapq.heappush(pq, (f_score, neighbor))

        return None, {"nodes_explored": nodes_explored, "algorithm": "A*", "explored_nodes": explored_nodes}

    def find_alternative_paths_astar(self, start: int, goal: int) -> tuple[list, Dict]:
        """Find multiple optimal paths using modified A* search."""
        if start == goal:
            return [[start]], {"nodes_explored": 0, "algorithm": "A*", "explored_nodes": [start]}
        
        h_start = self.haversine_distance(start, goal)
        pq = [(h_start, start, [start])]  # Store path in queue
        
        visited_paths = set()
        optimal_paths = []
        optimal_distance = None
        nodes_explored = 0
        explored_nodes = []
        
        while pq and len(optimal_paths) < self.MAX_ALTERNATIVE_PATHS:
            f_score, current, path = heapq.heappop(pq)
            nodes_explored += 1
            
            if current not in explored_nodes:
                explored_nodes.append(current)
            
            if nodes_explored > self.MAX_EXPLORED_NODES:
                break
            
            if current == goal:
                path_distance = self.calculate_path_distance(path)
                
                # First path sets the optimal distance
                if optimal_distance is None:
                    optimal_distance = path_distance
                    optimal_paths.append(path)
                # Only accept paths within 1% of optimal
                elif abs(path_distance - optimal_distance) < optimal_distance * 0.01:
                    # Check if this path is significantly different
                    path_set = set(path)
                    is_different = True
                    for existing_path in optimal_paths:
                        existing_set = set(existing_path)
                        # If paths share more than 70% of nodes, consider them the same
                        overlap = len(path_set & existing_set) / max(len(path_set), len(existing_set))
                        if overlap > 0.7:
                            is_different = False
                            break
                    
                    if is_different:
                        optimal_paths.append(path)
                else:
                    # Found worse path, stop searching
                    break
                continue
            
            # Create path signature to avoid revisiting
            path_sig = tuple(path)
            if path_sig in visited_paths:
                continue
            visited_paths.add(path_sig)
            
            current_g = self.calculate_path_distance(path)
            
            for neighbor in self.graph.successors(current):
                if neighbor not in path:  # Avoid cycles
                    new_path = path + [neighbor]
                    edge_length = self.get_edge_length(current, neighbor)
                    tentative_g = current_g + edge_length
                    h_score = self.haversine_distance(neighbor, goal)
                    f_score = tentative_g + h_score
                    heapq.heappush(pq, (f_score, neighbor, new_path))
        
        if not optimal_paths:
            return [], {"nodes_explored": nodes_explored, "algorithm": "A*", "explored_nodes": explored_nodes}
        
        return optimal_paths, {
            "nodes_explored": nodes_explored,
            "algorithm": "A*",
            "explored_nodes": explored_nodes,
            "optimal_distance": optimal_distance
        }

    def _calculate_path_overlap(self, path1: List[int], path2: List[int]) -> float:
        """Calculate what percentage of nodes are shared between two paths."""
        set1 = set(path1)
        set2 = set(path2)
        overlap = len(set1 & set2)
        return overlap / max(len(set1), len(set2))
    
    def block_road(self, node1: int, node2: int):
        """Temporarily block a road segment."""
        if self.graph.has_edge(node1, node2):
            # Store edge data before removing
            if not hasattr(self, 'blocked_edges'):
                self.blocked_edges = {}
            edge_data = self.graph.get_edge_data(node1, node2)
            self.blocked_edges[(node1, node2)] = edge_data
            self.graph.remove_edge(node1, node2)
            return True
        return False
    
    def unblock_road(self, node1: int, node2: int):
        """Restore a blocked road segment."""
        if hasattr(self, 'blocked_edges') and (node1, node2) in self.blocked_edges:
            edge_data = self.blocked_edges[(node1, node2)]
            for key, data in edge_data.items():
                self.graph.add_edge(node1, node2, key=key, **data)
            del self.blocked_edges[(node1, node2)]
            return True
        return False
    
    def unblock_all_roads(self):
        """Restore all blocked roads."""
        if hasattr(self, 'blocked_edges'):
            for (node1, node2), edge_data in list(self.blocked_edges.items()):
                self.unblock_road(node1, node2)

    def calculate_path_distance(self, path: List[int]) -> float:
        """
        Calculate total path distance.
        """
        if not path or len(path) < 2:
            return 0.0

        total_distance = 0.0
        for i in range(len(path) - 1):
            total_distance += self.get_edge_length(path[i], path[i + 1])

        return total_distance

    def validate_location_input(self, location: str) -> tuple[bool, str]:
        """Validate location input for security and format."""
        # Check length
        if len(location) > self.MAX_INPUT_LENGTH:
            return False, f"Location name too long (max {self.MAX_INPUT_LENGTH} characters)"
        
        # Check for suspicious characters
        if re.search(r'[<>{}\[\]\\;]', location):
            return False, "Invalid characters in location name"
        
        # Check if it looks like coordinates
        coord_pattern = r'^-?\d+\.\d+,\s*-?\d+\.\d+$'
        if re.match(coord_pattern, location):
            try:
                lat, lon = map(float, location.split(','))
                if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                    return False, "Coordinates out of valid range"
            except:
                return False, "Invalid coordinate format"
        
        return True, ""

    def search_route(self, start_location: str, goal_location: str) -> Dict:
        """
        Find routes between two locations using all algorithms.
        """
        print("\n" + "=" * 70)
        print("ROUTE SEARCH SYSTEM")
        print("=" * 70)

        # Validate inputs
        valid, error_msg = self.validate_location_input(start_location)
        if not valid:
            print(f"\n[ERROR] Invalid start location: {error_msg}")
            return {"error": "invalid_start_input"}
        
        valid, error_msg = self.validate_location_input(goal_location)
        if not valid:
            print(f"\n[ERROR] Invalid destination: {error_msg}")
            return {"error": "invalid_goal_input"}

        print("\n[GEOCODING] Finding locations...")
        print()

        start_node = self.geocode_location(start_location, verbose=True)
        print()
        goal_node = self.geocode_location(goal_location, verbose=True)

        if start_node is None:
            print(f"\n[ERROR] Invalid input: location not found - '{start_location}'")
            return {"error": "start_not_found"}

        if goal_node is None:
            print(f"\n[ERROR] Invalid input: location not found - '{goal_location}'")
            return {"error": "goal_not_found"}

        start_coords = self.get_node_coordinates(start_node)
        goal_coords = self.get_node_coordinates(goal_node)
        direct_distance = self.haversine_distance(start_node, goal_node)

        print("\n[ROUTE] Route Overview:")
        print(
            f"   Direct distance: {direct_distance:.1f}m ({direct_distance / 1000:.2f}km)"
        )

        if start_node == goal_node:
            if start_location.lower().strip() != goal_location.lower().strip():
                print(f"\n[WARNING] '{start_location}' and '{goal_location}' are the same location!")
                print("   Try being more specific")
            print("\n[OK] You are already at the destination.")
            return {"error": "already_at_destination"}

        # Check minimum distance
        if direct_distance < self.MIN_DISTANCE_M:
            print(f"\n[WARNING] Locations very close ({direct_distance:.1f}m)")
            print("   Consider walking - route may not be meaningful")
            return {"error": "distance_too_short"}

        # Check maximum distance
        MAX_DISTANCE_THRESHOLD = self.MAX_DISTANCE_KM * 1000
        if direct_distance > MAX_DISTANCE_THRESHOLD:
            print(
                f"\n[ERROR] Locations are too far apart: {direct_distance:.1f}m ({direct_distance / 1000:.2f}km)"
            )
            print(f"   Maximum supported distance: {MAX_DISTANCE_THRESHOLD / 1000:.1f}km")
            print("   Please choose locations closer together.")
            return {"error": "locations_too_far"}

        print("\n[SEARCH] Running algorithms...")

        results = {}

        print("   BFS...")
        bfs_path, bfs_stats = self.bfs_search(start_node, goal_node)
        if bfs_path:
            bfs_distance = self.calculate_path_distance(bfs_path)
            results["BFS"] = {
                "path": bfs_path,
                "distance": bfs_distance,
                "nodes_explored": bfs_stats["nodes_explored"],
                "explored_nodes": bfs_stats.get("explored_nodes", []),
            }

        print("   UCS...")
        ucs_path, ucs_stats = self.uniform_cost_search(start_node, goal_node)
        if ucs_path:
            ucs_distance = self.calculate_path_distance(ucs_path)
            results["UCS"] = {
                "path": ucs_path,
                "distance": ucs_distance,
                "nodes_explored": ucs_stats["nodes_explored"],
                "explored_nodes": ucs_stats.get("explored_nodes", []),
            }

        print("   A*...")
        astar_path, astar_stats = self.astar_search(start_node, goal_node)
        if astar_path:
            astar_distance = self.calculate_path_distance(astar_path)
            results["A*"] = {
                "path": astar_path,
                "distance": astar_distance,
                "nodes_explored": astar_stats["nodes_explored"],
                "explored_nodes": astar_stats.get("explored_nodes", []),
            }
            
            # Try to find alternative path (optional, may be slow)
            # Only search if primary path was found quickly
            if astar_stats["nodes_explored"] < 50000:
                astar_paths, alt_stats = self.find_alternative_paths_astar(start_node, goal_node)
                if len(astar_paths) > 1:
                    alt_path = astar_paths[1]
                    alt_distance = self.calculate_path_distance(alt_path)
                    results["A* (Alternative)"] = {
                        "path": alt_path,
                        "distance": alt_distance,
                        "nodes_explored": alt_stats["nodes_explored"],
                        "explored_nodes": alt_stats.get("explored_nodes", []),
                        "is_alternative": True,
                        "overlap_with_primary": self._calculate_path_overlap(astar_path, alt_path)
                    }

        if not results:
            print("\n[ERROR] No path found.")
            print("   Locations may not be connected by roads")
            return {"error": "no_path_found"}

        print("\n" + "=" * 70)
        print("RESULTS")
        print("=" * 70)

        for algo_name, data in results.items():
            is_alt = data.get("is_alternative", False)
            label = "[ALTERNATIVE]" if is_alt else ""
            
            print(f"\n{algo_name} {label}:")
            print(
                f"   Distance:        {data['distance']:.2f} meters ({data['distance'] / 1000:.2f} km)"
            )
            print(f"   Nodes explored:  {data['nodes_explored']}")
            print(f"   Path length:     {len(data['path'])} nodes")
            
            # Show overlap for alternative paths
            if is_alt and "overlap_with_primary" in data:
                overlap_pct = data["overlap_with_primary"] * 100
                print(f"   Route overlap:   {overlap_pct:.1f}% (different route!)")
            
            if len(data['path']) > self.MAX_PATH_NODES:
                print(f"   [WARNING] Path has many nodes - may be inefficient")

        min_distance = min(data["distance"] for data in results.values())
        optimal_algorithms = [
            algo
            for algo, data in results.items()
            if abs(data["distance"] - min_distance) < 0.01  # Account for floating point
        ]

        print("\n" + "-" * 70)
        print(
            f"[OPTIMAL] Optimal path distance: {min_distance:.2f} meters ({min_distance / 1000:.2f} km)"
        )

        if len(optimal_algorithms) > 1:
            print(f"[WARNING] Multiple optimal paths found!")
            print(f"   Algorithms with optimal path: {', '.join(optimal_algorithms)}")
        else:
            print(f"   Found by: {optimal_algorithms[0]}")

        print("\n" + "-" * 70)
        print("EFFICIENCY COMPARISON:")
        print("-" * 70)

        for algo_name, data in results.items():
            efficiency = "[OPTIMAL]" if algo_name in optimal_algorithms else "[SUB-OPT]"
            print(
                f"{algo_name:8} - {efficiency:15} | Explored: {data['nodes_explored']:6} nodes"
            )

        print("=" * 70)

        return {
            "results": results,
            "optimal_algorithms": optimal_algorithms,
            "optimal_distance": min_distance,
            "start_node": start_node,
            "goal_node": goal_node,
        }

    def _is_latin_script(self, text: str) -> bool:
        """
        Check if text uses Latin characters.
        """
        if not text:
            return False

        # Count Latin/ASCII characters (including common punctuation and numbers)
        latin_count = sum(1 for char in text if ord(char) < 0x0370)  # Before Greek

        # If more than 80% of characters are Latin, consider it readable
        return (latin_count / len(text)) > 0.8

    def get_street_name_at_edge(self, node1: int, node2: int) -> str:
        """Get street name between two nodes."""
        try:
            # Get all edges between the two nodes
            edge_data = self.graph_unprojected.get_edge_data(node1, node2)

            if edge_data is None:
                return "Unnamed Road"

            if isinstance(edge_data, dict):
                for key, data in edge_data.items():
                    if "name" in data:
                        name = data["name"]
                        if isinstance(name, list):
                            return name[0] if name else "Unnamed Road"
                        return str(name)

            return "Unnamed Road"
        except:
            return "Unnamed Road"

    def visualize_route(
        self,
        path: List[int],
        algorithm_name: str = "Route",
        start_name: str = "Start",
        goal_name: str = "Goal",
        distance_km: float = 0,
        explored_nodes: Optional[List[int]] = None,
    ):
        """Display route on an interactive map."""
        try:
            import matplotlib
            import matplotlib.pyplot as plt
            from matplotlib.patches import FancyBboxPatch

            # Use interactive backend
            matplotlib.use("MacOSX")

            # Create the base plot with route
            fig, ax = ox.plot_graph_route(
                self.graph_unprojected,
                path,
                route_linewidth=4,
                node_size=0,
                bgcolor="#f8f9fa",
                edge_color="#dee2e6",
                edge_linewidth=0.5,
                route_color="#90EE90",
                route_alpha=0.8,
                show=False,
                close=False,
                figsize=(16, 12),
            )

            # Get start and end coordinates
            start_node = path[0]
            end_node = path[-1]

            start_y = self.graph_unprojected.nodes[start_node]["y"]
            start_x = self.graph_unprojected.nodes[start_node]["x"]
            end_y = self.graph_unprojected.nodes[end_node]["y"]
            end_x = self.graph_unprojected.nodes[end_node]["x"]

            # Show all the nodes that were checked during search
            if explored_nodes:
                # Filter out nodes that are part of the final path
                path_set = set(path)
                
                # Collect coordinates of explored nodes
                explored_x = []
                explored_y = []
                for node in explored_nodes:
                    if node not in path_set:
                        try:
                            y = self.graph_unprojected.nodes[node]["y"]
                            x = self.graph_unprojected.nodes[node]["x"]
                            explored_x.append(x)
                            explored_y.append(y)
                        except KeyError:
                            continue
                
                # Display explored nodes in red
                if explored_x:
                    ax.scatter(
                        explored_x,
                        explored_y,
                        c="#FF0000",
                        s=30,
                        marker=".",
                        alpha=0.7,
                        zorder=2,
                        label=f"Explored nodes ({len(explored_nodes)} total)",
                    )

            # Mark key points along the route
            waypoint_interval = max(1, len(path) // 8)
            waypoint_coords = []

            for i in range(waypoint_interval, len(path) - 1, waypoint_interval):
                node = path[i]
                y = self.graph_unprojected.nodes[node]["y"]
                x = self.graph_unprojected.nodes[node]["x"]
                waypoint_coords.append((x, y))

                # Add waypoint markers in dark blue
                ax.scatter(
                    x,
                    y,
                    c="#00008B",
                    s=150,
                    marker="o",
                    edgecolors="white",
                    linewidths=2,
                    zorder=4,
                    alpha=0.85,
                )

                # Find the street name for this part of the route
                prev_node = path[i - 1]
                street_name = self.get_street_name_at_edge(prev_node, node)

                # Label waypoints with street names when available
                if street_name != "Unnamed Road":
                    bbox_props_waypoint = dict(
                        boxstyle="round,pad=0.3",
                        facecolor="#E6F2FF",
                        edgecolor="#00008B",
                        linewidth=1.5,
                        alpha=0.85,
                    )
                    ax.annotate(
                        street_name,
                        xy=(x, y),
                        xytext=(10, 10),
                        textcoords="offset points",
                        fontsize=8,
                        color="#00008B",
                        bbox=bbox_props_waypoint,
                        zorder=4,
                        ha="left",
                    )

            # Mark the starting point in yellow
            ax.scatter(
                start_x,
                start_y,
                c="#FFFF00",
                s=500,
                marker="o",
                edgecolors="white",
                linewidths=3,
                zorder=5,
                label="Start",
                alpha=0.95,
            )

            # Mark the destination with a dark green star
            ax.scatter(
                end_x,
                end_y,
                c="#006400",
                s=700,
                marker="*",
                edgecolors="white",
                linewidths=3,
                zorder=5,
                label="Destination",
                alpha=0.95,
            )

            # Add labels for start and end points
            # Starting point label
            bbox_props_start = dict(
                boxstyle="round,pad=0.6",
                facecolor="#FFFF00",
                edgecolor="white",
                linewidth=2.5,
                alpha=0.95,
            )
            ax.annotate(
                f"[START]\n{start_name}",
                xy=(start_x, start_y),
                xytext=(20, 20),
                textcoords="offset points",
                fontsize=11,
                fontweight="bold",
                color="#000000",
                bbox=bbox_props_start,
                zorder=6,
                ha="left",
            )

            # Destination label
            bbox_props_end = dict(
                boxstyle="round,pad=0.6",
                facecolor="#006400",
                edgecolor="white",
                linewidth=2.5,
                alpha=0.95,
            )
            ax.annotate(
                f"[DESTINATION]\n{goal_name}",
                xy=(end_x, end_y),
                xytext=(20, -20),
                textcoords="offset points",
                fontsize=11,
                fontweight="bold",
                color="white",
                bbox=bbox_props_end,
                zorder=6,
                ha="left",
                va="top",
            )

            # Set up the map title
            title = f"{algorithm_name} Route Visualization"
            if distance_km > 0:
                title += f" - Distance: {distance_km:.2f} km"

            ax.set_title(title, fontsize=18, fontweight="bold", pad=25, color="#212529")

            # Create the map legend
            from matplotlib.lines import Line2D

            legend_elements = [
                Line2D(
                    [0],
                    [0],
                    marker="o",
                    color="w",
                    markerfacecolor="#FFFF00",
                    markersize=12,
                    label="Start",
                    markeredgecolor="white",
                    markeredgewidth=2,
                ),
                Line2D(
                    [0],
                    [0],
                    marker="*",
                    color="w",
                    markerfacecolor="#006400",
                    markersize=14,
                    label="Destination",
                    markeredgecolor="white",
                    markeredgewidth=2,
                ),
                Line2D([0], [0], color="#90EE90", linewidth=3, label="Route Path"),
                Line2D(
                    [0],
                    [0],
                    marker=".",
                    color="w",
                    markerfacecolor="#FF0000",
                    markersize=8,
                    label="Explored Nodes",
                    markeredgecolor="#FF0000",
                    markeredgewidth=0.5,
                ),
                Line2D(
                    [0],
                    [0],
                    marker="o",
                    color="w",
                    markerfacecolor="#00008B",
                    markersize=8,
                    label="Waypoints",
                    markeredgecolor="white",
                    markeredgewidth=1.5,
                ),
            ]

            legend = ax.legend(
                handles=legend_elements,
                loc="upper right",
                frameon=True,
                fancybox=True,
                shadow=True,
                fontsize=10,
                framealpha=0.95,
            )
            legend.get_frame().set_facecolor("white")
            legend.get_frame().set_edgecolor("#dee2e6")

            # Display route information
            info_text = f"Route: {start_name} → {goal_name}\n"
            info_text += f"Algorithm: {algorithm_name}\n"
            info_text += f"Path nodes: {len(path)}"
            if explored_nodes:
                info_text += f"\nExplored nodes: {len(explored_nodes)}"
            if distance_km > 0:
                info_text += f"\nDistance: {distance_km:.2f} km"

            # Place info box in corner
            props = dict(
                boxstyle="round,pad=0.8",
                facecolor="white",
                alpha=0.95,
                edgecolor="#dee2e6",
                linewidth=2.5,
            )
            ax.text(
                0.02,
                0.02,
                info_text,
                transform=ax.transAxes,
                fontsize=10,
                verticalalignment="bottom",
                bbox=props,
                family="monospace",
            )

            # Show interactive controls guide
            controls_text = "MAP CONTROLS:\n"
            controls_text += "• Zoom: Scroll wheel or toolbar\n"
            controls_text += "• Pan: Click & drag\n"
            controls_text += "• Home: Reset view (toolbar)\n"
            controls_text += "• Save: Export image (toolbar)"

            controls_props = dict(
                boxstyle="round,pad=0.6",
                facecolor="#e3f2fd",
                alpha=0.9,
                edgecolor="#90EE90",
                linewidth=2,
            )
            ax.text(
                0.02,
                0.98,
                controls_text,
                transform=ax.transAxes,
                fontsize=9,
                verticalalignment="top",
                bbox=controls_props)
            # Add grid for easier navigation
            ax.grid(True, alpha=0.2, linestyle="--", linewidth=0.5)
            
            # Smart zoom: ensure entire route is visible with padding
            # Get all route coordinates including start and end
            route_lats = [self.graph_unprojected.nodes[node]["y"] for node in path]
            route_lons = [self.graph_unprojected.nodes[node]["x"] for node in path]
            
            # Calculate bounds
            min_lat, max_lat = min(route_lats), max(route_lats)
            min_lon, max_lon = min(route_lons), max(route_lons)
            
            # Add 25% padding on each side
            lat_range = max_lat - min_lat
            lon_range = max_lon - min_lon
            
            # Ensure minimum range for very short routes
            lat_range = max(lat_range, 0.01)
            lon_range = max(lon_range, 0.01)
            
            padding = 0.25
            lat_margin = lat_range * padding
            lon_margin = lon_range * padding
            
            # Set bounds to show full route with padding
            ax.set_ylim(min_lat - lat_margin, max_lat + lat_margin)
            ax.set_xlim(min_lon - lon_margin, max_lon + lon_margin)

            # Optimize layout
            plt.tight_layout()

            # Turn on interactive mode
            plt.ion()

            # Display the map
            print("\nInteractive map opened!")
            print("   Use your mouse to zoom and pan.")
            print("   Use toolbar buttons for more controls.")
            print("   Close window when done.\n")

            plt.show(block=True)

        except Exception as e:
            print(f"Error visualizing route: {e}")
            import traceback

            traceback.print_exc()

    def visualize_with_algorithm_selection(
        self,
        result: Dict,
        start_location: str,
        goal_location: str,
    ):
        """Let user choose which algorithm to visualize."""
        optimal_algorithms = result.get("optimal_algorithms", [])
        available_algorithms = result.get("results", {})

        if not available_algorithms:
            print("Error: No algorithms available for visualization.")
            return

        # Show all available algorithms (BFS, UCS, A*)
        print("\n" + "=" * 70)
        print("[ALGORITHM SELECTION] Choose algorithm to visualize:")
        print("=" * 70)

        # Create ordered list of all algorithms
        all_algorithms = ["BFS", "UCS", "A*"]
        available_choices = [algo for algo in all_algorithms if algo in available_algorithms]

        for i, algo in enumerate(available_choices, 1):
            data = available_algorithms[algo]
            distance_km = data["distance"] / 1000
            nodes_explored = data["nodes_explored"]
            is_optimal = "[OPTIMAL]" if algo in optimal_algorithms else "[SUB-OPT]"
            print(f"\n{i}. {algo} {is_optimal}")
            print(f"   Distance: {distance_km:.2f} km")
            print(f"   Nodes explored: {nodes_explored}")

        print("\n0. Cancel")

        while True:
            try:
                choice = input(
                    "\n[INPUT] Select algorithm to visualize (0-{}): ".format(
                        len(available_choices)
                    )
                ).strip()
                choice_idx = int(choice)

                if choice_idx == 0:
                    print("[CANCELLED] Visualization cancelled.")
                    return

                if 1 <= choice_idx <= len(available_choices):
                    selected_algo = available_choices[choice_idx - 1]
                    break
                else:
                    print(
                        f"[ERROR] Please enter a number between 0 and {len(available_choices)}"
                    )
            except ValueError:
                print("[ERROR] Invalid input. Please enter a number.")

        path = available_algorithms[selected_algo]["path"]
        distance_km = available_algorithms[selected_algo]["distance"] / 1000
        explored_nodes = available_algorithms[selected_algo].get("explored_nodes", [])

        print(f"\n[VISUALIZATION] Visualizing {selected_algo} path...")
        self.visualize_route(
            path,
            selected_algo,
            start_location,
            goal_location,
            distance_km,
            explored_nodes,
        )


def main():
    """
    Main program entry point.
    """
    print("\n" + "=" * 70)
    print(" " * 15 + "INTELLIGENT ROUTE FINDER")
    print(" " * 20 + "Addis Ababa, Ethiopia")
    print("=" * 70)

    try:
        system = RouteSearchSystem("Addis Ababa, Ethiopia")

        # Offer to show available locations
        print(
            "\n[LOCATIONS] Would you like to see available locations from the map? (y/n): ",
            end="",
        )
        show_locations = input().strip().lower()

        if show_locations == "y":
            system.display_available_locations()

        while True:
            # Get location input from user
            print(
                "\n[INPUT] Enter locations (you can use addresses or landmark names):"
            )
            if show_locations != "y":
                print("   Examples: 'Meskel Square', 'Bole Airport', 'Merkato'")
            print()

            start_location = input("[START] Starting location: ").strip()
            if not start_location:
                print("[ERROR] Starting location cannot be empty.")
                continue
            
            # Additional validation
            if len(start_location) > RouteSearchSystem.MAX_INPUT_LENGTH:
                print(f"[ERROR] Location name too long (max {RouteSearchSystem.MAX_INPUT_LENGTH} chars)")
                continue

            goal_location = input("[DESTINATION] Destination: ").strip()
            if not goal_location:
                print("[ERROR] Destination cannot be empty.")
                continue
            
            # Additional validation
            if len(goal_location) > RouteSearchSystem.MAX_INPUT_LENGTH:
                print(f"[ERROR] Location name too long (max {RouteSearchSystem.MAX_INPUT_LENGTH} chars)")
                continue

            result = system.search_route(start_location, goal_location)

            # Handle any errors
            if "error" in result:
                pass  # Move on to next search
            else:
                # Offer to show the map
                print("\n" + "=" * 70)
                visualize = (
                    input(
                        "\n[VISUALIZATION] Would you like to visualize the route? (y/n): "
                    )
                    .strip()
                    .lower()
                )

                if visualize == "y":
                    system.visualize_with_algorithm_selection(
                        result,
                        start_location,
                        goal_location,
                    )

                print("\n[SUCCESS] Route search completed!")

            print("\n" + "=" * 70)
            again = (
                input("\n[REPEAT] Would you like to search for another route? (y/n): ")
                .strip()
                .lower()
            )
            if again != "y":
                print("\n[EXIT] Thanks for using the Intelligent Route Finder!")
                break

    except KeyboardInterrupt:
        print("\n\n[WARNING] Operation cancelled by user.")
    except Exception as e:
        print(f"\n[ERROR] An error occurred: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()
    
