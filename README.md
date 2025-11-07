# Network Orchestration Agent

An AI-powered automated network management system that intelligently monitors, analyzes, and automatically fixes Cisco Meraki network issues using LLM integration and policy-driven decision-making.

## Features

- **Autonomous Operation**: Takes actions without human confirmation
- **Intelligent Decision-Making**: Uses Google Gemini LLM for network analysis
- **Policy-Driven Routing**: Centralized policies for network decisions
- **Comprehensive Monitoring**: Monitors all aspects of network health
- **Multi-Mode Operation**: Interactive chat, automated analysis, and specialized routing

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     MCP Client Layer                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Interactive Chat / Automated Analysis / Uplink Mgmt │   │
│  └──────────────────────────────────────────────────────┘   │
│                            ↓                                 │
│  ┌──────────────────────────────────────────────────────┐   │
│  │           LLM Agent (Gemini 2.5 Flash)               │   │
│  └──────────────────────────────────────────────────────┘   │
│                            ↓                                 │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              MCP Agent Framework                      │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    MCP Server Layer                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                   MCP Tools                          │   │
│  │  • Monitoring Tools (get_*)                          │   │
│  │  • Automation Tools (update_*, create_*)             │   │
│  │  • Uplink Management (update_uplink)                 │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                  Cisco Meraki Cloud                          │
└─────────────────────────────────────────────────────────────┘
```

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd networkingAgent
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and configuration
   ```

## Configuration

### Environment Variables

Edit `.env` file with your configuration:

```ini
# API Keys
GEMINI_API_KEY=your_gemini_api_key_here
MERAKI_API_KEY=your_meraki_api_key_here

# Network Configuration
NETWORK_ID=L_123456789
ORGANIZATION_ID=123456
SERIAL=Q2XX-XXXX-XXXX

# Server Configuration
USE_MOCK=true                    # Set to false for production
MOCK_BASE_URL=http://127.0.0.1:8000
BASE_URL=https://api.meraki.com/api/v1

# LLM Configuration
LLM_MODEL=gemini-2.5-flash
LLM_TEMPERATURE=0.1
LLM_MAX_TOKENS=512
```

### Policy Configuration

The agent uses policy files for routing decisions:

- `policy.txt`: Basic uplink capacity policies
- `latency_policy.yaml`: Latency-based routing rules

## Usage

### Interactive Chat Mode

```bash
python client/mcp_client.py
```

**Available Commands**:
- `monitor` - Comprehensive network monitoring
- `analyze` - AI-powered network analysis  
- `optimize` - Automated optimization recommendations
- `security` - Security posture review
- `performance` - Network performance analysis
- `fix` - Automatic issue resolution
- `tools` - List available tools
- `clear` - Clear conversation history
- `help` - Show available commands
- `exit` - End session

### Automated Analysis Mode

```bash
# Run all phases
python client/mcp_client.py --automate

# Run specific phase
python client/mcp_client.py --automate --phase=3
```

**Phases**:
1. **Organization Overview** - Organizations and networks
2. **Network Infrastructure** - Infrastructure health and performance
3. **Security & Monitoring** - Security vulnerabilities and monitoring
4. **Devices & Performance** - Device issues and performance problems
5. **VPN & Advanced Performance** - VPN performance and QoS optimization

### Uplink Management

```bash
# Policy-based uplink management
python client/mcp_client.py --uplink

# Latency-based uplink management
python client/mcp_client.py --uplink-through-latency
```

### Connection Testing

```bash
python client/mcp_client.py --test
```

## Development

### Mock Server Development

For testing without real API calls:

```bash
# Start mock server
python server/mock_server.py

# In another terminal, run agent with USE_MOCK=true
python client/mcp_client.py
```

### Project Structure

```
networkingAgent/
├── client/
│   ├── __init__.py
│   └── mcp_client.py          # Main client implementation
├── server/
│   ├── __init__.py
│   ├── meraki_server.py       # MCP server
│   ├── meraki_client.py       # API client wrapper
│   └── mock_server.py         # Mock API server
├── mock_data/
│   └── comprehensive_api_data.json  # Test data
├── config.py                  # Configuration management
├── policy.txt                 # Uplink routing policies
├── latency_policy.yaml        # Latency-based policies
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables
├── mcp-inspector-config.json  # MCP server configuration
└── README.md                  # This file
```

## Core Behavioral Rules

The agent follows these critical behavior requirements:

1. **Autonomous Operation**: Never asks for user confirmation
2. **Conservative Decision-Making**: Only makes changes when actual problems exist
3. **Clear Communication**: Always provides Analysis/Decision/Reasoning format
4. **Efficient Execution**: Completes tasks in minimal steps (3-5 tool calls per phase)
5. **Comprehensive Problem Solving**: Fixes ALL detected problems using actual tools

## API Tools

### Monitoring Tools (Read-Only)
- `get_organizations` - List organizations
- `get_organization_networks` - Get organization networks
- `get_organization_uplinks_statuses` - Get uplink statuses
- `get_network_settings` - Get network appliance settings
- `get_network_traffic` - Get traffic data
- `get_network_vpn_stats` - Get VPN statistics
- `get_network_events` - Get recent events
- `get_network_clients` - Get connected clients
- `get_device_loss_and_latency_history` - Get device latency history
- `get_connectivity_monitoring_destinations` - Get monitoring destinations
- `get_network_group_policies` - Get group policies
- `get_network_access_control_lists` - Get firewall rules
- `get_organization_login_security` - Get login security settings
- `get_network_security_intrusion` - Get intrusion detection settings

### Automation Tools (Write Operations)
- `update_network_settings` - Update network settings
- `update_uplink` - **Core uplink rerouting tool**
- `update_appliance_settings` - Update appliance settings
- `create_network_appliance_settings` - Create appliance settings
- `create_network_wireless_settings` - Create wireless settings
- `update_network_group_policy` - Update group policy
- `create_organization_network` - Create new network
- `update_connectivity_monitoring_destinations` - Update monitoring destinations
- `update_network_access_control_lists` - Update firewall rules
- `update_organization_login_security` - Update login security
- `update_network_security_intrusion` - Update intrusion detection

## Error Handling

The agent includes comprehensive error handling for:

- **503 Service Unavailable**: Retries with exponential backoff
- **429 Too Many Requests**: Informs user of quota limits
- **API Compatibility Issues**: Continues execution despite warnings
- **Network Errors**: Retries once after 2 seconds
- **Empty Responses**: Treats as valid "no data" responses

## Security Considerations

- API keys are loaded from environment variables only
- All network changes are logged
- Input validation on all API calls
- Audit trail for all modifications

## Support

For issues and questions:
1. Check the logs for detailed error messages
2. Verify API keys and network IDs in configuration
3. Test with mock server first
4. Ensure all dependencies are installed

## License

This project is licensed under the MIT License.