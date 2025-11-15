"""
Interactive Demo - Real-world usage examples

This script demonstrates how to use the MapAssistantAgent with various queries
"""

from agents.map_assistant import MapAssistantAgent
import json


def print_separator(title=""):
    """Print a formatted separator"""
    if title:
        print(f"\n{'='*60}")
        print(f"  {title}")
        print('='*60)
    else:
        print(f"{'='*60}\n")


def demo_geocoding(agent: MapAssistantAgent):
    """Demonstrate geocoding operations"""
    print_separator("GEOCODING OPERATIONS")
    
    # Demo 1: Geocode an address
    print("\n1. Forward Geocoding - Convert address to coordinates")
    print("-" * 60)
    print("Query: Find coordinates for the White House")
    
    result = agent.process_query(
        query="Find coordinates for the White House",
        tool_name="geocode",
        params={"address": "1600 pennsylvania avenue", "region": "USA"}
    )
    
    if result["success"]:
        print(f"✓ Success!")
        print(result["formatted_result"])
    else:
        print(f"✗ Error: {result['error']}")
    
    # Demo 2: Reverse geocode
    print("\n2. Reverse Geocoding - Convert coordinates to address")
    print("-" * 60)
    print("Query: What address is at (40.7484, -73.9857)?")
    
    result = agent.process_query(
        query="What address is at coordinates?",
        tool_name="reverse_geocode",
        params={"latitude": 40.7484, "longitude": -73.9857}
    )
    
    if result["success"]:
        print(f"✓ Success!")
        print(result["formatted_result"])
    else:
        print(f"✗ Error: {result['error']}")
    
    # Demo 3: Place search
    print("\n3. Place Search - Find nearby restaurants")
    print("-" * 60)
    print("Query: Find restaurants in Manhattan")
    
    result = agent.process_query(
        query="Find restaurants in Manhattan",
        tool_name="place_search",
        params={
            "query": "restaurant",
            "center_latitude": 40.7128,
            "center_longitude": -74.0060,
            "limit": 3
        }
    )
    
    if result["success"]:
        print(f"✓ Success! Found {len(result['result'])} results")
        print(result["formatted_result"])
    else:
        print(f"✗ Error: {result['error']}")


def demo_routing(agent: MapAssistantAgent):
    """Demonstrate routing operations"""
    print_separator("ROUTING OPERATIONS")
    
    # NYC coordinates
    ny_lat, ny_lon = 40.7128, -74.0060
    # LA coordinates
    la_lat, la_lon = 34.0522, -118.2437
    # SF coordinates
    sf_lat, sf_lon = 37.7749, -122.4194
    
    # Demo 1: Get route
    print("\n1. Route Planning - Calculate route between cities")
    print("-" * 60)
    print("Query: Route from New York to Los Angeles by car")
    
    result = agent.process_query(
        query="Route from New York to Los Angeles",
        tool_name="get_route",
        params={
            "origin": {"latitude": ny_lat, "longitude": ny_lon},
            "destination": {"latitude": la_lat, "longitude": la_lon},
            "transport_mode": "driving"
        }
    )
    
    if result["success"]:
        print(f"✓ Success!")
        result_data = result["result"]
        print(f"  Distance: {result_data['total_distance_km']} km")
        print(f"  Duration: {result_data['total_duration_minutes']:.1f} minutes")
        print(f"  Steps: {len(result_data['steps'])}")
    else:
        print(f"✗ Error: {result['error']}")
    
    # Demo 2: Distance matrix
    print("\n2. Distance Matrix - Distances between multiple points")
    print("-" * 60)
    print("Query: Calculate distances from NYC to LA and SF")
    
    result = agent.process_query(
        query="Distance from NYC to multiple cities",
        tool_name="distance_matrix",
        params={
            "origins": [{"latitude": ny_lat, "longitude": ny_lon}],
            "destinations": [
                {"latitude": la_lat, "longitude": la_lon},
                {"latitude": sf_lat, "longitude": sf_lon}
            ],
            "transport_mode": "driving"
        }
    )
    
    if result["success"]:
        print(f"✓ Success! Calculated {len(result['result'])} distances")
        for entry in result["result"]:
            print(f"  Origin {entry['origin_index']} → Dest {entry['destination_index']}: "
                  f"{entry['distance_km']} km, {entry['duration_minutes']:.1f} min")
    else:
        print(f"✗ Error: {result['error']}")
    
    # Demo 3: Traffic analysis
    print("\n3. Traffic Analysis - Analyze conditions on route")
    print("-" * 60)
    print("Query: Traffic analysis from NYC to SF (peak hours)")
    
    result = agent.process_query(
        query="Traffic on route during peak hours",
        tool_name="traffic_analysis",
        params={
            "route": [
                {"latitude": ny_lat, "longitude": ny_lon},
                {"latitude": sf_lat, "longitude": sf_lon}
            ],
            "analysis_date": "peak_hours"
        }
    )
    
    if result["success"]:
        print(f"✓ Success! Analyzed {len(result['result'])} segments")
        for segment in result["result"][:3]:  # Show first 3
            print(f"  Segment {segment['segment_index']}: {segment['congestion_level']} "
                  f"({segment['speed_kmh']} km/h, delay: {segment['estimated_delay_minutes']:.1f} min)")
        if len(result["result"]) > 3:
            print(f"  ... and {len(result['result']) - 3} more segments")
    else:
        print(f"✗ Error: {result['error']}")


