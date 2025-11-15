"""
Unit tests for Geocoding Server
"""

import pytest
from servers.geocoding_server import (
    GeocodingServer,
    GeocodeRequest,
    ReverseGeocodeRequest,
    PlaceSearchRequest,
    CoordinateModel,
)


class TestGeocodingServer:
    """Test suite for GeocodingServer"""
    
    @pytest.fixture
    def server(self):
        """Initialize geocoding server"""
        return GeocodingServer()
    
    def test_server_initialization(self, server):
        """Test server initializes with correct parameters"""
        assert server.params.name == "geocoding_server"
        assert server.params.version == "1.0.0"
        assert "geocode" in server.params.operations
        assert "reverse_geocode" in server.params.operations
        assert "place_search" in server.params.operations
    
    def test_geocode_known_address(self, server):
        """Test geocoding a known address"""
        request = GeocodeRequest(address="1600 pennsylvania avenue")
        result = server.geocode(request)
        
        assert result.formatted_address
        assert result.coordinates.latitude == pytest.approx(38.8951, abs=0.01)
        assert result.coordinates.longitude == pytest.approx(-77.0369, abs=0.01)
        assert result.confidence > 0.9
    
    def test_geocode_unknown_address(self, server):
        """Test geocoding an unknown address generates a result"""
        request = GeocodeRequest(address="unknown place")
        result = server.geocode(request)
        
        assert result.formatted_address
        assert result.coordinates.latitude
        assert result.coordinates.longitude
        assert -90 <= result.coordinates.latitude <= 90
        assert -180 <= result.coordinates.longitude <= 180
    
    def test_reverse_geocode_known_location(self, server):
        """Test reverse geocoding a known location"""
        request = ReverseGeocodeRequest(latitude=38.8951, longitude=-77.0369)
        result = server.reverse_geocode(request)
        
        assert result.formatted_address
        assert "Washington" in result.formatted_address or "Pennsylvania" in result.formatted_address
    
    def test_reverse_geocode_unknown_location(self, server):
        """Test reverse geocoding an unknown location"""
        request = ReverseGeocodeRequest(latitude=50.0, longitude=-100.0)
        result = server.reverse_geocode(request)
        
        assert result.formatted_address
        assert result.coordinates.latitude == 50.0
        assert result.coordinates.longitude == -100.0
    
    def test_place_search_restaurants(self, server):
        """Test searching for restaurants"""
        request = PlaceSearchRequest(query="restaurant", limit=10)
        results = server.place_search(request)
        
        assert len(results) > 0
        assert all(place.place_type == "restaurant" for place in results)
    
    def test_place_search_hotels(self, server):
        """Test searching for hotels"""
        request = PlaceSearchRequest(query="hotel", limit=5)
        results = server.place_search(request)
        
        assert len(results) > 0
    
    def test_place_search_limit(self, server):
        """Test place search respects limit parameter"""
        request = PlaceSearchRequest(query="restaurant", limit=2)
        results = server.place_search(request)
        
        assert len(results) <= 2
    
    def test_process_request_geocode(self, server):
        """Test process_request entry point for geocoding"""
        params = {"address": "empire state building"}
        result = server.process_request("geocode", params)
        
        assert isinstance(result, dict)
        assert "formatted_address" in result
        assert "coordinates" in result
    
    def test_process_request_reverse_geocode(self, server):
        """Test process_request entry point for reverse geocoding"""
        params = {"latitude": 40.7484, "longitude": -73.9857}
        result = server.process_request("reverse_geocode", params)
        
        assert isinstance(result, dict)
        assert "formatted_address" in result
        assert "coordinates" in result
    
    def test_process_request_place_search(self, server):
        """Test process_request entry point for place search"""
        params = {"query": "museum", "limit": 3}
        results = server.process_request("place_search", params)
        
        assert isinstance(results, list)
        assert len(results) > 0
    
    def test_process_request_invalid_operation(self, server):
        """Test process_request with invalid operation raises error"""
        with pytest.raises(ValueError, match="Unknown operation"):
            server.process_request("invalid_op", {})
    
    def test_coordinates_validation(self):
        """Test coordinate validation"""
        # Valid coordinates
        valid = CoordinateModel(latitude=0, longitude=0)
        assert valid.latitude == 0
        
        # Invalid latitude
        with pytest.raises(ValueError):
            CoordinateModel(latitude=91, longitude=0)
        
        # Invalid longitude
        with pytest.raises(ValueError):
            CoordinateModel(latitude=0, longitude=181)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
