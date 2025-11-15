"""
Script Examples - Programmatic usage of map servers

These examples show how to integrate the MapAssistantAgent into your own applications
"""

from agents.map_assistant import MapAssistantAgent
from servers.geocoding_server import CoordinateModel
import json


def example_1_simple_geocoding():
    """Example 1: Simple geocoding to find coordinates"""
    print("\n" + "="*60)
    print("Example 1: Simple Geocoding")
    print("="*60)
    
    agent = MapAssistantAgent()
    
    # Geocode an address
    result = agent.execute_tool("geocode", {
        "address": "Statue of Liberty, New York"
    })
    
    print(f"Address: {result['formatted_address']}")
    print(f"Coordinates: ({result['coordinates']['latitude']:.4f}, "
          f"{result['coordinates']['longitude']:.4f})")
    print(f"Confidence: {result['confidence']*100:.0f}%")


def example_2_place_discovery():
    """Example 2: Discover nearby places"""
    print("\n" + "="*60)
    print("Example 2: Place Discovery")
    print("="*60)
    
    agent = MapAssistantAgent()
    
    # Search for hotels near Times Square
    results = agent.execute_tool("place_search", {
        "query": "hotel",
        "center_latitude": 40.7580,
        "center_longitude": -73.9855,
        "radius_km": 2,
        "limit": 5
    })
    
    print(f"Found {len(results)} hotels:")
    for place in results:
        rating = f"({place['rating']} stars)" if place.get('rating') else "(No rating)"
        print(f"  • {place['name']} {rating}")
        print(f"    Address: {place['address']}")
        if place.get('phone'):
            print(f"    Phone: {place['phone']}")


def example_3_trip_planning():
    """Example 3: Plan a trip with route and distance calculation"""
    print("\n" + "="*60)
    print("Example 3: Trip Planning (NYC to LA)")
    print("="*60)
    
    agent = MapAssistantAgent()
    
    # Define locations
    ny_origin = {"latitude": 40.7128, "longitude": -74.0060}
    la_dest = {"latitude": 34.0522, "longitude": -118.2437}
    
    # Get route
    route = agent.execute_tool("get_route", {
        "origin": ny_origin,
        "destination": la_dest,
        "transport_mode": "driving"
    })
    
    print(f"Total Distance: {route['total_distance_km']} km")
    print(f"Estimated Time: {route['total_duration_minutes']:.0f} minutes")
    print(f"Route Steps: {len(route['steps'])}")
    
    # Get traffic analysis
    traffic = agent.execute_tool("traffic_analysis", {
        "route": [ny_origin, la_dest],
        "analysis_date": "today"
    })
    
    heavy_congestion = sum(1 for t in traffic if t['congestion_level'] == 'heavy')
    print(f"Heavy Congestion Segments: {heavy_congestion}")


def example_4_multi_destination_matrix():
    """Example 4: Distance matrix for multiple destinations"""
    print("\n" + "="*60)
    print("Example 4: Distance Matrix (One-to-Many)")
    print("="*60)
    
    agent = MapAssistantAgent()
    
    # One origin, multiple destinations
    origins = [
        {"latitude": 40.7128, "longitude": -74.0060}  # NYC
    ]
    
    destinations = [
        {"latitude": 34.0522, "longitude": -118.2437},  # LA
        {"latitude": 37.7749, "longitude": -122.4194},  # SF
        {"latitude": 41.8781, "longitude": -87.6298},   # Chicago
    ]
    
    cities = ["Los Angeles", "San Francisco", "Chicago"]
    
    matrix = agent.execute_tool("distance_matrix", {
        "origins": origins,
        "destinations": destinations,
        "transport_mode": "driving"
    })
    
    print("\nDistances from New York:")
    print("-" * 40)
    for entry in matrix:
        city = cities[entry["destination_index"]]
        print(f"  {city}: {entry['distance_km']} km ({entry['duration_minutes']:.0f} min)")


def example_5_reverse_geocoding():
    """Example 5: Find what's at specific coordinates"""
    print("\n" + "="*60)
    print("Example 5: Reverse Geocoding - What's at these coordinates?")
    print("="*60)
    
    agent = MapAssistantAgent()
    
    # Coordinates of famous landmarks
    landmarks = [
        (38.8951, -77.0369, "White House"),
        (40.7484, -73.9857, "Empire State Building"),
        (37.8199, -122.4783, "Golden Gate Bridge"),
    ]
    
    for lat, lon, expected in landmarks:
        result = agent.execute_tool("reverse_geocode", {
            "latitude": lat,
            "longitude": lon
        })
        
        print(f"\n{expected}:")
        print(f"  Coordinates: ({lat}, {lon})")
        print(f"  Address: {result['formatted_address']}")
        print(f"  Confidence: {result['confidence']*100:.0f}%")