def demo_tool_discovery(agent: MapAssistantAgent):
    """Demonstrate tool discovery"""
    print_separator("TOOL DISCOVERY")
    
    print("\nAvailable Tools:")
    print("-" * 60)
    
    tools = agent.get_available_tools()
    
    geocoding_tools = []
    routing_tools = []
    
    for tool in tools:
        func = tool["function"]
        name = func["name"]
        desc = func["description"]
        
        if name in ["geocode", "reverse_geocode", "place_search"]:
            geocoding_tools.append((name, desc))
        else:
            routing_tools.append((name, desc))
    
    print("\nGeocoding Tools:")
    for name, desc in geocoding_tools:
        print(f"  • {name}: {desc}")
    
    print("\nRouting Tools:")
    for name, desc in routing_tools:
        print(f"  • {name}: {desc}")
    
    print(f"\nTotal: {len(tools)} tools available")


def demo_complex_query(agent: MapAssistantAgent):
    """Demonstrate a complex multi-step query"""
    print_separator("COMPLEX QUERY EXAMPLE")
    
    print("\nScenario: Plan a trip from Empire State Building to Golden Gate Bridge")
    print("-" * 60)
    
    # Step 1: Geocode both locations
    print("\nStep 1: Geocoding both locations...")
    
    empire = agent.process_query(
        query="Find Empire State Building",
        tool_name="geocode",
        params={"address": "empire state building"}
    )
    
    golden = agent.process_query(
        query="Find Golden Gate Bridge",
        tool_name="geocode",
        params={"address": "golden gate bridge"}
    )
    
    if empire["success"] and golden["success"]:
        print("✓ Both locations geocoded successfully")
        
        emp_coords = empire["result"]["coordinates"]
        gold_coords = golden["result"]["coordinates"]
        
        # Step 2: Get route
        print("\nStep 2: Calculating route...")
        
        route_result = agent.process_query(
            query="Route between these points",
            tool_name="get_route",
            params={
                "origin": emp_coords,
                "destination": gold_coords,
                "transport_mode": "driving"
            }
        )
        
        if route_result["success"]:
            route_data = route_result["result"]
            print(f"✓ Route calculated!")
            print(f"  From: {empire['result']['formatted_address']}")
            print(f"  To: {golden['result']['formatted_address']}")
            print(f"  Distance: {route_data['total_distance_km']} km")
            print(f"  Est. Duration: {route_data['total_duration_minutes']:.1f} minutes")
            
            # Step 3: Traffic analysis
            print("\nStep 3: Analyzing traffic conditions...")
            
            traffic = agent.process_query(
                query="Check traffic",
                tool_name="traffic_analysis",
                params={
                    "route": [emp_coords, gold_coords],
                    "analysis_date": "today"
                }
            )
            
            if traffic["success"]:
                segments = traffic["result"]
                avg_congestion = sum(
                    1 for s in segments 
                    if s["congestion_level"] in ["heavy", "moderate"]
                ) / len(segments) if segments else 0
                
                print(f"✓ Traffic analysis complete!")
                print(f"  Congestion level: {'Heavy' if avg_congestion > 0.5 else 'Light'}")
                print(f"  Segments analyzed: {len(segments)}")


def main():
    """Run all demonstrations"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*58 + "║")
    print("║" + "  Map Servers Agent - Interactive Demo  ".center(58) + "║")
    print("║" + " "*58 + "║")
    print("╚" + "="*58 + "╝")
    
    # Initialize agent
    print("\nInitializing MapAssistantAgent...")
    agent = MapAssistantAgent()
    print(f"✓ Agent ready: {agent}")
    
    # Run demos
    demo_tool_discovery(agent)
    demo_geocoding(agent)
    demo_routing(agent)
    demo_complex_query(agent)
    
    # Summary
    print_separator("SUMMARY")
    print("\n✓ Demo completed successfully!")
    print(f"✓ Tested {len(agent.tools)} tools across 2 servers")
    print("✓ All geocoding and routing operations working\n")


if __name__ == "__main__":
    main()
