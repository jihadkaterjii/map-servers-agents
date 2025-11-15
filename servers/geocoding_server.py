"""
Geocoding Server - MCP Tool Implementation

Inspired by Google Maps Geocoding API and Mapbox Geocoding API.
Provides forward/reverse geocoding and place search functionality.
"""

from typing import Optional, List, Dict, Any
from dataclasses import dataclass, asdict
from enum import Enum
import math
import random

from pydantic import BaseModel, Field


class GeocodingOperation(str, Enum):
    """Available geocoding operations"""
    GEOCODE = "geocode"
    REVERSE_GEOCODE = "reverse_geocode"
    PLACE_SEARCH = "place_search"


class CoordinateModel(BaseModel):
    """Latitude/Longitude pair"""
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


class AddressModel(BaseModel):
    """Structured address"""
    street: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: str = "USA"


class GeocodeRequest(BaseModel):
    """Request model for forward geocoding"""
    address: str = Field(..., description="Address to geocode")
    region: Optional[str] = Field(default="USA", description="Geographic region")


class ReverseGeocodeRequest(BaseModel):
    """Request model for reverse geocoding"""
    latitude: float = Field(..., ge=-90, le=90, description="Latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude")
    language: Optional[str] = Field(default="en", description="Response language")


class PlaceSearchRequest(BaseModel):
    """Request model for place search"""
    query: str = Field(..., description="Place name or category to search")
    center_latitude: Optional[float] = Field(default=None, description="Search center latitude")
    center_longitude: Optional[float] = Field(default=None, description="Search center longitude")
    radius_km: Optional[float] = Field(default=10, description="Search radius in kilometers")
    limit: Optional[int] = Field(default=5, ge=1, le=50, description="Max results")


class GeocodeResult(BaseModel):
    """Response model for geocoding operations"""
    formatted_address: str
    coordinates: CoordinateModel
    components: AddressModel
    confidence: float = Field(..., ge=0, le=1)
    place_id: str


class PlaceResult(BaseModel):
    """Result for a single place"""
    name: str
    coordinates: CoordinateModel
    address: str
    place_type: str
    rating: Optional[float] = None
    phone: Optional[str] = None


class ServerParams(BaseModel):
    """MCP Server Parameters for Geocoding Server"""
    name: str = "geocoding_server"
    version: str = "1.0.0"
    description: str = "Geocoding and place search server"
    operations: List[str] = [op.value for op in GeocodingOperation]
    endpoints: Dict[str, str] = {
        "geocode": "/geocode",
        "reverse_geocode": "/reverse",
        "place_search": "/places"
    }


