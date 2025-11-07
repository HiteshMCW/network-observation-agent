#!/usr/bin/env python3
"""
Pytest configuration and fixtures for the Network Orchestration Agent test suite
"""

import asyncio
import json
import os
import pytest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch
from typing import Dict, Any, Generator

# Add project root to path
import sys
sys.path.append(str(Path(__file__).parent.parent))

from config import Config
from server.meraki_client import MerakiClient


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files."""
    temp_dir = tempfile.mkdtemp()
    yield Path(temp_dir)
    shutil.rmtree(temp_dir)


@pytest.fixture
def mock_config(temp_dir):
    """Create a mock configuration for testing."""
    env_vars = {
        'GEMINI_API_KEY': 'test_gemini_key_12345',
        'MERAKI_API_KEY': 'test_meraki_key_67890',
        'NETWORK_ID': 'L_TEST_NETWORK_123',
        'ORGANIZATION_ID': '123456',
        'SERIAL': 'Q2XX-TEST-SERIAL',
        'USE_MOCK': 'true',
        'MOCK_BASE_URL': 'http://127.0.0.1:8000',
        'BASE_URL': 'http://127.0.0.1:8000',
        'LLM_MODEL': 'gemini-2.5-flash',
        'LLM_TEMPERATURE': '0.1',
        'LLM_MAX_TOKENS': '512',
        'TIMESPAN': '86400'
    }
    
    # Create a temporary .env file
    env_file = temp_dir / '.env'
    with open(env_file, 'w') as f:
        for key, value in env_vars.items():
            f.write(f"{key}={value}\n")
    
    # Mock environment variables
    with patch.dict(os.environ, env_vars):
        yield env_vars


@pytest.fixture
def config_instance(mock_config):
    """Create a Config instance for testing."""
    with patch('config.load_dotenv'):
        return Config()


@pytest.fixture
def mock_meraki_data():
    """Mock Meraki API response data."""
    return {
        "organizations": [
            {
                "id": "123456",
                "name": "Test Organization",
                "url": "https://n123.meraki.com/Test-Organization/o/123456/manage/organization/overview",
                "api": {"enabled": True}
            }
        ],
        "networks": [
            {
                "id": "L_TEST_NETWORK_123",
                "name": "Test Network",
                "organizationId": "123456",
                "type": "combined",
                "tags": ["test"],
                "timeZone": "America/Los_Angeles"
            }
        ],
        "uplink_statuses": [
            {
                "networkId": "L_TEST_NETWORK_123",
                "serial": "Q2XX-TEST-SERIAL",
                "uplink": "wan1",
                "status": "active",
                "ip": "192.168.1.1",
                "deviceCount": 25
            },
            {
                "networkId": "L_TEST_NETWORK_123",
                "serial": "Q2XX-TEST-SERIAL",
                "uplink": "wan2",
                "status": "active",
                "ip": "192.168.2.1",
                "deviceCount": 15
            }
        ],
        "network_settings": {
            "subnet": "192.168.1.0/24",
            "gatewayIp": "192.168.1.1",
            "dns1": "8.8.8.8",
            "dns2": "8.8.4.4",
            "wan1": {"redundancyMode": "primary", "enabled": True},
            "wan2": {"redundancyMode": "backup", "enabled": True}
        },
        "traffic": {
            "applications": [
                {
                    "application": "Netflix",
                    "destination": "Netflix",
                    "protocol": "tcp",
                    "port": "443",
                    "recv": 1500000000,
                    "sent": 500000000
                }
            ],
            "clients": [
                {
                    "mac": "00:11:22:33:44:55",
                    "ip": "192.168.1.100",
                    "hostname": "test-client",
                    "recv": 500000000,
                    "sent": 100000000
                }
            ]
        },
        "vpn_stats": {
            "users": [
                {
                    "username": "testuser",
                    "status": "connected",
                    "loginTime": "2024-01-01T10:00:00Z",
                    "clientIp": "192.168.1.100"
                }
            ]
        },
        "events": [
            {
                "id": "12345",
                "networkId": "L_TEST_NETWORK_123",
                "deviceSerial": "Q2XX-TEST-SERIAL",
                "occurredAt": "2024-01-01T10:00:00Z",
                "eventType": "vpn_connection",
                "description": "VPN connection established",
                "category": "VPN"
            }
        ],
        "clients": [
            {
                "id": "12345678",
                "mac": "00:11:22:33:44:55",
                "description": "Test Client",
                "ip": "192.168.1.100",
                "vlan": 1,
                "status": "Online"
            }
        ],
        "device_latency": [
            {
                "ts": "2024-01-01T10:00:00Z",
                "lossPercent": 0.1,
                "latencyMs": 10.5
            },
            {
                "ts": "2024-01-01T11:00:00Z",
                "lossPercent": 0.0,
                "latencyMs": 8.2
            }
        ],
        "group_policies": [
            {
                "groupPolicyId": "1",
                "name": "Default",
                "assignedVLANIds": [1],
                "bandwidth": {"limits": {"down": 10000, "up": 5000}}
            }
        ],
        "access_control_lists": [
            {
                "comment": "Allow all outbound traffic",
                "policy": "allow",
                "protocol": "tcp",
                "destPort": "Any",
                "destCidr": "Any",
                "srcPort": "Any",
                "srcCidr": "Any"
            }
        ],
        "login_security": {
            "enforceStrongPasswords": True,
            "twoFactorAuthEnabled": True,
            "sessionTimeoutMinutes": 480
        },
        "security_intrusion": {
            "mode": "detection",
            "rules": [
                {
                    "ruleId": "1",
                    "signature": "ET DROP",
                    "message": "Suspicious activity detected",
                    "action": "log"
                }
            ]
        }
    }


@pytest.fixture
def mock_aiohttp_response():
    """Create a mock aiohttp response."""
    mock_response = MagicMock()
    mock_response.status = 200
    mock_response.json = AsyncMock(return_value={"success": True})
    mock_response.text = AsyncMock(return_value="Success")
    return mock_response


@pytest.fixture
def mock_meraki_client(mock_aiohttp_response):
    """Create a mock MerakiClient."""
    client = MerakiClient()
    client.session = MagicMock()
    client.session.request = AsyncMock(return_value=mock_aiohttp_response)
    return client


@pytest.fixture
def policy_file_content():
    """Sample policy file content."""
    return """
