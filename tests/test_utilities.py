#!/usr/bin/env python3
"""
Test utilities and helper functions for the Network Orchestration Agent test suite
"""

import asyncio
import json
import time
import logging
from typing import Dict, Any, List, Optional, Callable
from pathlib import Path
import tempfile
import subprocess
import socket
from contextlib import asynccontextmanager
from unittest.mock import MagicMock, AsyncMock

# Configure test logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MockResponse:
    """Mock HTTP response for testing"""
    
    def __init__(self, status: int = 200, json_data: Dict[str, Any] = None, text: str = ""):
        self.status = status
        self._json_data = json_data or {}
        self._text = text
    
    async def json(self):
        return self._json_data
    
    async def text(self):
        return self._text


class TestDataGenerator:
    """Generate test data for various scenarios"""
    
    @staticmethod
    def generate_organizations(count: int = 5) -> List[Dict[str, Any]]:
        """Generate organization data"""
        return [
            {
                "id": f"{123456 + i}",
                "name": f"Test Organization {i + 1}",
                "url": f"https://n123.meraki.com/Test-Organization-{i+1}/o/{123456+i}/manage/organization/overview",
                "api": {"enabled": True}
            }
            for i in range(count)
        ]
    
    @staticmethod
    def generate_networks(org_id: str, count: int = 10) -> List[Dict[str, Any]]:
        """Generate network data"""
        return [
            {
                "id": f"L_NETWORK_{i:04d}",
                "name": f"Test Network {i + 1}",
                "organizationId": org_id,
                "type": "combined",
                "tags": ["test", "automation"],
                "timeZone": "America/Los_Angeles"
            }
            for i in range(count)
        ]
    
    @staticmethod
    def generate_devices(network_id: str, count: int = 50) -> List[Dict[str, Any]]:
        """Generate device data"""
        wan_types = ["wan1", "wan2", "wan3", "wan4"]
        statuses = ["active", "active", "down", "active"]  # 25% chance of being down
        
        return [
            {
                "serial": f"Q2XX-DEV-{i:04d}",
                "networkId": network_id,
                "uplink": wan_types[i % len(wan_types)],
                "status": statuses[i % len(statuses)],
                "ip": f"192.168.{i//254 + 1}.{i%254 + 1}",
                "deviceCount": 15 + (i % 20)  # 15-35 devices per uplink
            }
            for i in range(count)
        ]
    
    @staticmethod
    def generate_clients(network_id: str, count: int = 200) -> List[Dict[str, Any]]:
        """Generate client data"""
        return [
            {
                "id": str(10000000 + i),
                "mac": f"00:11:22:33:{i//256:02x}:{i%256:02x}",
                "description": f"Test Client {i + 1}",
                "ip": f"192.168.{i//254 + 1}.{i%254 + 1}",
                "vlan": (i % 10) + 1,
                "status": "Online" if i % 20 != 0 else "Offline",
                "usage": {
                    "sent": (i * 1000000) % 1000000000,
                    "recv": (i * 5000000) % 2000000000
                }
            }
            for i in range(count)
        ]
    
    @staticmethod
    def generate_traffic_data(count: int = 20) -> List[Dict[str, Any]]:
        """Generate traffic data"""
        applications = ["Netflix", "YouTube", "HTTP", "HTTPS", "DNS", "Gaming", "VoIP"]
        
        return [
            {
                "application": applications[i % len(applications)],
                "destination": f"dest-{i}.example.com",
                "protocol": "tcp" if i % 2 == 0 else "udp",
                "port": [80, 443, 53, 8080][i % 4],
                "recv": (i * 50000000) % 2000000000,
                "sent": (i * 10000000) % 500000000
            }
            for i in range(count)
        ]


class PerformanceMonitor:
    """Monitor performance during tests"""
    
    def __init__(self):
        self.start_time = None
        self.checkpoints = []
    
    def start(self):
        """Start performance monitoring"""
        self.start_time = time.time()
        self.checkpoints = []
        logger.info("Performance monitoring started")
    
    def checkpoint(self, name: str):
        """Add a performance checkpoint"""
        if self.start_time is None:
            self.start()
        
        current_time = time.time()
        elapsed = current_time - self.start_time
        self.checkpoints.append({
            'name': name,
            'elapsed': elapsed,
            'timestamp': current_time
        })
        logger.info(f"Checkpoint '{name}': {elapsed:.4f}s")
    
    def get_elapsed(self) -> float:
        """Get total elapsed time"""
        if self.start_time is None:
            return 0.0
        return time.time() - self.start_time
    
    def get_report(self) -> Dict[str, Any]:
        """Get performance report"""
        if not self.checkpoints:
            return {"total_time": self.get_elapsed()}
        
        report = {
            "total_time": self.get_elapsed(),
            "checkpoints": self.checkpoints,
            "intervals": []
        }
        
        # Calculate intervals between checkpoints
        for i in range(1, len(self.checkpoints)):
            prev = self.checkpoints[i-1]
            curr = self.checkpoints[i]
            report["intervals"].append({
                "from": prev['name'],
                "to": curr['name'],
                "duration": curr['elapsed'] - prev['elapsed']
            })
        
        return report


