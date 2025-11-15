"""
Map Assistant Agent - Integrates map servers with OpenAI Agents SDK

This agent routes user queries to appropriate map servers (Geocoding or Routing)
and processes their responses in a conversational manner.
"""

from typing import Optional, List, Dict, Any, Callable
import json

from servers.geocoding_server import GeocodingServer
from servers.routing_server import RoutingServer


class MapServerTool:
    """Represents a tool available to the agent based on MCP spec"""
    
    def __init__(
        self,
        name: str,
        description: str,
        operation: str,
        server: Any,
        input_schema: Dict[str, Any]
    ):
        self.name = name
        self.description = description
        self.operation = operation
        self.server = server
        self.input_schema = input_schema
    
    def execute(self, params: Dict[str, Any]) -> Any:
        """Execute the tool"""
        return self.server.process_request(self.operation, params)


class MapAssistantAgent:
    """
    AssistantAgent that routes queries to map servers
    
    This agent:
    1. Receives user queries
    2. Determines which server/operation to use
    3. Calls the appropriate server tool
    4. Formats and returns results
    """
    
    def __init__(self):
        self.geocoding_server = GeocodingServer()
        self.routing_server = RoutingServer()
        self._init_tools()
    
    def _init_tools(self):
        """Initialize available tools based on server operations"""
        self.tools: Dict[str, MapServerTool] = {}
        
        # Geocoding tools
        self.tools["geocode"] = MapServerTool(
            name="geocode",
            description="Convert an address to geographic coordinates",
            operation="geocode",
            server=self.geocoding_server,
            input_schema={
                "type": "object",
                "properties": {
                    "address": {
                        "type": "string",
                        "description": "Address to geocode"
                    },
                    "region": {
                        "type": "string",
                        "description": "Geographic region (default: USA)"
                    }
                },
                "required": ["address"]
            }
        )
        
        self.tools["reverse_geocode"] = MapServerTool(
            name="reverse_geocode",
            description="Convert geographic coordinates to an address",
            operation="reverse_geocode",
            server=self.geocoding_server,
            input_schema={
                "type": "object",
                "properties": {
                    "latitude": {
                        "type": "number",
                        "description": "Latitude coordinate"
                    },
                    "longitude": {
                        "type": "number",
                        "description": "Longitude coordinate"
                    },
                    "language": {
                        "type": "string",
                        "description": "Response language (default: en)"
                    }
                },
                "required": ["latitude", "longitude"]
            }
        )
        
        self.tools["place_search"] = MapServerTool(
            name="place_search",
            description="Search for places (restaurants, hotels, museums, etc.)",
            operation="place_search",
            server=self.geocoding_server,
            input_schema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Place name or category to search"
                    },
                    "center_latitude": {
                        "type": "number",
                        "description": "Search center latitude (optional)"
                    },
                    "center_longitude": {
                        "type": "number",
                        "description": "Search center longitude (optional)"
                    },
                    "radius_km": {
                        "type": "number",
                        "description": "Search radius in km (default: 10)"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Max results (default: 5)"
                    }
                },
                "required": ["query"]
            }
        )
        
        # Routing tools
        self.tools["get_route"] = MapServerTool(
            name="get_route",
            description="Calculate the optimal route between two points",
            operation="get_route",
            server=self.routing_server,
            input_schema={
                "type": "object",
                "properties": {
                    "origin": {
                        "type": "object",
                        "properties": {
                            "latitude": {"type": "number"},
                            "longitude": {"type": "number"}
                        },
                        "required": ["latitude", "longitude"]
                    },
                    "destination": {
                        "type": "object",
                        "properties": {
                            "latitude": {"type": "number"},
                            "longitude": {"type": "number"}
                        },
                        "required": ["latitude", "longitude"]
                    },
                    "waypoints": {
                        "type": "array",
                        "description": "Optional intermediate waypoints",
                        "items": {
                            "type": "object",
                            "properties": {
                                "latitude": {"type": "number"},
                                "longitude": {"type": "number"}
                            }
                        }
                    },
                    "transport_mode": {
                        "type": "string",
                        "enum": ["driving", "walking", "cycling"],
                        "description": "Transportation mode"
                    }
                },
                "required": ["origin", "destination"]
            }
        )
        
        self.tools["distance_matrix"] = MapServerTool(
            name="distance_matrix",
            description="Calculate distances between multiple origins and destinations",
            operation="distance_matrix",
            server=self.routing_server,
            input_schema={
                "type": "object",
                "properties": {
                    "origins": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "latitude": {"type": "number"},
                                "longitude": {"type": "number"}
                            }
                        }
                    },
                    "destinations": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "latitude": {"type": "number"},
                                "longitude": {"type": "number"}
                            }
                        }
                    },
                    "transport_mode": {
                        "type": "string",
                        "enum": ["driving", "walking", "cycling"]
                    }
                },
                "required": ["origins", "destinations"]
            }
        )
        
        self.tools["traffic_analysis"] = MapServerTool(
            name="traffic_analysis",
            description="Analyze traffic conditions along a route",
            operation="traffic_analysis",
            server=self.routing_server,
            input_schema={
                "type": "object",
                "properties": {
                    "route": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "latitude": {"type": "number"},
                                "longitude": {"type": "number"}
                            }
                        }
                    },
                    "analysis_date": {
                        "type": "string",
                        "description": "Analysis date (today, peak_hours, etc.)"
                    }
                },
                "required": ["route"]
            }
        )
    
    def get_available_tools(self) -> List[Dict[str, Any]]:
        """Get list of available tools for the agent"""
        return [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.input_schema
                }
            }
            for tool in self.tools.values()
        ]
    
    def execute_tool(self, tool_name: str, params: Dict[str, Any]) -> Any:
        """Execute a tool by name with given parameters"""
        if tool_name not in self.tools:
            raise ValueError(f"Unknown tool: {tool_name}")
        
        tool = self.tools[tool_name]
        return tool.execute(params)
    
    def format_result(self, tool_name: str, result: Any) -> str:
        """Format tool result for display"""
        if isinstance(result, list):
            return f"Found {len(result)} result(s):\n" + json.dumps(result, indent=2)
        elif isinstance(result, dict):
            return json.dumps(result, indent=2)
        else:
            return str(result)
    
    def process_query(self, query: str, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a user query by executing the specified tool
        
        Returns:
            Dict with 'success', 'tool', 'result', 'formatted_result', and 'error' keys
        """
        try:
            result = self.execute_tool(tool_name, params)
            return {
                "success": True,
                "tool": tool_name,
                "result": result,
                "formatted_result": self.format_result(tool_name, result),
                "error": None
            }
        except Exception as e:
            return {
                "success": False,
                "tool": tool_name,
                "result": None,
                "formatted_result": None,
                "error": str(e)
            }
    
    def __repr__(self) -> str:
        """String representation of the agent"""
        tools_list = ", ".join(sorted(self.tools.keys()))
        return f"MapAssistantAgent(tools=[{tools_list}])"