NETWORK REROUTING UPLINK POLICIES
================================

1. WAN CAPACITY POLICY
   - Each WAN can handle maximum 20 devices
   - When a WAN exceeds 20 devices, reroute ONLY excess devices
   - Excess = devices beyond the 20-device limit

2. DOWN WAN POLICY
   - When a WAN is down (status != "active"):
     * Only reroute EXCESS devices (beyond 20)
     * Keep first 20 devices on the down WAN
     * Move excess to available WANs

3. WAN CREATION POLICY
   - If ALL WANs exceed 20 devices:
     * Create WAN3 (or next available WAN)
     * Reroute excess devices to new WAN

4. DEVICE DISTRIBUTION
   - Always distribute excess devices EQUALLY across available WANs
   - Round-robin distribution for fairness
"""


@pytest.fixture
def latency_policy_content():
    """Sample latency policy content."""
    return """
latency_thresholds:
  critical: 150  # ms
  high: 100      # ms
  medium: 70     # ms
  low: 0         # ms

rerouting_rules:
  critical: 3    # Use 3 WANs
  high: 2        # Use 2 WANs
  medium: 2      # Use 2 WANs
  low: 0         # No action
"""


@pytest.fixture
def sample_network_config():
    """Sample network configuration."""
    return {
        "name": "Test Network",
        "type": "combined",
        "tags": ["test", "automation"],
        "timeZone": "America/Los_Angeles",
        "productTypes": ["appliance", "switch", "wireless"]
    }


@pytest.fixture
def sample_uplink_data():
    """Sample uplink data for testing."""
    return {
        "networkId": "L_TEST_NETWORK_123",
        "serial": "Q2XX-TEST-SERIAL",
        "uplink": "wan2"
    }


@pytest.fixture
def error_responses():
    """Various error responses for testing."""
    return {
        "404_not_found": {"error": "Resource not found"},
        "401_unauthorized": {"error": "Unauthorized access"},
        "429_rate_limit": {"error": "Rate limit exceeded"},
        "503_service_unavailable": {"error": "Service unavailable"},
        "timeout_error": {"error": "Request timeout"},
        "network_error": {"error": "Network connection failed"}
    }


@pytest.fixture
def performance_test_data():
    """Data for performance testing."""
    return {
        "large_network": {
            "networks": [{"id": f"L_NETWORK_{i}", "name": f"Network {i}"} for i in range(100)],
            "devices": [{"serial": f"Q2XX-DEV-{i:04d}", "uplink": f"wan{(i%4)+1}"} for i in range(500)],
            "clients": [{"mac": f"00:11:22:33:{i//256:02x}:{i%256:02x}"} for i in range(1000)]
        },
        "stress_requests": 1000,
        "concurrent_users": 50
    }


@pytest.fixture
def mock_llm_response():
    """Mock LLM response for testing."""
    return {
        "content": """
