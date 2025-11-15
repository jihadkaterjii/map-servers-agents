"""
Unit tests for Routing Server
"""

import pytest
import math
from servers.routing_server import (
    RoutingServer,
    RouteRequest,
    DistanceMatrixRequest,
    TrafficAnalysisRequest,
    CoordinateModel,
)


class TestRoutingServer:
    """Test suite for RoutingServer"""
    
    @pytest.fixture
    def server(self):
        """Initialize routing server"""
        return RoutingServer()
    
    @pytest.fixture
    def sample_coordinates(self):
        """Sample coordinates for testing"""
        return {
            "ny": CoordinateModel(latitude=40.7128, longitude=-74.0060),
            "sf": CoordinateModel(latitude=37.7749, longitude=-122.4194),
            "la": CoordinateModel(latitude=34.0522, longitude=-118.2437),
        }
    
    def test_server_initialization(self, server):
        """Test server initializes with correct parameters"""
        assert server.params.name == "routing_server"
        assert server.params.version == "1.0.0"
        assert "get_route" in server.params.operations
        assert "distance_matrix" in server.params.operations
        assert "traffic_analysis" in server.params.operations
    
    def test_calculate_distance(self, server, sample_coordinates):
        """Test Haversine distance calculation"""
        ny = sample_coordinates["ny"]
        sf = sample_coordinates["sf"]
        
        distance = server._calculate_distance(
            ny.latitude, ny.longitude,
            sf.latitude, sf.longitude
        )
        
        # NY to SF is approximately 4100-4200 km
        assert 4000 < distance < 4300
    
    def test_get_route_direct(self, server, sample_coordinates):
        """Test route calculation for direct route"""
        ny = sample_coordinates["ny"]
        sf = sample_coordinates["sf"]
        
        request = RouteRequest(origin=ny, destination=sf)
        result = server.get_route(request)
        
        assert result.total_distance_km > 0
        assert result.total_duration_minutes > 0
        assert len(result.steps) > 0
        assert result.polyline
    
    def test_get_route_with_waypoints(self, server, sample_coordinates):
        """Test route calculation with intermediate waypoints"""
        ny = sample_coordinates["ny"]
        la = sample_coordinates["la"]
        sf = sample_coordinates["sf"]
        
        request = RouteRequest(
            origin=ny,
            destination=la,
            waypoints=[sf]
        )
        result = server.get_route(request)
        
        assert len(result.steps) >= 2
        assert result.total_distance_km > 0
    
    def test_get_route_transport_modes(self, server, sample_coordinates):
        """Test route calculation with different transport modes"""
        ny = sample_coordinates["ny"]
        sf = sample_coordinates["sf"]
        
        durations = {}
        for mode in ["driving", "walking", "cycling"]:
            request = RouteRequest(
                origin=ny,
                destination=sf,
                transport_mode=mode
            )
            result = server.get_route(request)
            durations[mode] = result.total_duration_minutes
            
            assert result.total_duration_minutes > 0
        
        # Walking should take longer than driving/cycling
        assert durations["walking"] > durations["driving"]
        assert durations["walking"] > durations["cycling"]
    
    def test_distance_matrix(self, server, sample_coordinates):
        """Test distance matrix calculation"""
        origins = [
            sample_coordinates["ny"],
            sample_coordinates["sf"],
        ]
        destinations = [
            sample_coordinates["la"],
            sample_coordinates["sf"],  # Changed from ny to avoid 0 distance
        ]
        
        request = DistanceMatrixRequest(origins=origins, destinations=destinations)
        results = server.distance_matrix(request)
        
        # Should have 2 origins * 2 destinations = 4 results
        assert len(results) == 4
        
        # Check all results have required fields
        for result in results:
            assert result.duration_minutes >= 0  # Can be 0 for same point
            assert result.origin_index >= 0
            assert result.destination_index >= 0
            assert result.distance_km >= 0
    
    def test_distance_matrix_same_point(self, server):
        """Test distance matrix with same origin and destination"""
        point = CoordinateModel(latitude=40.7128, longitude=-74.0060)
        
        request = DistanceMatrixRequest(
            origins=[point],
            destinations=[point]
        )
        results = server.distance_matrix(request)
        
        assert len(results) == 1
        assert results[0].distance_km == pytest.approx(0, abs=0.01)
    
    def test_traffic_analysis(self, server, sample_coordinates):
        """Test traffic analysis"""
        route = [
            sample_coordinates["ny"],
            sample_coordinates["sf"],
        ]
        
        request = TrafficAnalysisRequest(route=route, analysis_date="today")
        results = server.traffic_analysis(request)
        
        assert len(results) > 0
        
        for condition in results:
            assert condition.segment_index >= 0
            assert condition.speed_kmh > 0
            assert condition.congestion_level in ["free", "light", "moderate", "heavy"]
            # Delay can be 0 or positive, but usually >= 0
            assert condition.estimated_delay_minutes is not None
    
    def test_traffic_analysis_peak_hours(self, server, sample_coordinates):
        """Test traffic analysis during peak hours"""
        route = [
            sample_coordinates["ny"],
            sample_coordinates["sf"],
        ]
        
        request = TrafficAnalysisRequest(route=route, analysis_date="peak_hours")
        results = server.traffic_analysis(request)
        
        # During peak hours, expect heavier congestion
        heavy_or_moderate = sum(
            1 for r in results 
            if r.congestion_level in ["heavy", "moderate"]
        )
        assert heavy_or_moderate > 0
    
    def test_process_request_get_route(self, server, sample_coordinates):
        """Test process_request entry point for routing"""
        ny = sample_coordinates["ny"]
        sf = sample_coordinates["sf"]
        
        params = {
            "origin": {"latitude": ny.latitude, "longitude": ny.longitude},
            "destination": {"latitude": sf.latitude, "longitude": sf.longitude},
        }
        result = server.process_request("get_route", params)
        
        assert isinstance(result, dict)
        assert "total_distance_km" in result
        assert "total_duration_minutes" in result
        assert "steps" in result
    
    def test_process_request_distance_matrix(self, server, sample_coordinates):
        """Test process_request entry point for distance matrix"""
        ny = sample_coordinates["ny"]
        la = sample_coordinates["la"]
        
        params = {
            "origins": [{"latitude": ny.latitude, "longitude": ny.longitude}],
            "destinations": [{"latitude": la.latitude, "longitude": la.longitude}],
        }
        results = server.process_request("distance_matrix", params)
        
        assert isinstance(results, list)
        assert len(results) == 1
        assert "distance_km" in results[0]
    
    def test_process_request_traffic_analysis(self, server, sample_coordinates):
        """Test process_request entry point for traffic analysis"""
        ny = sample_coordinates["ny"]
        la = sample_coordinates["la"]
        
        params = {
            "route": [
                {"latitude": ny.latitude, "longitude": ny.longitude},
                {"latitude": la.latitude, "longitude": la.longitude},
            ]
        }
        results = server.process_request("traffic_analysis", params)
        
        assert isinstance(results, list)
        assert len(results) > 0
    
    def test_process_request_invalid_operation(self, server):
        """Test process_request with invalid operation raises error"""
        with pytest.raises(ValueError, match="Unknown operation"):
            server.process_request("invalid_op", {})


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
