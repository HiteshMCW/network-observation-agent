#!/usr/bin/env python3
"""
Mock Meraki API Server
Provides realistic test data for development and testing
"""

import json
import asyncio
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import uvicorn

app = FastAPI(title="Mock Meraki API Server", version="1.0.0")

# Load mock data
mock_data_path = Path(__file__).parent.parent / "mock_data" / "comprehensive_api_data.json"
with open(mock_data_path, 'r') as f:
    mock_data = json.load(f)


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Mock Meraki API Server", "status": "running"}


@app.get("/api/v1/organizations")
async def get_organizations():
    """Mock organizations endpoint"""
    return JSONResponse(content=mock_data["organizations"])


@app.get("/api/v1/organizations/{organization_id}/networks")
async def get_organization_networks(organization_id: str):
    """Mock organization networks endpoint"""
    return JSONResponse(content=mock_data["networks"])


@app.get("/api/v1/organizations/{organization_id}/uplinks/statuses")
async def get_organization_uplinks_statuses(organization_id: str):
    """Mock uplink statuses endpoint"""
    # Simulate device distribution across WANs
    base_uplinks = mock_data["uplink_statuses"]
    uplinks_with_devices = []
    
    # Add device count information
    wan_devices = {
        "wan1": 25,  # Overloaded
        "wan2": 15,  # Normal
        "wan3": 18,  # Normal
        "wan4": 12   # Normal
    }
    
    for i, uplink in enumerate(base_uplinks):
        modified_uplink = uplink.copy()
        if i < len(wan_devices):
            # Add device count
            wan_name = uplink["uplink"]
            if wan_name in wan_devices:
                modified_uplink["deviceCount"] = wan_devices[wan_name]
        
        # Simulate some status variations
        if i == 0 and i < 2:  # Make first WAN occasionally down for testing
            import random
            if random.random() < 0.2:  # 20% chance of being down
                modified_uplink["status"] = "down"
        
        uplinks_with_devices.append(modified_uplink)
    
    return JSONResponse(content=uplinks_with_devices)


@app.get("/api/v1/networks/{network_id}/appliance/settings")
async def get_network_appliance_settings(network_id: str):
    """Mock network settings endpoint"""
    settings = mock_data["network_settings"].copy()
    
    # Add latency data for testing
    import random
    latency_data = {
        "latencyHistory": [
            {"timestamp": "2024-01-01T10:00:00Z", "wan1": random.randint(5, 15), "wan2": random.randint(20, 40), "wan3": random.randint(60, 80), "wan4": random.randint(100, 150)},
            {"timestamp": "2024-01-01T11:00:00Z", "wan1": random.randint(8, 18), "wan2": random.randint(25, 45), "wan3": random.randint(70, 90), "wan4": random.randint(120, 170)}
        ]
    }
    settings.update(latency_data)
    
    return JSONResponse(content=settings)


@app.put("/api/v1/networks/{network_id}/appliance/settings")
async def update_network_appliance_settings(network_id: str, settings: dict):
    """Mock update network settings endpoint"""
    # Simulate creating WAN3 if needed
    if "wan3" in settings:
        print(f"Creating WAN3 with settings: {settings['wan3']}")
    
    return JSONResponse(content={"success": True, "updatedSettings": settings})


@app.get("/api/v1/networks/{network_id}/traffic")
async def get_network_traffic(network_id: str):
    """Mock network traffic endpoint"""
    return JSONResponse(content=mock_data["traffic"])


@app.get("/api/v1/networks/{network_id}/vpnStats")
async def get_network_vpn_stats(network_id: str):
    """Mock VPN stats endpoint"""
    return JSONResponse(content=mock_data["vpn_stats"])


@app.get("/api/v1/networks/{network_id}/events")
async def get_network_events(network_id: str):
    """Mock network events endpoint"""
    return JSONResponse(content=mock_data["events"])


@app.get("/api/v1/networks/{network_id}/clients")
async def get_network_clients(network_id: str):
    """Mock network clients endpoint"""
    return JSONResponse(content=mock_data["clients"])


@app.get("/api/v1/devices/{serial}/lossAndLatencyHistory")
async def get_device_loss_and_latency_history(serial: str):
    """Mock device latency history endpoint"""
    return JSONResponse(content=mock_data["device_latency"])


@app.put("/api/v1/devices/{serial}/appliance/uplink")
async def update_device_uplink(serial: str, uplink_data: dict):
    """Mock update device uplink endpoint"""
    uplink = uplink_data.get("uplink")
    print(f"Mock: Rerouting device {serial} to {uplink}")
    
    # Simulate success response
    return JSONResponse(content={
        "success": True,
        "serial": serial,
        "uplink": uplink,
        "message": f"Device {serial} successfully rerouted to {uplink}"
    })