**Analysis:**
Network analysis completed successfully. Found 2 devices exceeding policy limits.

**Decision:**
Reroute excess devices from WAN1 to WAN2.

**Reasoning:**
WAN1 has 25 devices (5 over limit), WAN2 has 15 devices (under limit). 
Following policy to distribute excess devices equally.
        """,
        "usage_metadata": {
            "prompt_token_count": 100,
            "candidates_token_count": 150,
            "total_token_count": 250
        }
    }


# Async test helpers
@pytest.fixture
def async_test_runner():
    """Helper for running async tests."""
    async def run_async_test(test_func, *args, **kwargs):
        return await test_func(*args, **kwargs)
    return run_async_test


# Test data generators
@pytest.fixture
def test_data_generator():
    """Generate test data dynamically."""
    
    def generate_networks(count=10):
        return [
            {
                "id": f"L_NETWORK_{i:04d}",
                "name": f"Test Network {i}",
                "organizationId": "123456",
                "type": "combined"
            }
            for i in range(count)
        ]
    
    def generate_devices(count=50):
        return [
            {
                "serial": f"Q2XX-DEV-{i:04d}",
                "networkId": f"L_NETWORK_{(i%10):04d}",
                "uplink": f"wan{(i%4)+1}",
                "status": "active" if i % 10 != 0 else "down"
            }
            for i in range(count)
        ]
    
    def generate_clients(count=200):
        return [
            {
                "id": str(i),
                "mac": f"00:11:22:33:{i//256:02x}:{i%256:02x}",
                "ip": f"192.168.{i//256+1}.{i%256}",
                "status": "Online" if i % 20 != 0 else "Offline"
            }
            for i in range(count)
        ]
    
    return {
        "networks": generate_networks,
        "devices": generate_devices,
        "clients": generate_clients
    }


# Mock server fixtures
@pytest.fixture
def mock_server_responses():
    """Pre-configured mock server responses."""
    return {
        "health_check": {"status": "ok", "timestamp": "2024-01-01T00:00:00Z"},
        "api_test": {"message": "API is working", "version": "1.0.0"},
        "error_simulation": {
            "mode": "simulate_errors",
            "errors": ["timeout", "rate_limit", "server_error"]
        }
    }


# Environment fixtures
@pytest.fixture
def test_environments():
    """Different test environment configurations."""
    return {
        "development": {
            "USE_MOCK": "true",
            "LLM_TEMPERATURE": "0.2",
            "LOG_LEVEL": "DEBUG"
        },
        "staging": {
            "USE_MOCK": "false",
            "LLM_TEMPERATURE": "0.1",
            "LOG_LEVEL": "INFO"
        },
        "production": {
            "USE_MOCK": "false",
            "LLM_TEMPERATURE": "0.0",
            "LOG_LEVEL": "WARNING"
        }
    }