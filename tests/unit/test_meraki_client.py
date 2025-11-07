#!/usr/bin/env python3
"""
Unit tests for MerakiClient class
"""

import asyncio
import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch, call
from pathlib import Path
import aiohttp

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from server.meraki_client import MerakiClient


class TestMerakiClient:
    """Test suite for MerakiClient class"""

    @pytest.fixture
    def mock_session(self):
        """Create a mock aiohttp session."""
        session = MagicMock()
        session.request = AsyncMock()
        session.close = AsyncMock()
        return session

    @pytest.fixture
    def meraki_client(self, mock_config):
        """Create MerakiClient instance for testing."""
        client = MerakiClient()
        return client

    @pytest.mark.asyncio
    async def test_client_initialization(self, meraki_client):
        """Test client initialization"""
        # Initially session should be None
        assert meraki_client.session is None
        
        # After initialization, session should be created
        await meraki_client.initialize()
        assert meraki_client.session is not None

    @pytest.mark.asyncio
    async def test_client_context_manager(self, mock_config):
        """Test client as async context manager"""
        async with MerakiClient() as client:
            assert client.session is not None
        
        # Session should be closed after context
        # Note: We can't easily test session.close() was called due to mocking

    @pytest.mark.asyncio
    async def test_get_headers_without_mock(self, meraki_client):
        """Test header generation without mock mode"""
        meraki_client.use_mock = False
        meraki_client.api_key = 'test_api_key'
        
        headers = meraki_client._get_headers()
        assert headers['Content-Type'] == 'application/json'
        assert headers['Accept'] == 'application/json'
        assert headers['X-Cisco-Meraki-API-Key'] == 'test_api_key'

    @pytest.mark.asyncio
    async def test_get_headers_with_mock(self, meraki_client):
        """Test header generation with mock mode"""
        meraki_client.use_mock = True
        meraki_client.api_key = 'test_api_key'
        
        headers = meraki_client._get_headers()
        assert headers['Content-Type'] == 'application/json'
        assert headers['Accept'] == 'application/json'
        assert 'X-Cisco-Meraki-API-Key' not in headers

    @pytest.mark.asyncio
    async def test_request_success(self, meraki_client, mock_aiohttp_response):
        """Test successful API request"""
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(return_value=mock_aiohttp_response)
        
        result = await meraki_client._request('GET', '/test')
        
        assert result == {"success": True}
        meraki_client.session.request.assert_called_once()

    @pytest.mark.asyncio
    async def test_request_404_not_found(self, meraki_client):
        """Test API request with 404 response"""
        mock_response = MagicMock()
        mock_response.status = 404
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(return_value=mock_response)
        
        result = await meraki_client._request('GET', '/nonexistent')
        
        assert result == {}  # 404 should return empty dict

    @pytest.mark.asyncio
    async def test_request_error_response(self, meraki_client):
        """Test API request with error response"""
        mock_response = MagicMock()
        mock_response.status = 500
        mock_response.text = AsyncMock(return_value="Internal Server Error")
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(return_value=mock_response)
        
        result = await meraki_client._request('GET', '/error')
        
        assert "error" in result
        assert "500" in result["error"]

    @pytest.mark.asyncio
    async def test_request_timeout(self, meraki_client):
        """Test API request with timeout"""
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(side_effect=asyncio.TimeoutError())
        
        result = await meraki_client._request('GET', '/slow')
        
        assert "error" in result
        assert "Request timeout" in result["error"]

    @pytest.mark.asyncio
    async def test_request_network_error(self, meraki_client):
        """Test API request with network error"""
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(side_effect=Exception("Network error"))
        
        result = await meraki_client._request('GET', '/network-error')
        
        assert "error" in result
        assert "Network error" in result["error"]

    @pytest.mark.asyncio
    async def test_get_organizations(self, meraki_client, mock_meraki_data):
        """Test get_organizations method"""
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(
            return_value=MagicMock(status=200, json=AsyncMock(return_value=mock_meraki_data["organizations"]))
        )
        
        result = await meraki_client.get_organizations()
        
        assert result == mock_meraki_data["organizations"]
        meraki_client.session.request.assert_called_once_with(
            'GET', 'http://127.0.0.1:8000/organizations'
        )

    @pytest.mark.asyncio
    async def test_get_organization_networks(self, meraki_client, mock_meraki_data):
        """Test get_organization_networks method"""
        meraki_client.organization_id = '123456'
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(
            return_value=MagicMock(status=200, json=AsyncMock(return_value=mock_meraki_data["networks"]))
        )
        
        result = await meraki_client.get_organization_networks()
        
        assert result == mock_meraki_data["networks"]
        meraki_client.session.request.assert_called_once_with(
            'GET', 'http://127.0.0.1:8000/organizations/123456/networks'
        )

    @pytest.mark.asyncio
    async def test_get_organization_networks_with_custom_id(self, meraki_client, mock_meraki_data):
        """Test get_organization_networks with custom organization ID"""
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(
            return_value=MagicMock(status=200, json=AsyncMock(return_value=mock_meraki_data["networks"]))
        )
        
        result = await meraki_client.get_organization_networks('789012')
        
        assert result == mock_meraki_data["networks"]
        meraki_client.session.request.assert_called_once_with(
            'GET', 'http://127.0.0.1:8000/organizations/789012/networks'
        )

    @pytest.mark.asyncio
    async def test_get_organization_networks_missing_org_id(self, meraki_client):
        """Test get_organization_networks without organization ID"""
        meraki_client.organization_id = ''
        result = await meraki_client.get_organization_networks()
        
        assert "error" in result
        assert "Organization ID required" in result["error"]

    @pytest.mark.asyncio
    async def test_update_uplink(self, meraki_client, sample_uplink_data):
        """Test update_uplink method"""
        meraki_client.serial = 'Q2XX-TEST-SERIAL'
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(
            return_value=MagicMock(status=200, json=AsyncMock(return_value={"success": True}))
        )
        
        result = await meraki_client.update_uplink('Q2XX-TEST-SERIAL', 'wan2')
        
        assert result == {"success": True}
        meraki_client.session.request.assert_called_once_with(
            'PUT', 'http://127.0.0.1:8000/devices/Q2XX-TEST-SERIAL/appliance/uplink',
            json={"uplink": "wan2"}
        )

    @pytest.mark.asyncio
    async def test_update_uplink_missing_serial(self, meraki_client):
        """Test update_uplink without serial number"""
        meraki_client.serial = ''
        result = await meraki_client.update_uplink('', 'wan2')
        
        assert "error" in result
        assert "Device serial required" in result["error"]

    @pytest.mark.asyncio
    async def test_update_network_settings(self, meraki_client, mock_meraki_data):
        """Test update_network_settings method"""
        meraki_client.network_id = 'L_TEST_NETWORK_123'
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(
            return_value=MagicMock(status=200, json=AsyncMock(return_value={"success": True}))
        )
        
        settings = {"subnet": "192.168.1.0/24"}
        result = await meraki_client.update_network_settings('L_TEST_NETWORK_123', settings)
        
        assert result == {"success": True}
        meraki_client.session.request.assert_called_once_with(
            'PUT', 'http://127.0.0.1:8000/networks/L_TEST_NETWORK_123/appliance/settings',
            json=settings
        )

    @pytest.mark.asyncio
    async def test_get_network_traffic(self, meraki_client, mock_meraki_data):
        """Test get_network_traffic method"""
        meraki_client.network_id = 'L_TEST_NETWORK_123'
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(
            return_value=MagicMock(status=200, json=AsyncMock(return_value=mock_meraki_data["traffic"]))
        )
        
        result = await meraki_client.get_network_traffic()
        
        assert result == mock_meraki_data["traffic"]
        meraki_client.session.request.assert_called_once_with(
            'GET', 'http://127.0.0.1:8000/networks/L_TEST_NETWORK_123/traffic'
        )

    @pytest.mark.asyncio
    async def test_get_network_vpn_stats(self, meraki_client, mock_meraki_data):
        """Test get_network_vpn_stats method"""
        meraki_client.network_id = 'L_TEST_NETWORK_123'
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(
            return_value=MagicMock(status=200, json=AsyncMock(return_value=mock_meraki_data["vpn_stats"]))
        )
        
        result = await meraki_client.get_network_vpn_stats()
        
        assert result == mock_meraki_data["vpn_stats"]
        meraki_client.session.request.assert_called_once_with(
            'GET', 'http://127.0.0.1:8000/networks/L_TEST_NETWORK_123/vpnStats'
        )

    @pytest.mark.asyncio
    async def test_get_network_events(self, meraki_client, mock_meraki_data):
        """Test get_network_events method"""
        meraki_client.network_id = 'L_TEST_NETWORK_123'
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(
            return_value=MagicMock(status=200, json=AsyncMock(return_value=mock_meraki_data["events"]))
        )
        
        result = await meraki_client.get_network_events()
        
        assert result == mock_meraki_data["events"]
        meraki_client.session.request.assert_called_once_with(
            'GET', 'http://127.0.0.1:8000/networks/L_TEST_NETWORK_123/events'
        )

    @pytest.mark.asyncio
    async def test_get_network_clients(self, meraki_client, mock_meraki_data):
        """Test get_network_clients method"""
        meraki_client.network_id = 'L_TEST_NETWORK_123'
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(
            return_value=MagicMock(status=200, json=AsyncMock(return_value=mock_meraki_data["clients"]))
        )
        
        result = await meraki_client.get_network_clients()
        
        assert result == mock_meraki_data["clients"]
        meraki_client.session.request.assert_called_once_with(
            'GET', 'http://127.0.0.1:8000/networks/L_TEST_NETWORK_123/clients'
        )

    @pytest.mark.asyncio
    async def test_get_device_loss_and_latency_history(self, meraki_client, mock_meraki_data):
        """Test get_device_loss_and_latency_history method"""
        meraki_client.serial = 'Q2XX-TEST-SERIAL'
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(
            return_value=MagicMock(status=200, json=AsyncMock(return_value=mock_meraki_data["device_latency"]))
        )
        
        result = await meraki_client.get_device_loss_and_latency_history()
        
        assert result == mock_meraki_data["device_latency"]
        meraki_client.session.request.assert_called_once_with(
            'GET', 'http://127.0.0.1:8000/devices/Q2XX-TEST-SERIAL/lossAndLatencyHistory'
        )

    @pytest.mark.asyncio
    async def test_create_organization_network(self, meraki_client, sample_network_config):
        """Test create_organization_network method"""
        meraki_client.organization_id = '123456'
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(
            return_value=MagicMock(status=200, json=AsyncMock(return_value={"id": "L_NEW_NETWORK"}))
        )
        
        result = await meraki_client.create_organization_network('123456', sample_network_config)
        
        assert result == {"id": "L_NEW_NETWORK"}
        meraki_client.session.request.assert_called_once_with(
            'POST', 'http://127.0.0.1:8000/organizations/123456/networks',
            json=sample_network_config
        )

    @pytest.mark.asyncio
    async def test_get_network_access_control_lists(self, meraki_client, mock_meraki_data):
        """Test get_network_access_control_lists method"""
        meraki_client.network_id = 'L_TEST_NETWORK_123'
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(
            return_value=MagicMock(status=200, json=AsyncMock(return_value=mock_meraki_data["access_control_lists"]))
        )
        
        result = await meraki_client.get_network_access_control_lists()
        
        assert result == mock_meraki_data["access_control_lists"]
        meraki_client.session.request.assert_called_once_with(
            'GET', 'http://127.0.0.1:8000/networks/L_TEST_NETWORK_123/appliance/firewall/l3FirewallRules'
        )

    @pytest.mark.asyncio
    async def test_update_network_access_control_lists(self, meraki_client):
        """Test update_network_access_control_lists method"""
        meraki_client.network_id = 'L_TEST_NETWORK_123'
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(
            return_value=MagicMock(status=200, json=AsyncMock(return_value={"success": True}))
        )
        
        rules = [{"policy": "allow", "protocol": "tcp"}]
        result = await meraki_client.update_network_access_control_lists('L_TEST_NETWORK_123', rules)
        
        assert result == {"success": True}
        meraki_client.session.request.assert_called_once_with(
            'PUT', 'http://127.0.0.1:8000/networks/L_TEST_NETWORK_123/appliance/firewall/l3FirewallRules',
            json={"rules": rules}
        )

    @pytest.mark.asyncio
    async def test_close_method(self, meraki_client):
        """Test close method"""
        mock_session = MagicMock()
        mock_session.close = AsyncMock()
        meraki_client.session = mock_session
        
        await meraki_client.close()
        
        mock_session.close.assert_called_once()
        assert meraki_client.session is None

    @pytest.mark.asyncio
    async def test_multiple_requests_with_session_reuse(self, meraki_client, mock_meraki_data):
        """Test that session is reused across multiple requests"""
        await meraki_client.initialize()
        
        # Mock multiple successful responses
        meraki_client.session.request = AsyncMock(
            return_value=MagicMock(status=200, json=AsyncMock(return_value=mock_meraki_data["organizations"]))
        )
        
        # Make multiple requests
        result1 = await meraki_client.get_organizations()
        result2 = await meraki_client.get_organizations()
        
        # Session should be the same and reused
        assert meraki_client.session is not None
        assert result1 == mock_meraki_data["organizations"]
        assert result2 == mock_meraki_data["organizations"]
        assert meraki_client.session.request.call_count == 2

    @pytest.mark.asyncio
    async def test_request_with_custom_timeout(self, meraki_client):
        """Test request with custom timeout configuration"""
        # Test that timeout is properly set in session
        await meraki_client.initialize()
        
        # Check that session was created with timeout
        assert meraki_client.session is not None

    @pytest.mark.asyncio
    async def test_base_url_construction(self, meraki_client):
        """Test that base URLs are correctly constructed"""
        meraki_client.base_url = 'https://api.meraki.com/api/v1'
        
        # Mock session to capture the URL
        meraki_client.session = MagicMock()
        meraki_client.session.request = AsyncMock(
            return_value=MagicMock(status=200, json=AsyncMock(return_value=[]))
        )
        
        await meraki_client.get_organizations()
        
        # Verify the full URL was constructed correctly
        call_args = meraki_client.session.request.call_args
        assert call_args[0][1] == 'https://api.meraki.com/api/v1/organizations'