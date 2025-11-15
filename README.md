# Map Servers with OpenAI Agents SDK

This project demonstrates building two map servers (Geocoding Server and Route Optimization Server) as MCP (Model Context Protocol) tools integrated with OpenAI's Agents SDK.

## Project Structure

```
map-servers-agents/
├── servers/
│   ├── __init__.py
│   ├── geocoding_server.py       # Geocoding service (address lookup, reverse geocoding, place search)
│   └── routing_server.py         # Routing service (route planning, distance matrix, traffic)
├── agents/
│   ├── __init__.py
│   └── map_assistant.py          # AssistantAgent with integrated map servers
├── tests/
│   ├── __init__.py
│   ├── test_geocoding_server.py
│   ├── test_routing_server.py
│   └── test_integration.py
├── examples/
│   ├── interactive_demo.py       # Interactive demo with the agents
│   └── script_examples.py        # Programmatic examples
├── requirements.txt
└── README.md
```

## Map Servers Overview

### 1. Geocoding Server
Inspired by Google Maps Geocoding API and Mapbox Geocoding API.

**Operations:**
- `geocode`: Forward geocoding (address → coordinates)
- `reverse_geocode`: Reverse geocoding (coordinates → address)
- `place_search`: Search for places by name and category

### 2. Routing Server
Inspired by Google Maps Directions API and OSRM (Open Source Routing Machine).

**Operations:**
- `get_route`: Calculate routes between multiple waypoints
- `distance_matrix`: Calculate distances between multiple origin/destination pairs
- `traffic_analysis`: Analyze traffic conditions on a route

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
# .env file
OPENAI_API_KEY=your_key_here
```

3. Run the interactive demo:
```bash
python examples/interactive_demo.py
```

4. Run tests:
```bash
pytest tests/
```

## Features

- **MCP Tool Format**: Each server implements the MCP ServerParams convention
- **Pydantic Models**: Type-safe request/response validation
- **Integration with OpenAI Agents**: AssistantAgent routes queries to appropriate servers
- **Comprehensive Testing**: Unit tests + integration tests
- **Interactive Examples**: Demo scripts showing real-world usage
