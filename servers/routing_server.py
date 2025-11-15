"""
Routing Server - MCP Tool Implementation

Inspired by Google Maps Directions API and OSRM (Open Source Routing Machine).
Provides route planning, distance matrix, and traffic analysis.
"""

from typing import Optional, List, Dict, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import math
import random

from pydantic import BaseModel, Field


class RoutingOperation(str, Enum):
    """Available routing operations"""
    GET_ROUTE = "get_route"
    DISTANCE_MATRIX = "distance_matrix"
    TRAFFIC_ANALYSIS = "traffic_analysis"


class CoordinateModel(BaseModel):
    """Latitude/Longitude pair"""
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


class RouteStep(BaseModel):
    """A single step in a route"""
    instruction: str
    distance_km: float
    duration_minutes: float
    coordinates: CoordinateModel


class RouteRequest(BaseModel):
    """Request model for route calculation"""
    origin: CoordinateModel = Field(..., description="Starting location")
    destination: CoordinateModel = Field(..., description="Ending location")
    waypoints: Optional[List[CoordinateModel]] = Field(
        default=None, description="Intermediate waypoints"
    )
    transport_mode: Optional[str] = Field(
        default="driving", description="Transport mode: driving, walking, cycling"
    )


class DistanceMatrixRequest(BaseModel):
    """Request model for distance matrix"""
    origins: List[CoordinateModel] = Field(..., min_items=1, max_items=25)
    destinations: List[CoordinateModel] = Field(..., min_items=1, max_items=25)
    transport_mode: Optional[str] = Field(default="driving")


class TrafficAnalysisRequest(BaseModel):
    """Request model for traffic analysis"""
    route: List[CoordinateModel] = Field(..., min_items=2, description="Route waypoints")
    analysis_date: Optional[str] = Field(
        default="today", description="Date for analysis (today, peak_hours)"
    )


class RouteResult(BaseModel):
    """Response model for route calculation"""
    total_distance_km: float
    total_duration_minutes: float
    steps: List[RouteStep]
    polyline: str  # Encoded polyline for visualization
    traffic_aware: bool = False


class DistanceMatrixResult(BaseModel):
    """Single distance matrix entry"""
    origin_index: int
    destination_index: int
    distance_km: float
    duration_minutes: float


class TrafficCondition(BaseModel):
    """Traffic condition for a segment"""
    segment_index: int
    speed_kmh: float
    congestion_level: str  # "free", "light", "moderate", "heavy"
    estimated_delay_minutes: float


class ServerParams(BaseModel):
    """MCP Server Parameters for Routing Server"""
    name: str = "routing_server"
    version: str = "1.0.0"
    description: str = "Route planning and distance matrix server"
    operations: List[str] = [op.value for op in RoutingOperation]
    endpoints: Dict[str, str] = {
        "get_route": "/route",
        "distance_matrix": "/matrix",
        "traffic_analysis": "/traffic"
    }