class ServerManager:
    """Manage test servers"""
    
    def __init__(self):
        self.servers = {}
    
    async def start_mock_server(self, port: int = 8000) -> subprocess.Popen:
        """Start mock server"""
        try:
            # Check if port is available
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.bind(('127.0.0.1', port))
            sock.close()
            
            # Start server
            server_path = Path(__file__).parent.parent / "server" / "mock_server.py"
            process = subprocess.Popen(
                ["python", str(server_path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Wait for server to start
            await asyncio.sleep(2)
            
            # Verify server is running
            if process.poll() is None:
                self.servers[port] = process
                logger.info(f"Mock server started on port {port}")
                return process
            else:
                raise Exception("Mock server failed to start")
                
        except OSError as e:
            if e.errno == 48:  # Address already in use
                logger.warning(f"Port {port} already in use, assuming server is running")
                return None
            raise
    
    async def stop_mock_server(self, port: int = 8000):
        """Stop mock server"""
        if port in self.servers:
            process = self.servers[port]
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            
            del self.servers[port]
            logger.info(f"Mock server stopped on port {port}")
    
    async def cleanup(self):
        """Stop all servers"""
        for port in list(self.servers.keys()):
            await self.stop_mock_server(port)


@asynccontextmanager
async def temporary_env_vars(env_vars: Dict[str, str]):
    """Context manager for temporary environment variables"""
    import os
    original_vars = {}
    
    # Set temporary variables
    for key, value in env_vars.items():
        original_vars[key] = os.environ.get(key)
        os.environ[key] = value
    
    try:
        yield
    finally:
        # Restore original variables
        for key, original_value in original_vars.items():
            if original_value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = original_value


@asynccontextmanager
async def temporary_policy_file(content: str, filename: str = "policy.txt"):
    """Context manager for temporary policy file"""
    with tempfile.NamedTemporaryFile(mode='w', suffix=filename, delete=False) as f:
        f.write(content)
        temp_path = Path(f.name)
    
    try:
        yield temp_path
    finally:
        temp_path.unlink(missing_ok=True)


class AsyncMockContext:
    """Create async mock context managers"""
    
    def __init__(self, return_value=None, side_effect=None):
        self.return_value = return_value
        self.side_effect = side_effect
        self.enter_called = False
        self.exit_called = False
    
    async def __aenter__(self):
        self.enter_called = True
        if self.side_effect:
            if asyncio.iscoroutine(self.side_effect):
                return await self.side_effect
            return self.side_effect
        return self.return_value
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        self.exit_called = True


def create_mock_mcp_client():
    """Create a comprehensive mock MCP client"""
    mock_client = MagicMock()
    mock_client.list_tools = AsyncMock(return_value=[
        MagicMock(name="get_organizations", description="Get organizations"),
        MagicMock(name="get_organization_networks", description="Get organization networks"),
        MagicMock(name="get_network_settings", description="Get network settings"),
        MagicMock(name="get_network_traffic", description="Get network traffic"),
        MagicMock(name="get_network_vpn_stats", description="Get VPN stats"),
        MagicMock(name="get_network_events", description="Get network events"),
        MagicMock(name="get_network_clients", description="Get network clients"),
        MagicMock(name="get_device_loss_and_latency_history", description="Get device latency"),
        MagicMock(name="get_connectivity_monitoring_destinations", description="Get connectivity monitoring"),
        MagicMock(name="get_network_group_policies", description="Get group policies"),
        MagicMock(name="get_network_access_control_lists", description="Get ACLs"),
        MagicMock(name="get_organization_login_security", description="Get login security"),
        MagicMock(name="get_network_security_intrusion", description="Get intrusion detection"),
        MagicMock(name="update_uplink", description="Update uplink"),
        MagicMock(name="update_network_settings", description="Update network settings"),
        MagicMock(name="update_appliance_settings", description="Update appliance settings"),
        MagicMock(name="create_network_appliance_settings", description="Create appliance settings"),
        MagicMock(name="create_network_wireless_settings", description="Create wireless settings"),
        MagicMock(name="update_network_group_policy", description="Update group policy"),
        MagicMock(name="create_organization_network", description="Create network"),
        MagicMock(name="update_connectivity_monitoring_destinations", description="Update monitoring"),
        MagicMock(name="update_network_access_control_lists", description="Update ACLs"),
        MagicMock(name="update_organization_login_security", description="Update login security"),
        MagicMock(name="update_network_security_intrusion", description="Update intrusion detection")
    ])
    mock_client.close_all_sessions = AsyncMock()
    mock_client.from_config_file = MagicMock(return_value=mock_client)
    return mock_client


def create_mock_llm():
    """Create a mock LLM with realistic responses"""
    mock_llm = MagicMock()
    
    def create_response(content: str):
        mock_response = MagicMock()
        mock_response.content = content
        return mock_response
    
    mock_llm.invoke = AsyncMock(side_effect=lambda prompt: create_response("LLM response"))
    return mock_llm


def create_mock_mcp_agent():
    """Create a mock MCP agent"""
    mock_agent = MagicMock()
    mock_agent.run = AsyncMock(return_value="Agent execution complete")
    mock_agent.clear_conversation_history = MagicMock()
    return mock_agent


def assert_valid_json_response(response_data: Any):
    """Assert that response data is valid JSON-serializable"""
    try:
        json_str = json.dumps(response_data)
        parsed = json.loads(json_str)
        assert parsed is not None
    except (TypeError, ValueError) as e:
        raise AssertionError(f"Invalid JSON response: {e}")


def assert_response_format(response: str, required_sections: List[str] = None):
    """Assert that response follows expected format"""
    if required_sections is None:
        required_sections = ["Analysis:", "Decision:", "Reasoning:"]
    
    for section in required_sections:
        assert section in response, f"Response missing required section: {section}"


class TestDatabase:
    """Simple test database for tracking test state"""
    
    def __init__(self):
        self.data = {}
    
    def set(self, key: str, value: Any):
        """Set a value"""
        self.data[key] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a value"""
        return self.data.get(key, default)
    
    def increment(self, key: str, amount: int = 1) -> int:
        """Increment a counter"""
        current = self.get(key, 0)
        new_value = current + amount
        self.set(key, new_value)
        return new_value
    
    def clear(self):
        """Clear all data"""
        self.data.clear()


# Global test database instance
test_db = TestDatabase()


def run_with_retry(func: Callable, max_retries: int = 3, delay: float = 1.0):
    """Run a function with retry logic"""
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            logger.warning(f"Attempt {attempt + 1} failed: {e}. Retrying in {delay}s...")
            time.sleep(delay)


async def run_with_retry_async(func: Callable, max_retries: int = 3, delay: float = 1.0):
    """Run an async function with retry logic"""
    for attempt in range(max_retries):
        try:
            return await func()
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            logger.warning(f"Attempt {attempt + 1} failed: {e}. Retrying in {delay}s...")
            await asyncio.sleep(delay)


def create_test_scenarios():
    """Create predefined test scenarios"""
    return {
        "healthy_network": {
            "description": "Fully functional network with no issues",
            "organizations": TestDataGenerator.generate_organizations(1),
            "networks": TestDataGenerator.generate_networks("123456", 3),
            "devices": TestDataGenerator.generate_devices("L_NETWORK_0001", 20),
            "clients": TestDataGenerator.generate_clients("L_NETWORK_0001", 100),
            "expected_actions": 0
        },
        "overloaded_wan": {
            "description": "Network with overloaded WAN requiring rerouting",
            "organizations": TestDataGenerator.generate_organizations(1),
            "networks": TestDataGenerator.generate_networks("123456", 1),
            "devices": [
                {"serial": "Q2XX-DEV-0001", "uplink": "wan1", "deviceCount": 25},
                {"serial": "Q2XX-DEV-0002", "uplink": "wan2", "deviceCount": 15}
            ],
            "clients": TestDataGenerator.generate_clients("L_NETWORK_0001", 50),
            "expected_actions": 5  # Reroute 5 devices from WAN1 to WAN2
        },
        "security_issues": {
            "description": "Network with security vulnerabilities",
            "organizations": TestDataGenerator.generate_organizations(1),
            "networks": TestDataGenerator.generate_networks("123456", 1),
            "devices": TestDataGenerator.generate_devices("L_NETWORK_0001", 10),
            "clients": TestDataGenerator.generate_clients("L_NETWORK_0001", 30),
            "security_issues": [
                {"type": "weak_password", "severity": "high"},
                {"type": "no_2fa", "severity": "medium"}
            ],
            "expected_actions": 2
        },
        "performance_issues": {
            "description": "Network with performance problems",
            "organizations": TestDataGenerator.generate_organizations(1),
            "networks": TestDataGenerator.generate_networks("123456", 1),
            "devices": TestDataGenerator.generate_devices("L_NETWORK_0001", 15),
            "clients": TestDataGenerator.generate_clients("L_NETWORK_0001", 40),
            "performance_issues": [
                {"type": "high_latency", "value": 150},
                {"type": "packet_loss", "value": 2.5}
            ],
            "expected_actions": 2
        }
    }


# Export commonly used test utilities
__all__ = [
    'MockResponse',
    'TestDataGenerator', 
    'PerformanceMonitor',
    'ServerManager',
    'temporary_env_vars',
    'temporary_policy_file',
    'AsyncMockContext',
    'create_mock_mcp_client',
    'create_mock_llm',
    'create_mock_mcp_agent',
    'assert_valid_json_response',
    'assert_response_format',
    'TestDatabase',
    'test_db',
    'run_with_retry',
    'run_with_retry_async',
    'create_test_scenarios'
]