class GeocodingServer:
    """
    Geocoding Server - Handles address lookup, reverse geocoding, and place search.
    
    This is a mock implementation. In production, you'd integrate with actual
    geocoding services like Google Maps, Mapbox, or OpenStreetMap.
    """
    
    def __init__(self):
        self.params = ServerParams()
        self._init_mock_data()
    
    def _init_mock_data(self):
        """Initialize mock geographic data"""
        self.mock_addresses = {
            "1600 pennsylvania avenue": {
                "formatted": "1600 Pennsylvania Avenue NW, Washington, DC 20500, USA",
                "lat": 38.8951,
                "lon": -77.0369,
                "components": AddressModel(
                    street="1600 Pennsylvania Avenue NW",
                    city="Washington",
                    state="DC",
                    postal_code="20500",
                    country="USA"
                )
            },
            "empire state building": {
                "formatted": "Empire State Building, 350 5th Avenue, New York, NY 10118, USA",
                "lat": 40.7484,
                "lon": -73.9857,
                "components": AddressModel(
                    street="350 5th Avenue",
                    city="New York",
                    state="NY",
                    postal_code="10118",
                    country="USA"
                )
            },
            "golden gate bridge": {
                "formatted": "Golden Gate Bridge, San Francisco, CA 94129, USA",
                "lat": 37.8199,
                "lon": -122.4783,
                "components": AddressModel(
                    street="Golden Gate Bridge",
                    city="San Francisco",
                    state="CA",
                    postal_code="94129",
                    country="USA"
                )
            }
        }
        
        self.mock_places = {
            "restaurant": [
                PlaceResult(
                    name="The Italian Place",
                    coordinates=CoordinateModel(latitude=40.7500, longitude=-73.9900),
                    address="450 5th Avenue, New York, NY",
                    place_type="restaurant",
                    rating=4.8,
                    phone="+1-212-555-0123"
                ),
                PlaceResult(
                    name="Tokyo Ramen House",
                    coordinates=CoordinateModel(latitude=40.7510, longitude=-73.9910),
                    address="460 5th Avenue, New York, NY",
                    place_type="restaurant",
                    rating=4.5,
                    phone="+1-212-555-0124"
                ),
            ],
            "hotel": [
                PlaceResult(
                    name="Grand Plaza Hotel",
                    coordinates=CoordinateModel(latitude=40.7520, longitude=-73.9920),
                    address="470 5th Avenue, New York, NY",
                    place_type="hotel",
                    rating=4.6,
                    phone="+1-212-555-0125"
                ),
            ],
            "museum": [
                PlaceResult(
                    name="Metropolitan Museum of Art",
                    coordinates=CoordinateModel(latitude=40.7813, longitude=-73.9740),
                    address="1000 5th Avenue, New York, NY",
                    place_type="museum",
                    rating=4.7,
                    phone="+1-212-535-7710"
                ),
            ]
        }
    
    def geocode(self, request: GeocodeRequest) -> GeocodeResult:
        """
        Forward geocoding: Convert address to coordinates
        """
        address_lower = request.address.lower()
        
        # Check mock data
        for key, data in self.mock_addresses.items():
            if key in address_lower:
                return GeocodeResult(
                    formatted_address=data["formatted"],
                    coordinates=CoordinateModel(
                        latitude=data["lat"],
                        longitude=data["lon"]
                    ),
                    components=data["components"],
                    confidence=0.95,
                    place_id=f"place_{hash(key) % 1000000}"
                )
        
        # Generate mock result for unknown addresses
        base_lat = 40.7128 + random.uniform(-0.1, 0.1)
        base_lon = -74.0060 + random.uniform(-0.1, 0.1)
        
        return GeocodeResult(
            formatted_address=f"{request.address}, {request.region}",
            coordinates=CoordinateModel(latitude=base_lat, longitude=base_lon),
            components=AddressModel(street=request.address, country=request.region),
            confidence=0.75,
            place_id=f"place_{hash(request.address) % 1000000}"
        )
    
    def reverse_geocode(self, request: ReverseGeocodeRequest) -> GeocodeResult:
        """
        Reverse geocoding: Convert coordinates to address
        """
        # Find closest mock address
        closest = None
        min_distance = float('inf')
        
        for key, data in self.mock_addresses.items():
            distance = math.sqrt(
                (data["lat"] - request.latitude) ** 2 + 
                (data["lon"] - request.longitude) ** 2
            )
            if distance < min_distance:
                min_distance = distance
                closest = data
        
        if closest and min_distance < 0.1:
            return GeocodeResult(
                formatted_address=closest["formatted"],
                coordinates=CoordinateModel(
                    latitude=request.latitude,
                    longitude=request.longitude
                ),
                components=closest["components"],
                confidence=0.9,
                place_id=f"place_{hash(closest['formatted']) % 1000000}"
            )
        
        # Generic result
        return GeocodeResult(
            formatted_address=f"Location at {request.latitude:.4f}, {request.longitude:.4f}",
            coordinates=CoordinateModel(
                latitude=request.latitude,
                longitude=request.longitude
            ),
            components=AddressModel(country="USA"),
            confidence=0.5,
            place_id=f"place_{hash((request.latitude, request.longitude)) % 1000000}"
        )
    
    def place_search(self, request: PlaceSearchRequest) -> List[PlaceResult]:
        """
        Search for places by name/category
        """
        query_lower = request.query.lower()
        results = []
        
        # Search mock places
        for category, places in self.mock_places.items():
            if category in query_lower or query_lower in category:
                results.extend(places[:request.limit])
        
        # Generic search fallback
        if not results and "restaurant" in query_lower:
            results = self.mock_places.get("restaurant", [])[:request.limit]
        elif not results and "hotel" in query_lower:
            results = self.mock_places.get("hotel", [])[:request.limit]
        
        return results[:request.limit]
    
    def process_request(self, operation: str, params: Dict[str, Any]) -> Any:
        """
        Process a request based on operation type
        
        This is the main MCP entry point
        """
        if operation == GeocodingOperation.GEOCODE.value:
            request = GeocodeRequest(**params)
            return self.geocode(request).model_dump()
        elif operation == GeocodingOperation.REVERSE_GEOCODE.value:
            request = ReverseGeocodeRequest(**params)
            return self.reverse_geocode(request).model_dump()
        elif operation == GeocodingOperation.PLACE_SEARCH.value:
            request = PlaceSearchRequest(**params)
            results = self.place_search(request)
            return [r.model_dump() for r in results]
        else:
            raise ValueError(f"Unknown operation: {operation}")
