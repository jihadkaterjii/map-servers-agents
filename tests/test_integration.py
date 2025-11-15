"""
Integration tests for Agent and Servers
"""

import pytest
from agents.map_assistant import MapAssistantAgent
from servers.geocoding_server import CoordinateModel


class TestMapAssistantIntegration:
    """Integration tests for MapAssistantAgent with servers"""
    
    @pytest.fixture
    def agent(self):
        """Initialize map assistant agent"""
        return MapAssistantAgent()
    
    def test_agent_initialization(self, agent):
        """Test agent initializes correctly"""
        assert agent.geocoding_server is not None
        assert agent.routing_server is not None
        assert len(agent.tools) == 6  # 3 geocoding + 3 routing tools
    
    def test_agent_repr(self, agent):
        """Test agent string representation"""
        repr_str = repr(agent)
        assert "MapAssistantAgent" in repr_str
        assert "geocode" in repr_str
    
    def test_available_tools(self, agent):
        """Test getting available tools"""
        tools = agent.get_available_tools()
        
        assert len(tools) == 6
        assert all(t["type"] == "function" for t in tools)
        
        tool_names = [t["function"]["name"] for t in tools]
        assert "geocode" in tool_names
        assert "reverse_geocode" in tool_names
        assert "place_search" in tool_names
        assert "get_route" in tool_names
        assert "distance_matrix" in tool_names
        assert "traffic_analysis" in tool_names
    
    def test_execute_geocode_tool(self, agent):
        """Test executing geocode tool through agent"""
        params = {"address": "1600 pennsylvania avenue"}
        result = agent.execute_tool("geocode", params)
        
        assert isinstance(result, dict)
        assert "formatted_address" in result
        assert "coordinates" in result
        assert "place_id" in result
    
    def test_execute_reverse_geocode_tool(self, agent):
        """Test executing reverse_geocode tool through agent"""
        params = {"latitude": 40.7128, "longitude": -74.0060}
        result = agent.execute_tool("reverse_geocode", params)
        
        assert isinstance(result, dict)
        assert "formatted_address" in result
        assert "coordinates" in result
    
    def test_execute_place_search_tool(self, agent):
        """Test executing place_search tool through agent"""
        params = {"query": "restaurant", "limit": 3}
        result = agent.execute_tool("place_search", params)
        
        assert isinstance(result, list)
        assert len(result) > 0
    
    def test_execute_get_route_tool(self, agent):
        """Test executing get_route tool through agent"""
        params = {
            "origin": {"latitude": 40.7128, "longitude": -74.0060},
            "destination": {"latitude": 34.0522, "longitude": -118.2437},
        }
        result = agent.execute_tool("get_route", params)
        
        assert isinstance(result, dict)
        assert "total_distance_km" in result
        assert "total_duration_minutes" in result
        assert "steps" in result
    
    def test_execute_distance_matrix_tool(self, agent):
        """Test executing distance_matrix tool through agent"""
        params = {
            "origins": [
                {"latitude": 40.7128, "longitude": -74.0060},
            ],
            "destinations": [
                {"latitude": 34.0522, "longitude": -118.2437},
                {"latitude": 37.7749, "longitude": -122.4194},
            ],
        }
        result = agent.execute_tool("distance_matrix", params)
        
        assert isinstance(result, list)
        assert len(result) == 2  # 1 origin * 2 destinations
    
    def test_execute_traffic_analysis_tool(self, agent):
        """Test executing traffic_analysis tool through agent"""
        params = {
            "route": [
                {"latitude": 40.7128, "longitude": -74.0060},
                {"latitude": 37.7749, "longitude": -122.4194},
            ]
        }
        result = agent.execute_tool("traffic_analysis", params)
        
        assert isinstance(result, list)
        assert len(result) > 0
    
    def test_execute_unknown_tool(self, agent):
        """Test executing unknown tool raises error"""
        with pytest.raises(ValueError, match="Unknown tool"):
            agent.execute_tool("unknown_tool", {})
    
    def test_process_query_success(self, agent):
        """Test processing a query successfully"""
        result = agent.process_query(
            query="Find Empire State Building",
            tool_name="geocode",
            params={"address": "empire state building"}
        )
        
        assert result["success"] is True
        assert result["tool"] == "geocode"
        assert result["result"] is not None
        assert result["error"] is None
        assert "formatted_address" in result["formatted_result"]
    
    def test_process_query_error(self, agent):
        """Test processing a query with error"""
        result = agent.process_query(
            query="Invalid query",
            tool_name="geocode",
            params={}  # Missing required 'address' parameter
        )
        
        assert result["success"] is False
        assert result["tool"] == "geocode"
        assert result["error"] is not None
    
    def test_format_result_dict(self, agent):
        """Test formatting dict result"""
        result_dict = {"key": "value", "nested": {"inner": "data"}}
        formatted = agent.format_result("test", result_dict)
        
        assert "key" in formatted
        assert "value" in formatted
    
    def test_format_result_list(self, agent):
        """Test formatting list result"""
        result_list = [{"id": 1}, {"id": 2}, {"id": 3}]
        formatted = agent.format_result("test", result_list)
        
        assert "3 result" in formatted
        assert "id" in formatted
    
    def test_tool_schema_validity(self, agent):
        """Test that all tool schemas are valid"""
        tools = agent.get_available_tools()
        
        for tool in tools:
            assert "function" in tool
            func = tool["function"]
            assert "name" in func
            assert "description" in func
            assert "parameters" in func
            
            params = func["parameters"]
            assert "properties" in params
            assert "type" in params
    
    def test_end_to_end_workflow(self, agent):
        """Test complete workflow: query -> tool execution -> result"""
        # Simulate a user asking to find restaurants
        query = "Find restaurants near Manhattan"
        
        result = agent.process_query(
            query=query,
            tool_name="place_search",
            params={
                "query": "restaurant",
                "center_latitude": 40.7128,
                "center_longitude": -74.0060,
                "limit": 5
            }
        )
        
        assert result["success"] is True
        assert isinstance(result["result"], list)
        assert len(result["result"]) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
