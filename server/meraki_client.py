#!/usr/bin/env python3
"""
Cisco Meraki API Client
Handles communication with Meraki API or mock server
"""

import os
import json
import aiohttp
import asyncio
from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)


class MerakiClient:
    """Cisco Meraki API client with mock support"""
    
    def __init__(self):
        self.api_key = os.getenv('MERAKI_API_KEY', '')
        self.base_url = os.getenv('BASE_URL', 'https://api.meraki.com/api/v1')
        self.network_id = os.getenv('NETWORK_ID', '')
        self.organization_id = os.getenv('ORGANIZATION_ID', '')
        self.serial = os.getenv('SERIAL', '')
        self.use_mock = os.getenv('USE_MOCK', 'false').lower() == 'true'
        
        # HTTP session
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        """Async context manager entry"""
        await self.initialize()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()
    
    async def initialize(self):
        """Initialize HTTP session"""
        if not self.session:
            timeout = aiohttp.ClientTimeout(total=30)
            self.session = aiohttp.ClientSession(timeout=timeout)
    
    async def close(self):
        """Close HTTP session"""
        if self.session:
            await self.session.close()
            self.session = None
    
    def _get_headers(self) -> Dict[str, str]:
        """Get request headers"""
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        if not self.use_mock:
            headers['X-Cisco-Meraki-API-Key'] = self.api_key
        
        return headers
    
    async def _request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make HTTP request to Meraki API"""
        if not self.session:
            await self.initialize()
        
        url = f"{self.base_url}{endpoint}"
        headers = self._get_headers()
        
        try:
            async with self.session.request(
                method, url, headers=headers, **kwargs
            ) as response:
                
                if response.status == 200:
                    return await response.json()
                elif response.status == 404:
                    return {}  # Not found is acceptable
                else:
                    error_text = await response.text()
                    logger.error(f"API error {response.status}: {error_text}")
                    return {"error": f"HTTP {response.status}: {error_text}"}
                    
        except asyncio.TimeoutError:
            logger.error(f"Request timeout for {url}")
            return {"error": "Request timeout"}
        except Exception as e:
            logger.error(f"Request failed for {url}: {e}")
            return {"error": str(e)}
    
    async def get_organizations(self) -> List[Dict[str, Any]]:
        """Get organizations"""
        return await self._request('GET', '/organizations')
    
    async def get_organization_networks(self, org_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get organization networks"""
        org_id = org_id or self.organization_id
        if not org_id:
            return {"error": "Organization ID required"}
        return await self._request('GET', f'/organizations/{org_id}/networks')
    
    async def get_organization_uplinks_statuses(self, org_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get organization uplink statuses"""
        org_id = org_id or self.organization_id
        if not org_id:
            return {"error": "Organization ID required"}
        return await self._request('GET', f'/organizations/{org_id}/uplinks/statuses')
    
    async def get_network_settings(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get network appliance settings"""
        network_id = network_id or self.network_id
        if not network_id:
            return {"error": "Network ID required"}
        return await self._request('GET', f'/networks/{network_id}/appliance/settings')
    
    async def update_network_settings(self, network_id: Optional[str], settings: Dict[str, Any]) -> Dict[str, Any]:
        """Update network appliance settings"""
        network_id = network_id or self.network_id
        if not network_id:
            return {"error": "Network ID required"}
        return await self._request('PUT', f'/networks/{network_id}/appliance/settings', json=settings)
    
    async def get_network_traffic(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get network traffic data"""
        network_id = network_id or self.network_id
        if not network_id:
            return {"error": "Network ID required"}
        return await self._request('GET', f'/networks/{network_id}/traffic')
    
    async def get_network_vpn_stats(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get network VPN statistics"""
        network_id = network_id or self.network_id
        if not network_id:
            return {"error": "Network ID required"}
        return await self._request('GET', f'/networks/{network_id}/vpnStats')
    
    async def get_network_events(self, network_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get network events"""
        network_id = network_id or self.network_id
        if not network_id:
            return {"error": "Network ID required"}
        return await self._request('GET', f'/networks/{network_id}/events')
    
    async def get_network_clients(self, network_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get network clients"""
        network_id = network_id or self.network_id
        if not network_id:
            return {"error": "Network ID required"}
        return await self._request('GET', f'/networks/{network_id}/clients')
    
    async def get_device_loss_and_latency_history(self, serial: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get device loss and latency history"""
        serial = serial or self.serial
        if not serial:
            return {"error": "Device serial required"}
        return await self._request('GET', f'/devices/{serial}/lossAndLatencyHistory')
    
    async def update_uplink(self, serial: Optional[str], uplink: str) -> Dict[str, Any]:
        """Update device uplink"""
        serial = serial or self.serial
        if not serial:
            return {"error": "Device serial required"}
        
        data = {"uplink": uplink}
        return await self._request('PUT', f'/devices/{serial}/appliance/uplink', json=data)
    
    async def get_connectivity_monitoring_destinations(self, network_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get connectivity monitoring destinations"""
        network_id = network_id or self.network_id
        if not network_id:
            return {"error": "Network ID required"}
        return await self._request('GET', f'/networks/{network_id}/appliance/connectivityMonitoring/destinations')
    
    async def update_connectivity_monitoring_destinations(self, network_id: Optional[str], destinations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Update connectivity monitoring destinations"""
        network_id = network_id or self.network_id
        if not network_id:
            return {"error": "Network ID required"}
        return await self._request('PUT', f'/networks/{network_id}/appliance/connectivityMonitoring/destinations', json=destinations)
    
    async def get_network_group_policies(self, network_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get network group policies"""
        network_id = network_id or self.network_id
        if not network_id:
            return {"error": "Network ID required"}
        return await self._request('GET', f'/networks/{network_id}/groupPolicies')
    
    async def update_network_group_policy(self, network_id: Optional[str], group_policy_id: str, policy: Dict[str, Any]) -> Dict[str, Any]:
        """Update network group policy"""
        network_id = network_id or self.network_id
        if not network_id:
            return {"error": "Network ID required"}
        return await self._request('PUT', f'/networks/{network_id}/groupPolicies/{group_policy_id}', json=policy)
    
    async def get_network_access_control_lists(self, network_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get network access control lists"""
        network_id = network_id or self.network_id
        if not network_id:
            return {"error": "Network ID required"}
        return await self._request('GET', f'/networks/{network_id}/appliance/firewall/l3FirewallRules')
    
    async def update_network_access_control_lists(self, network_id: Optional[str], rules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Update network access control lists"""
        network_id = network_id or self.network_id
        if not network_id:
            return {"error": "Network ID required"}
        return await self._request('PUT', f'/networks/{network_id}/appliance/firewall/l3FirewallRules', json={"rules": rules})
    
    async def get_organization_login_security(self, org_id: Optional[str] = None) -> Dict[str, Any]:
        """Get organization login security settings"""
        org_id = org_id or self.organization_id
        if not org_id:
            return {"error": "Organization ID required"}
        return await self._request('GET', f'/organizations/{org_id}/loginSecurity')
    
    async def update_organization_login_security(self, org_id: Optional[str], settings: Dict[str, Any]) -> Dict[str, Any]:
        """Update organization login security settings"""
        org_id = org_id or self.organization_id
        if not org_id:
            return {"error": "Organization ID required"}
        return await self._request('PUT', f'/organizations/{org_id}/loginSecurity', json=settings)
    
    async def get_network_security_intrusion(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get network security intrusion settings"""
        network_id = network_id or self.network_id
        if not network_id:
            return {"error": "Network ID required"}
        return await self._request('GET', f'/networks/{network_id}/security/intrusion')
    
    async def update_network_security_intrusion(self, network_id: Optional[str], settings: Dict[str, Any]) -> Dict[str, Any]:
        """Update network security intrusion settings"""
        network_id = network_id or self.network_id
        if not network_id:
            return {"error": "Network ID required"}
        return await self._request('PUT', f'/networks/{network_id}/security/intrusion', json=settings)
    
    async def create_network_appliance_settings(self, network_id: Optional[str], settings: Dict[str, Any]) -> Dict[str, Any]:
        """Create network appliance settings"""
        network_id = network_id or self.network_id
        if not network_id:
            return {"error": "Network ID required"}
        return await self._request('POST', f'/networks/{network_id}/appliance/settings', json=settings)
    
    async def create_network_wireless_settings(self, network_id: Optional[str], settings: Dict[str, Any]) -> Dict[str, Any]:
        """Create network wireless settings"""
        network_id = network_id or self.network_id
        if not network_id:
            return {"error": "Network ID required"}
        return await self._request('POST', f'/networks/{network_id}/wireless/settings', json=settings)
    
    async def update_appliance_settings(self, serial: Optional[str], settings: Dict[str, Any]) -> Dict[str, Any]:
        """Update appliance settings"""
        serial = serial or self.serial
        if not serial:
            return {"error": "Device serial required"}
        return await self._request('PUT', f'/devices/{serial}/appliance/settings', json=settings)
    
    async def create_organization_network(self, org_id: Optional[str], network_config: Dict[str, Any]) -> Dict[str, Any]:
        """Create organization network"""
        org_id = org_id or self.organization_id
        if not org_id:
            return {"error": "Organization ID required"}
        return await self._request('POST', f'/organizations/{org_id}/networks', json=network_config)