class RoutingServer:
    """
    Routing Server - Handles route planning, distance matrices, and traffic analysis.
    
    This is a mock implementation. In production, you'd integrate with actual
    routing engines like Google Maps Directions, Mapbox Directions, or OSRM.
    """
    
    def __init__(self):
        self.params = ServerParams()
    
    def _calculate_distance(
        self, 
        lat1: float, lon1: float, 
        lat2: float, lon2: float
    ) -> float:
        """Calculate distance between two coordinates using Haversine formula"""
        R = 6371  # Earth's radius in km
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        a = math.sin(delta_lat / 2) ** 2 + \
            math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c
    
    def _generate_polyline(self, coords: List[Tuple[float, float]]) -> str:
        """Generate a simplified polyline representation"""
        return f"polyline_{'_'.join(f'{lat:.2f},{lon:.2f}' for lat, lon in coords)}"
    
    def get_route(self, request: RouteRequest) -> RouteResult:
        """
        Calculate optimal route between origin and destination
        """
        waypoints = request.waypoints or []
        all_points = [request.origin] + waypoints + [request.destination]
        
        total_distance = 0
        steps = []
        coords = []
        
        # Calculate segments
        for i in range(len(all_points) - 1):
            start = all_points[i]
            end = all_points[i + 1]
            
            distance = self._calculate_distance(
                start.latitude, start.longitude,
                end.latitude, end.longitude
            )
            total_distance += distance
            
            # Duration depends on mode
            speed_factor = {
                "driving": 60,
                "walking": 5,
                "cycling": 20
            }.get(request.transport_mode, 60)
            
            duration = (distance / speed_factor) * 60  # Convert to minutes
            
            # Generate step instruction
            instruction = f"Go towards ({end.latitude:.4f}, {end.longitude:.4f})"
            
            steps.append(RouteStep(
                instruction=instruction,
                distance_km=distance,
                duration_minutes=duration,
                coordinates=end
            ))
            
            coords.append((start.latitude, start.longitude))
        
        coords.append((request.destination.latitude, request.destination.longitude))
        
        total_duration = sum(step.duration_minutes for step in steps)
        
        return RouteResult(
            total_distance_km=round(total_distance, 2),
            total_duration_minutes=round(total_duration, 1),
            steps=steps,
            polyline=self._generate_polyline(coords),
            traffic_aware=False
        )
    
    def distance_matrix(self, request: DistanceMatrixRequest) -> List[DistanceMatrixResult]:
        """
        Calculate distance matrix for multiple origin/destination pairs
        """
        results = []
        
        for i, origin in enumerate(request.origins):
            for j, dest in enumerate(request.destinations):
                distance = self._calculate_distance(
                    origin.latitude, origin.longitude,
                    dest.latitude, dest.longitude
                )
                
                # Duration depends on mode
                speed_factor = {
                    "driving": 60,
                    "walking": 5,
                    "cycling": 20
                }.get(request.transport_mode, 60)
                
                duration = (distance / speed_factor) * 60
                
                results.append(DistanceMatrixResult(
                    origin_index=i,
                    destination_index=j,
                    distance_km=round(distance, 2),
                    duration_minutes=round(duration, 1)
                ))
        
        return results
    
    def traffic_analysis(self, request: TrafficAnalysisRequest) -> List[TrafficCondition]:
        """
        Analyze traffic conditions along a route
        """
        conditions = []
        
        for i in range(len(request.route) - 1):
            start = request.route[i]
            end = request.route[i + 1]
            
            distance = self._calculate_distance(
                start.latitude, start.longitude,
                end.latitude, end.longitude
            )
            
            # Mock traffic analysis
            if "peak" in request.analysis_date.lower():
                base_speed = random.uniform(20, 40)
                congestion_levels = ["moderate", "heavy", "heavy"]
                delay_factor = random.uniform(1.5, 3.0)
            else:
                base_speed = random.uniform(50, 80)
                congestion_levels = ["free", "light", "light"]
                delay_factor = random.uniform(0.5, 1.0)
            
            congestion = random.choice(congestion_levels)
            delay = (distance / base_speed * 60) * (delay_factor - 1)
            
            conditions.append(TrafficCondition(
                segment_index=i,
                speed_kmh=round(base_speed, 1),
                congestion_level=congestion,
                estimated_delay_minutes=round(delay, 1)
            ))
        
        return conditions
    
    def process_request(self, operation: str, params: Dict[str, Any]) -> Any:
        """
        Process a request based on operation type
        
        This is the main MCP entry point
        """
        # Convert coordinate dicts to CoordinateModel
        def coord_from_dict(d):
            return CoordinateModel(**d) if isinstance(d, dict) else d
        
        if operation == RoutingOperation.GET_ROUTE.value:
            params["origin"] = coord_from_dict(params["origin"])
            params["destination"] = coord_from_dict(params["destination"])
            if "waypoints" in params and params["waypoints"]:
                params["waypoints"] = [
                    coord_from_dict(w) for w in params["waypoints"]
                ]
            request = RouteRequest(**params)
            return self.get_route(request).model_dump()
        
        elif operation == RoutingOperation.DISTANCE_MATRIX.value:
            params["origins"] = [coord_from_dict(o) for o in params["origins"]]
            params["destinations"] = [coord_from_dict(d) for d in params["destinations"]]
            request = DistanceMatrixRequest(**params)
            results = self.distance_matrix(request)
            return [r.model_dump() for r in results]
        
        elif operation == RoutingOperation.TRAFFIC_ANALYSIS.value:
            params["route"] = [coord_from_dict(c) for c in params["route"]]
            request = TrafficAnalysisRequest(**params)
            conditions = self.traffic_analysis(request)
            return [c.model_dump() for c in conditions]
        
        else:
            raise ValueError(f"Unknown operation: {operation}")
