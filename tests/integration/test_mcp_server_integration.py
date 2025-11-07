#!/usr/bin/env python3
"""
Integration tests for MCP server functionality
Tests interaction between MCP server and Meraki client
"""

import asyncio
import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from pathlib import Path
import tempfile
import subprocess
import time

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from server.meraki_server import MerakiMCPServer
from server.meraki_client import MerakiClient


class TestMCPServerIntegration:
    """Test suite for MCP server integration"""

    @pytest.fixture
    async def mcp_server(self):
        """Create MCP server instance for testing"""
        server = MerakiMCPServer()
        yield server
        # Cleanup if needed

    @pytest.fixture
    async def mock_meraki_client(self):
        """Create mock Meraki client for testing"""
        client = MerakiClient()
        await client.initialize()
        yield client
        await client.close()

    @pytest.mark.asyncio
    async def test_server_initialization(self, mcp_server):
        """Test MCP server initialization"""
        assert mcp_server.server is not None
        assert mcp_server.meraki_client is None  # Should be None initially
        
        # Test handler setup
        assert hasattr(mcp_server, 'setup_handlers')

    @pytest.mark.asyncio
    async def test_list_tools(self, mcp_server):
        """Test listing available MCP tools"""
        tools = await mcp_server.handle_list_tools()
        
        assert isinstance(tools, list)
        assert len(tools) > 0
        
        # Check that both monitoring and automation tools are present
        tool_names = [tool.name for tool in tools]
        
        # Monitoring tools
        assert 'get_organizations' in tool_names
        assert 'get_organization_networks' in tool_names
        assert 'get_network_settings' in tool_names
        assert 'get_network_traffic' in tool_names
        
        # Automation tools
        assert 'update_uplink' in tool_names
        assert 'update_network_settings' in tool_names
        assert 'create_network_appliance_settings' in tool_names
        
        # Check tool structure
        for tool in tools:
            assert hasattr(tool, 'name')
            assert hasattr(tool, 'description')
            assert hasattr(tool, 'inputSchema')
            assert 'type' in tool.inputSchema
            assert 'properties' in tool.inputSchema

    @pytest.mark.asyncio
    async def test_get_method_routing(self, mcp_server, mock_meraki_data):
        """Test GET method routing in MCP server"""
        mcp_server.meraki_client = MagicMock()
        
        # Mock different GET methods
        mcp_server.meraki_client.get_organizations = AsyncMock(return_value=mock_meraki_data["organizations"])
        mcp_server.meraki_client.get_organization_networks = AsyncMock(return_value=mock_meraki_data["networks"])
        mcp_server.meraki_client.get_network_settings = AsyncMock(return_value=mock_meraki_data["network_settings"])
        
        # Test organizations endpoint
        result = await mcp_server._handle_get_method("get_organizations", {})
        assert result == mock_meraki_data["organizations"]
        
        # Test organization networks endpoint
        result = await mcp_server._handle_get_method("get_organization_networks", {"organizationId": "123456"})
        assert result == mock_meraki_data["networks"]
        
        # Test network settings endpoint
        result = await mcp_server._handle_get_method("get_network_settings", {"networkId": "L_TEST_123"})
        assert result == mock_meraki_data["network_settings"]

    @pytest.mark.asyncio
    async def test_update_method_routing(self, mcp_server):
        """Test UPDATE method routing in MCP server"""
        mcp_server.meraki_client = MagicMock()
        
        # Mock different UPDATE methods
        mcp_server.meraki_client.update_uplink = AsyncMock(return_value={"success": True})
        mcp_server.meraki_client.update_network_settings = AsyncMock(return_value={"success": True})
        
        # Test uplink update
        result = await mcp_server._handle_update_method("update_uplink", {
            "serial": "Q2XX-TEST-123",
            "uplink": "wan2"
        })
        assert result == {"success": True}
        
        # Test network settings update
        result = await mcp_server._handle_update_method("update_network_settings", {
            "networkId": "L_TEST_123",
            "settings": {"subnet": "192.168.1.0/24"}
        })
        assert result == {"success": True}

    @pytest.mark.asyncio
    async def test_create_method_routing(self, mcp_server):
        """Test CREATE method routing in MCP server"""
        mcp_server.meraki_client = MagicMock()
        
        # Mock CREATE methods
        mcp_server.meraki_client.create_network_appliance_settings = AsyncMock(return_value={"id": "L_NEW_123"})
        mcp_server.meraki_client.create_organization_network = AsyncMock(return_value={"id": "L_NEW_456"})
        
        # Test appliance settings creation
        result = await mcp_server._handle_create_method("create_network_appliance_settings", {
            "networkId": "L_TEST_123",
            "settings": {"subnet": "192.168.1.0/24"}
        })
        assert result == {"id": "L_NEW_123"}
        
        # Test network creation
        result = await mcp_server._handle_create_method("create_organization_network", {
            "organizationId": "123456",
            "networkConfig": {"name": "Test Network"}
        })
        assert result == {"id": "L_NEW_456"}

    @pytest.mark.asyncio
    async def test_tool_call_handling(self, mcp_server, mock_meraki_data):
        """Test tool call handling with proper initialization"""
        # Setup mock client
        mcp_server.meraki_client = MagicMock()
        mcp_server.meraki_client.get_organizations = AsyncMock(return_value=mock_meraki_data["organizations"])
        
        # Test tool call
        result = await mcp_server.handle_call_tool("get_organizations", {})
        
        assert len(result) == 1
        assert result[0].type == "text"
        assert json.loads(result[0].text) == mock_meraki_data["organizations"]

    @pytest.mark.asyncio
    async def test_tool_call_with_client_initialization(self, mcp_server, mock_meraki_data):
        """Test tool call initializes client if not present"""
        # Mock MerakiClient class
        with patch('server.meraki_server.MerakiClient') as mock_client_class:
            mock_client = MagicMock()
            mock_client_class.return_value = mock_client
            mock_client.initialize = AsyncMock()
            mock_client.get_organizations = AsyncMock(return_value=mock_meraki_data["organizations"])
            
            # Tool call should initialize client
            result = await mcp_server.handle_call_tool("get_organizations", {})
            
            mock_client.initialize.assert_called_once()
            assert json.loads(result[0].text) == mock_meraki_data["organizations"]

    @pytest.mark.asyncio
    async def test_tool_call_error_handling(self, mcp_server):
        """Test tool call error handling"""
        # Setup mock client that raises exception
        mcp_server.meraki_client = MagicMock()
        mcp_server.meraki_client.get_organizations = AsyncMock(side_effect=Exception("API Error"))
        
        result = await mcp_server.handle_call_tool("get_organizations", {})
        
        assert len(result) == 1
        assert result[0].type == "text"
        response_data = json.loads(result[0].text)
        assert "error" in response_data
        assert "API Error" in response_data["error"]

    @pytest.mark.asyncio
    async def test_unknown_tool_handling(self, mcp_server):
        """Test handling of unknown tools"""
        result = await mcp_server.handle_call_tool("unknown_tool", {})
        
        response_data = json.loads(result[0].text)
        assert "error" in response_data
        assert "Unknown tool" in response_data["error"]

    @pytest.mark.asyncio
    async def test_parameter_extraction(self, mcp_server):
        """Test parameter extraction in method routing"""
        mcp_server.meraki_client = MagicMock()
        mcp_server.meraki_client.get_organization_networks = AsyncMock(return_value=[])
        
        # Test with custom organization ID
        await mcp_server._handle_get_method("get_organization_networks", {"organizationId": "CUSTOM_123"})
        
        mcp_server.meraki_client.get_organization_networks.assert_called_once_with("CUSTOM_123")
        
        # Test with default organization ID
        mcp_server.meraki_client.organization_id = "DEFAULT_456"
        await mcp_server._handle_get_method("get_organization_networks", {})
        
        mcp_server.meraki_client.get_organization_networks.assert_called_with("DEFAULT_456")

    @pytest.mark.asyncio
    async def test_required_parameter_validation(self, mcp_server):
        """Test validation of required parameters"""
        mcp_server.meraki_client = MagicMock()
        
        # Test missing network ID
        result = await mcp_server._handle_get_method("get_network_settings", {})
        response_data = json.loads(result[0].text) if hasattr(result[0], 'text') else result
        assert "error" in response_data
        assert "Network ID required" in response_data["error"]
        
        # Test missing organization ID
        result = await mcp_server._handle_get_method("get_organization_networks", {})
        response_data = json.loads(result[0].text) if hasattr(result[0], 'text') else result
        assert "error" in response_data
        assert "Organization ID required" in response_data["error"]

    @pytest.mark.asyncio
    async def test_update_method_parameter_validation(self, mcp_server):
        """Test parameter validation in update methods"""
        mcp_server.meraki_client = MagicMock()
        
        # Test uplink update without uplink parameter
        result = await mcp_server._handle_update_method("update_uplink", {"serial": "Q2XX-123"})
        response_data = json.loads(result[0].text) if hasattr(result[0], 'text') else result
        assert "error" in response_data
        
        # Test network settings update without settings
        result = await mcp_server._handle_update_method("update_network_settings", {"networkId": "L_123"})
        response_data = json.loads(result[0].text) if hasattr(result[0], 'text') else result
        assert "error" in response_data

    @pytest.mark.asyncio
    async def test_complex_workflow_integration(self, mcp_server, mock_meraki_data):
        """Test complex workflow with multiple tool calls"""
        # Setup mock client with comprehensive responses
        mcp_server.meraki_client = MagicMock()
        mcp_server.meraki_client.get_organizations = AsyncMock(return_value=mock_meraki_data["organizations"])
        mcp_server.meraki_client.get_organization_networks = AsyncMock(return_value=mock_meraki_data["networks"])
        mcp_server.meraki_client.get_network_settings = AsyncMock(return_value=mock_meraki_data["network_settings"])
        mcp_server.meraki_client.update_uplink = AsyncMock(return_value={"success": True})
        
        # Simulate workflow: Get orgs -> Get networks -> Get settings -> Update uplink
        orgs_result = await mcp_server.handle_call_tool("get_organizations", {})
        networks_result = await mcp_server.handle_call_tool("get_organization_networks", {"organizationId": "123456"})
        settings_result = await mcp_server.handle_call_tool("get_network_settings", {"networkId": "L_TEST_NETWORK_123"})
        update_result = await mcp_server.handle_call_tool("update_uplink", {
            "serial": "Q2XX-TEST-SERIAL",
            "uplink": "wan2"
        })
        
        # Verify all calls succeeded
        assert json.loads(orgs_result[0].text) == mock_meraki_data["organizations"]
        assert json.loads(networks_result[0].text) == mock_meraki_data["networks"]
        assert json.loads(settings_result[0].text) == mock_meraki_data["network_settings"]
        assert json.loads(update_result[0].text) == {"success": True}

    @pytest.mark.asyncio
    async def test_server_state_management(self, mcp_server):
        """Test server state management across multiple calls"""
        # First call should initialize client
        with patch('server.meraki_server.MerakiClient') as mock_client_class:
            mock_client = MagicMock()
            mock_client_class.return_value = mock_client
            mock_client.initialize = AsyncMock()
            mock_client.get_organizations = AsyncMock(return_value=[])
            
            # First call
            await mcp_server.handle_call_tool("get_organizations", {})
            mock_client.initialize.assert_called_once()
            
            # Second call should not reinitialize
            await mcp_server.handle_call_tool("get_organizations", {})
            assert mock_client.initialize.call_count == 1

    @pytest.mark.asyncio
    async def test_concurrent_tool_calls(self, mcp_server, mock_meraki_data):
        """Test handling of concurrent tool calls"""
        # Setup mock client
        mcp_server.meraki_client = MagicMock()
        mcp_server.meraki_client.get_organizations = AsyncMock(return_value=mock_meraki_data["organizations"])
        mcp_server.meraki_client.get_network_settings = AsyncMock(return_value=mock_meraki_data["network_settings"])
        
        # Make concurrent calls
        tasks = [
            mcp_server.handle_call_tool("get_organizations", {}),
            mcp_server.handle_call_tool("get_network_settings", {"networkId": "L_TEST_123"}),
            mcp_server.handle_call_tool("get_organizations", {})
        ]
        
        results = await asyncio.gather(*tasks)
        
        # All calls should succeed
        for result in results:
            assert len(result) == 1
            assert result[0].type == "text"
        
        # Verify client was called appropriate number of times
        assert mcp_server.meraki_client.get_organizations.call_count == 2
        assert mcp_server.meraki_client.get_network_settings.call_count == 1

    @pytest.mark.asyncio
    async def test_error_recovery(self, mcp_server, mock_meraki_data):
        """Test error recovery and continued operation"""
        mcp_server.meraki_client = MagicMock()
        
        # First call fails
        mcp_server.meraki_client.get_organizations = AsyncMock(side_effect=Exception("Network error"))
        error_result = await mcp_server.handle_call_tool("get_organizations", {})
        assert "error" in json.loads(error_result[0].text)
        
        # Second call succeeds
        mcp_server.meraki_client.get_organizations = AsyncMock(return_value=mock_meraki_data["organizations"])
        success_result = await mcp_server.handle_call_tool("get_organizations", {})
        assert json.loads(success_result[0].text) == mock_meraki_data["organizations"]

    @pytest.mark.asyncio
    async def test_response_format_consistency(self, mcp_server, mock_meraki_data):
        """Test that all responses have consistent format"""
        mcp_server.meraki_client = MagicMock()
        mcp_server.meraki_client.get_organizations = AsyncMock(return_value=mock_meraki_data["organizations"])
        mcp_server.meraki_client.update_uplink = AsyncMock(return_value={"success": True})
        
        # Test GET response format
        get_result = await mcp_server.handle_call_tool("get_organizations", {})
        assert len(get_result) == 1
        assert get_result[0].type == "text"
        assert isinstance(json.loads(get_result[0].text), (dict, list))
        
        # Test UPDATE response format
        update_result = await mcp_server.handle_call_tool("update_uplink", {
            "serial": "Q2XX-123",
            "uplink": "wan2"
        })
        assert len(update_result) == 1
        assert update_result[0].type == "text"
        assert isinstance(json.loads(update_result[0].text), (dict, list))

    @pytest.mark.asyncio
    async def test_tool_schema_validation(self, mcp_server):
        """Test that tool schemas are properly defined"""
        tools = await mcp_server.handle_list_tools()
        
        for tool in tools:
            schema = tool.inputSchema
            
            # Required schema properties
            assert 'type' in schema
            assert schema['type'] == 'object'
            assert 'properties' in schema
            
            # Check that update tools have required parameters
            if tool.name.startswith('update_'):
                if 'required' in schema:
                    assert isinstance(schema['required'], list)
                    for required_param in schema['required']:
                        assert required_param in schema['properties']