# Intelligent Route Finder

An advanced pathfinding system for real-world street networks using OpenStreetMap data. Find optimal routes in Addis Ababa, Ethiopia with multiple search algorithms and alternative path detection.

## Features

✨ **Multiple Search Algorithms**
- **BFS** (Breadth-First Search) - Finds paths with fewest turns
- **UCS** (Uniform Cost Search) - Guaranteed optimal distance
- **A*** (A-Star) - Efficient optimal pathfinding with heuristic

🛣️ **Alternative Path Detection**
- Automatically finds up to 2 different optimal routes
- Shows route overlap percentage
- Helps avoid traffic or find scenic alternatives

🚧 **Traffic & Blockage Handling**
- Block road segments to simulate traffic
- Automatically switch to alternative routes
- Re-calculate paths avoiding blocked roads

📊 **Smart Constraints**
- Distance validation (100m - 50km)
- Input sanitization and security
- Path quality warnings
- Node exploration limits

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Dependencies

Install required packages:

```bash
pip install osmnx networkx matplotlib geopy
```

Or use the requirements file:

```bash
pip install -r requirements.txt
```

### Quick Start

1. Clone or download the project
2. Install dependencies
3. Run the program:

```bash
python route_search_osm.py
```

## Usage

### Basic Route Search

1. **Start the program**
   ```bash
   python route_search_osm.py
   ```

2. **View available locations** (optional)
   - Enter `y` when prompted
   - See list of common landmarks in Addis Ababa

3. **Enter locations**
   ```
   Starting location: Meskel Square
   Destination: Bole Airport
   ```

4. **View results**
   - See distance, nodes explored, and path length for each algorithm
   - Compare BFS, UCS, and A* performance
   - View alternative routes if available

5. **Visualize route** (optional)
   - Choose which algorithm to visualize
   - Interactive map with zoom and pan
   - Color-coded routes and waypoints

### Example Session

```
Starting location: Meskel Square
Destination: Bole Airport

RESULTS:
BFS:
   Distance: 8245.32 meters (8.25 km)
   Nodes explored: 12453
   Path length: 87 nodes

UCS:
   Distance: 7156.89 meters (7.16 km)  
   Nodes explored: 18234
   Path length: 112 nodes

A*:
   Distance: 7156.89 meters (7.16 km)
   Nodes explored: 4521
   Path length: 112 nodes

A* (Alternative) [ALTERNATIVE]:
   Distance: 7189.45 meters (7.19 km)
   Nodes explored: 4521
   Path length: 118 nodes
   Route overlap: 32.5% (different route!)

OPTIMAL: 7156.89 meters (7.16 km)
Found by: UCS, A*
```

## Color Scheme

The visualization uses the following colors:

- 🟢 **Light Green** - Route path
- 🟡 **Yellow** - Starting point  
- 🟢 **Dark Green** - Destination
- 🔴 **Red** - Explored nodes
- 🔵 **Dark Blue** - Waypoints

## Constraints & Validation

The system enforces these constraints for robustness:

| Constraint | Limit | Purpose |
|------------|-------|---------|
| Max Distance | 50 km | Prevent excessive searches |
| Min Distance | 100 m | Avoid meaningless routes |
| Max Input Length | 200 chars | Security & validation |
| Max Path Nodes | 500 | Detect inefficient routes |
| Max Explored Nodes | 100,000 | Prevent memory overflow |

## Alternative Paths

When multiple optimal routes exist:

- **Detection**: Finds paths within 1% of optimal distance
- **Differentiation**: Routes must share <70% of roads
- **Display**: Labeled as "Primary" and "Alternative"
- **Comparison**: Shows overlap percentage

**Use Cases:**
- Avoid construction zones
- Find scenic routes
- Backup for traffic
- Compare route options

## Traffic Handling

### Blocking Roads

```python
# In code:
system.block_road(node1, node2)  # Block segment
system.unblock_road(node1, node2)  # Restore segment
system.unblock_all_roads()  # Clear all blocks
```

### Automatic Switching

When a road is blocked:
1. System checks for alternative route
2. Automatically switches if available
3. Otherwise, recalculates new path
4. Displays updated route

## Algorithms Explained

### BFS (Breadth-First Search)
- **Strategy**: Explore layer by layer
- **Optimal**: Fewest turns (not distance)
- **Speed**: Fast
- **Use**: Quick rough estimate

### UCS (Uniform Cost Search)  
- **Strategy**: Always expand cheapest path
- **Optimal**: Yes (shortest distance)
- **Speed**: Slower (explores many nodes)
- **Use**: Baseline comparison

### A* (A-Star)
- **Strategy**: Use heuristic to guide search
- **Optimal**: Yes (shortest distance)
- **Speed**: Fastest optimal algorithm
- **Use**: Best for real-time routing

## Troubleshooting

### "Location not found"
- Use exact names from location list
- Add "Addis Ababa" to query
- Try nearby landmarks
- Check spelling

### "Locations too far apart"
- Maximum distance is 50km
- Choose closer locations
- Break journey into segments

### "No path found"
- Locations may be disconnected
- Try different nearby points
- Check if locations are accessible by road

### Slow performance
- Reduce search distance
- Use A* instead of UCS
- Close other applications
- Check internet connection

## Project Structure

```
route_search_osm.py    # Main program
requirements.txt       # Dependencies
README.md             # This file
```

## Credits

**Group Members:** Yonada G/medhen, Zelalem Fisseha  
**Date:** 2025-11-28  
**Data Source:** OpenStreetMap  
**Location:** Addis Ababa, Ethiopia

## License

This project uses OpenStreetMap data, which is © OpenStreetMap contributors and available under the Open Database License (ODbL).

## Support

For issues or questions:
1. Check troubleshooting section
2. Verify all dependencies installed
3. Ensure Python 3.8+ is used
4. Check internet connection for map data

---

**Enjoy finding optimal routes! 🗺️**