def example_6_flexible_routing():
    """Example 6: Multi-step routing with waypoints"""
    print("\n" + "="*60)
    print("Example 6: Multi-Stop Route Planning")
    print("="*60)
    
    agent = MapAssistantAgent()
    
    # Route from NYC → Boston → Philadelphia
    start = {"latitude": 40.7128, "longitude": -74.0060}      # NYC
    waypoint = {"latitude": 42.3601, "longitude": -71.0589}   # Boston
    end = {"latitude": 39.9526, "longitude": -75.1652}        # Philadelphia
    
    route = agent.execute_tool("get_route", {
        "origin": start,
        "destination": end,
        "waypoints": [waypoint],
        "transport_mode": "driving"
    })
    
    print(f"Multi-stop Route: NYC → Boston → Philadelphia")
    print(f"Total Distance: {route['total_distance_km']} km")
    print(f"Total Duration: {route['total_duration_minutes']:.0f} minutes")
    print(f"Number of Segments: {len(route['steps'])}")


def example_7_different_transport_modes():
    """Example 7: Compare different transport modes"""
    print("\n" + "="*60)
    print("Example 7: Compare Transport Modes")
    print("="*60)
    
    agent = MapAssistantAgent()
    
    origin = {"latitude": 40.7128, "longitude": -74.0060}      # NYC
    dest = {"latitude": 40.7580, "longitude": -73.9855}        # Times Square (close)
    
    modes = ["walking", "cycling", "driving"]
    
    for mode in modes:
        route = agent.execute_tool("get_route", {
            "origin": origin,
            "destination": dest,
            "transport_mode": mode
        })
        
        print(f"\n{mode.capitalize()}:")
        print(f"  Distance: {route['total_distance_km']} km")
        print(f"  Time: {route['total_duration_minutes']:.1f} minutes")


def example_8_traffic_aware_planning():
    """Example 8: Traffic-aware planning"""
    print("\n" + "="*60)
    print("Example 8: Traffic-Aware Route Planning")
    print("="*60)
    
    agent = MapAssistantAgent()
    
    origin = {"latitude": 40.7128, "longitude": -74.0060}
    dest = {"latitude": 34.0522, "longitude": -118.2437}
    
    # Analyze traffic during normal hours
    print("\nTraffic Analysis - Normal Hours:")
    traffic_normal = agent.execute_tool("traffic_analysis", {
        "route": [origin, dest],
        "analysis_date": "today"
    })
    
    avg_speed_normal = sum(t['speed_kmh'] for t in traffic_normal) / len(traffic_normal)
    print(f"  Average Speed: {avg_speed_normal:.1f} km/h")
    
    # Analyze traffic during peak hours
    print("\nTraffic Analysis - Peak Hours:")
    traffic_peak = agent.execute_tool("traffic_analysis", {
        "route": [origin, dest],
        "analysis_date": "peak_hours"
    })
    
    avg_speed_peak = sum(t['speed_kmh'] for t in traffic_peak) / len(traffic_peak)
    total_delay = sum(t['estimated_delay_minutes'] for t in traffic_peak)
    
    print(f"  Average Speed: {avg_speed_peak:.1f} km/h")
    print(f"  Total Delay: {total_delay:.1f} minutes")
    print(f"  Slowdown: {((avg_speed_normal - avg_speed_peak)/avg_speed_normal)*100:.0f}%")


def run_all_examples():
    """Run all examples"""
    print("\n" + "="*60)
    print("  Map Servers - Programmatic Examples  ".center(60))
    print("="*60)
    
    examples = [
        example_1_simple_geocoding,
        example_2_place_discovery,
        example_3_trip_planning,
        example_4_multi_destination_matrix,
        example_5_reverse_geocoding,
        example_6_flexible_routing,
        example_7_different_transport_modes,
        example_8_traffic_aware_planning,
    ]
    
    for i, example_func in enumerate(examples, 1):
        try:
            example_func()
        except Exception as e:
            print(f"\n✗ Example {i} failed: {e}")
    
    print("\n" + "="*60)
    print("✓ All examples completed!")
    print("="*60 + "\n")


if __name__ == "__main__":
    run_all_examples()