@app.get("/api/v1/networks/{network_id}/appliance/connectivityMonitoring/destinations")
async def get_connectivity_monitoring_destinations(network_id: str):
    """Mock connectivity monitoring destinations endpoint"""
    return JSONResponse(content=mock_data["connectivity_destinations"])


@app.put("/api/v1/networks/{network_id}/appliance/connectivityMonitoring/destinations")
async def update_connectivity_monitoring_destinations(network_id: str, destinations: list):
    """Mock update connectivity monitoring destinations endpoint"""
    return JSONResponse(content={"success": True, "destinations": destinations})


@app.get("/api/v1/networks/{network_id}/groupPolicies")
async def get_network_group_policies(network_id: str):
    """Mock group policies endpoint"""
    return JSONResponse(content=mock_data["group_policies"])


@app.put("/api/v1/networks/{network_id}/groupPolicies/{group_policy_id}")
async def update_network_group_policy(network_id: str, group_policy_id: str, policy: dict):
    """Mock update group policy endpoint"""
    return JSONResponse(content={"success": True, "groupPolicyId": group_policy_id, "policy": policy})


@app.get("/api/v1/networks/{network_id}/appliance/firewall/l3FirewallRules")
async def get_network_access_control_lists(network_id: str):
    """Mock access control lists endpoint"""
    return JSONResponse(content=mock_data["access_control_lists"])


@app.put("/api/v1/networks/{network_id}/appliance/firewall/l3FirewallRules")
async def update_network_access_control_lists(network_id: str, rules_data: dict):
    """Mock update access control lists endpoint"""
    rules = rules_data.get("rules", [])
    return JSONResponse(content={"success": True, "rules": rules})


@app.get("/api/v1/organizations/{organization_id}/loginSecurity")
async def get_organization_login_security(organization_id: str):
    """Mock organization login security endpoint"""
    return JSONResponse(content=mock_data["login_security"])


@app.put("/api/v1/organizations/{organization_id}/loginSecurity")
async def update_organization_login_security(organization_id: str, settings: dict):
    """Mock update organization login security endpoint"""
    return JSONResponse(content={"success": True, "settings": settings})


@app.get("/api/v1/networks/{network_id}/security/intrusion")
async def get_network_security_intrusion(network_id: str):
    """Mock security intrusion endpoint"""
    return JSONResponse(content=mock_data["security_intrusion"])


@app.put("/api/v1/networks/{network_id}/security/intrusion")
async def update_network_security_intrusion(network_id: str, settings: dict):
    """Mock update security intrusion endpoint"""
    return JSONResponse(content={"success": True, "settings": settings})


@app.post("/api/v1/networks/{network_id}/appliance/settings")
async def create_network_appliance_settings(network_id: str, settings: dict):
    """Mock create network appliance settings endpoint"""
    return JSONResponse(content={"success": True, "createdSettings": settings})


@app.post("/api/v1/networks/{network_id}/wireless/settings")
async def create_network_wireless_settings(network_id: str, settings: dict):
    """Mock create network wireless settings endpoint"""
    return JSONResponse(content={"success": True, "createdSettings": settings})


@app.put("/api/v1/devices/{serial}/appliance/settings")
async def update_appliance_settings(serial: str, settings: dict):
    """Mock update appliance settings endpoint"""
    return JSONResponse(content={"success": True, "serial": serial, "settings": settings})


@app.post("/api/v1/organizations/{organization_id}/networks")
async def create_organization_network(organization_id: str, network_config: dict):
    """Mock create organization network endpoint"""
    new_network = {
        "id": "L_" + str(hash(str(network_config)) % 1000000000),
        "name": network_config.get("name", "New Network"),
        "organizationId": organization_id,
        "type": network_config.get("type", "combined"),
        "tags": network_config.get("tags", []),
        "timeZone": network_config.get("timeZone", "America/Los_Angeles")
    }
    return JSONResponse(content=new_network)


def run_mock_server():
    """Run the mock server"""
    print("Starting Mock Meraki API Server on http://127.0.0.1:8000")
    print("Available endpoints:")
    print("  GET  /api/v1/organizations")
    print("  GET  /api/v1/organizations/{org_id}/networks")
    print("  GET  /api/v1/organizations/{org_id}/uplinks/statuses")
    print("  GET  /api/v1/networks/{network_id}/appliance/settings")
    print("  PUT  /api/v1/networks/{network_id}/appliance/settings")
    print("  PUT  /api/v1/devices/{serial}/appliance/uplink")
    print("  ...and more")
    
    uvicorn.run(app, host="127.0.0.1", port=8000)


if __name__ == "__main__":
    run_mock_server()