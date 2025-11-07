#!/usr/bin/env python3
"""
MCP Server for Cisco Meraki Network Management
Provides MCP tools for network monitoring and automation
"""

import asyncio
import json
import logging
import os
import sys
from typing import Dict, Any, Optional, List
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions, Server
from mcp.types import (
    Resource, Tool, TextContent, ImageContent, EmbeddedResource,
    LoggingLevel, CallToolRequest, EmptyResult
)
from server.meraki_client import MerakiClient

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("meraki-server")


class MerakiMCPServer:
    """MCP Server for Meraki Network Management"""
    
    def __init__(self):
        self.server = Server("meraki-server")
        self.meraki_client: Optional[MerakiClient] = None
        self.setup_handlers()
    
    def setup_handlers(self):
        """Setup MCP server handlers"""
        
        @self.server.list_tools()
        async def handle_list_tools() -> List[Tool]:
            """List available tools"""
            return [
                # Monitoring Tools
                Tool(
                    name="get_organizations",
                    description="Get all organizations",
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                Tool(
                    name="get_organization_networks",
                    description="Get networks for an organization",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "organizationId": {
                                "type": "string",
                                "description": "Organization ID (optional, uses config default)"
                            }
                        }
                    }
                ),
                Tool(
                    name="get_organization_uplinks_statuses",
                    description="Get uplink statuses for all networks in organization",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "organizationId": {
                                "type": "string",
                                "description": "Organization ID (optional, uses config default)"
                            }
                        }
                    }
                ),
                Tool(
                    name="get_network_settings",
                    description="Get appliance settings for a network",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "networkId": {
                                "type": "string",
                                "description": "Network ID (optional, uses config default)"
                            }
                        }
                    }
                ),
                Tool(
                    name="get_network_traffic",
                    description="Get traffic data for a network",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "networkId": {
                                "type": "string",
                                "description": "Network ID (optional, uses config default)"
                            }
                        }
                    }
                ),
                Tool(
                    name="get_network_vpn_stats",
                    description="Get VPN statistics for a network",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "networkId": {
                                "type": "string",
                                "description": "Network ID (optional, uses config default)"
                            }
                        }
                    }
                ),
                Tool(
                    name="get_network_events",
                    description="Get recent events for a network",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "networkId": {
                                "type": "string",
                                "description": "Network ID (optional, uses config default)"
                            }
                        }
                    }
                ),
                Tool(
                    name="get_network_clients",
                    description="Get clients connected to a network",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "networkId": {
                                "type": "string",
                                "description": "Network ID (optional, uses config default)"
                            }
                        }
                    }
                ),
                Tool(
                    name="get_device_loss_and_latency_history",
                    description="Get loss and latency history for a device",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "serial": {
                                "type": "string",
                                "description": "Device serial number (optional, uses config default)"
                            }
                        }
                    }
                ),
                Tool(
                    name="get_connectivity_monitoring_destinations",
                    description="Get connectivity monitoring destinations",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "networkId": {
                                "type": "string",
                                "description": "Network ID (optional, uses config default)"
                            }
                        }
                    }
                ),
                Tool(
                    name="get_network_group_policies",
                    description="Get group policies for a network",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "networkId": {
                                "type": "string",
                                "description": "Network ID (optional, uses config default)"
                            }
                        }
                    }
                ),
                Tool(
                    name="get_network_access_control_lists",
                    description="Get access control lists (firewall rules)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "networkId": {
                                "type": "string",
                                "description": "Network ID (optional, uses config default)"
                            }
                        }
                    }
                ),
                Tool(
                    name="get_organization_login_security",
                    description="Get organization login security settings",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "organizationId": {
                                "type": "string",
                                "description": "Organization ID (optional, uses config default)"
                            }
                        }
                    }
                ),
                Tool(
                    name="get_network_security_intrusion",
                    description="Get network security intrusion settings",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "networkId": {
                                "type": "string",
                                "description": "Network ID (optional, uses config default)"
                            }
                        }
                    }
                ),
                
                # Automation Tools
                Tool(
                    name="update_network_settings",
                    description="Update network appliance settings",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "networkId": {
                                "type": "string",
                                "description": "Network ID (optional, uses config default)"
                            },
                            "settings": {
                                "type": "object",
                                "description": "Settings object to update"
                            }
                        },
                        "required": ["settings"]
                    }
                ),
                Tool(
                    name="update_uplink",
                    description="Update device uplink (CORE UPLINK TOOL)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "serial": {
                                "type": "string",
                                "description": "Device serial number (optional, uses config default)"
                            },
                            "uplink": {
                                "type": "string",
                                "description": "Target uplink (wan1, wan2, wan3, wan4)",
                                "enum": ["wan1", "wan2", "wan3", "wan4"]
                            }
                        },
                        "required": ["uplink"]
                    }
                ),
                Tool(
                    name="update_appliance_settings",
                    description="Update appliance settings for a device",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "serial": {
                                "type": "string",
                                "description": "Device serial number (optional, uses config default)"
                            },
                            "settings": {
                                "type": "object",
                                "description": "Settings object to update"
                            }
                        },
                        "required": ["settings"]
                    }
                ),
                Tool(
                    name="create_network_appliance_settings",
                    description="Create network appliance settings",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "networkId": {
                                "type": "string",
                                "description": "Network ID (optional, uses config default)"
                            },
                            "settings": {
                                "type": "object",
                                "description": "Settings object to create"
                            }
                        },
                        "required": ["settings"]
                    }
                ),
                Tool(
                    name="create_network_wireless_settings",
                    description="Create network wireless settings",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "networkId": {
                                "type": "string",
                                "description": "Network ID (optional, uses config default)"
                            },
                            "settings": {
                                "type": "object",
                                "description": "Wireless settings object to create"
                            }
                        },
                        "required": ["settings"]
                    }
                ),
                Tool(
                    name="update_network_group_policy",
                    description="Update network group policy",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "networkId": {
                                "type": "string",
                                "description": "Network ID (optional, uses config default)"
                            },
                            "groupPolicyId": {
                                "type": "string",
                                "description": "Group policy ID"
                            },
                            "policy": {
                                "type": "object",
                                "description": "Policy object to update"
                            }
                        },
                        "required": ["groupPolicyId", "policy"]
                    }
                ),
                Tool(
                    name="create_organization_network",
                    description="Create a new network in organization",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "organizationId": {
                                "type": "string",
                                "description": "Organization ID (optional, uses config default)"
                            },
                            "networkConfig": {
                                "type": "object",
                                "description": "Network configuration object"
                            }
                        },
                        "required": ["networkConfig"]
                    }
                ),
                Tool(
                    name="update_connectivity_monitoring_destinations",
                    description="Update connectivity monitoring destinations",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "networkId": {
                                "type": "string",
                                "description": "Network ID (optional, uses config default)"
                            },
                            "destinations": {
                                "type": "array",
                                "description": "List of monitoring destinations"
                            }
                        },
                        "required": ["destinations"]
                    }
                ),
                Tool(
                    name="update_network_access_control_lists",
                    description="Update network access control lists (firewall rules)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "networkId": {
                                "type": "string",
                                "description": "Network ID (optional, uses config default)"
                            },
                            "rules": {
                                "type": "array",
                                "description": "List of firewall rules"
                            }
                        },
                        "required": ["rules"]
                    }
                ),
                Tool(
                    name="update_organization_login_security",
                    description="Update organization login security settings",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "organizationId": {
                                "type": "string",
                                "description": "Organization ID (optional, uses config default)"
                            },
                            "settings": {
                                "type": "object",
                                "description": "Login security settings"
                            }
                        },
                        "required": ["settings"]
                    }
                ),
                Tool(
                    name="update_network_security_intrusion",
                    description="Update network security intrusion settings",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "networkId": {
                                "type": "string",
                                "description": "Network ID (optional, uses config default)"
                            },
                            "settings": {
                                "type": "object",
                                "description": "Intrusion detection settings"
                            }
                        },
                        "required": ["settings"]
                    }
                )
            ]
        
        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool calls"""
            if not self.meraki_client:
                self.meraki_client = MerakiClient()
                await self.meraki_client.initialize()
            
            try:
                # Route to appropriate method
                if name.startswith("get_"):
                    result = await self._handle_get_method(name, arguments)
                elif name.startswith("update_"):
                    result = await self._handle_update_method(name, arguments)
                elif name.startswith("create_"):
                    result = await self._handle_create_method(name, arguments)
                else:
                    result = {"error": f"Unknown tool: {name}"}
                
                return [TextContent(type="text", text=json.dumps(result, indent=2))]
                
            except Exception as e:
                logger.error(f"Error executing {name}: {e}")
                return [TextContent(type="text", text=json.dumps({"error": str(e)}, indent=2))]
    
    async def _handle_get_method(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Handle GET method calls"""
        method_name = name.replace("get_", "")
        
        # Extract common parameters
        network_id = arguments.get("networkId")
        organization_id = arguments.get("organizationId")
        serial = arguments.get("serial")
        
        # Route to appropriate client method
        if method_name == "organizations":
            return await self.meraki_client.get_organizations()
        elif method_name == "organization_networks":
            return await self.meraki_client.get_organization_networks(organization_id)
        elif method_name == "organization_uplinks_statuses":
            return await self.meraki_client.get_organization_uplinks_statuses(organization_id)
        elif method_name == "network_settings":
            return await self.meraki_client.get_network_settings(network_id)
        elif method_name == "network_traffic":
            return await self.meraki_client.get_network_traffic(network_id)
        elif method_name == "network_vpn_stats":
            return await self.meraki_client.get_network_vpn_stats(network_id)
        elif method_name == "network_events":
            return await self.meraki_client.get_network_events(network_id)
        elif method_name == "network_clients":
            return await self.meraki_client.get_network_clients(network_id)
        elif method_name == "device_loss_and_latency_history":
            return await self.meraki_client.get_device_loss_and_latency_history(serial)
        elif method_name == "connectivity_monitoring_destinations":
            return await self.meraki_client.get_connectivity_monitoring_destinations(network_id)
        elif method_name == "network_group_policies":
            return await self.meraki_client.get_network_group_policies(network_id)
        elif method_name == "network_access_control_lists":
            return await self.meraki_client.get_network_access_control_lists(network_id)
        elif method_name == "organization_login_security":
            return await self.meraki_client.get_organization_login_security(organization_id)
        elif method_name == "network_security_intrusion":
            return await self.meraki_client.get_network_security_intrusion(network_id)
        else:
            return {"error": f"Unknown get method: {method_name}"}
    
    async def _handle_update_method(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Handle UPDATE method calls"""
        method_name = name.replace("update_", "")
        
        # Extract common parameters
        network_id = arguments.get("networkId")
        organization_id = arguments.get("organizationId")
        serial = arguments.get("serial")
        
        # Route to appropriate client method
        if method_name == "network_settings":
            settings = arguments.get("settings", {})
            return await self.meraki_client.update_network_settings(network_id, settings)
        elif method_name == "uplink":
            uplink = arguments.get("uplink")
            return await self.meraki_client.update_uplink(serial, uplink)
        elif method_name == "appliance_settings":
            settings = arguments.get("settings", {})
            return await self.meraki_client.update_appliance_settings(serial, settings)
        elif method_name == "network_group_policy":
            group_policy_id = arguments.get("groupPolicyId")
            policy = arguments.get("policy", {})
            return await self.meraki_client.update_network_group_policy(network_id, group_policy_id, policy)
        elif method_name == "connectivity_monitoring_destinations":
            destinations = arguments.get("destinations", [])
            return await self.meraki_client.update_connectivity_monitoring_destinations(network_id, destinations)
        elif method_name == "network_access_control_lists":
            rules = arguments.get("rules", [])
            return await self.meraki_client.update_network_access_control_lists(network_id, rules)
        elif method_name == "organization_login_security":
            settings = arguments.get("settings", {})
            return await self.meraki_client.update_organization_login_security(organization_id, settings)
        elif method_name == "network_security_intrusion":
            settings = arguments.get("settings", {})
            return await self.meraki_client.update_network_security_intrusion(network_id, settings)
        else:
            return {"error": f"Unknown update method: {method_name}"}
    
    async def _handle_create_method(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Handle CREATE method calls"""
        method_name = name.replace("create_", "")
        
        # Extract common parameters
        network_id = arguments.get("networkId")
        organization_id = arguments.get("organizationId")
        
        # Route to appropriate client method
        if method_name == "network_appliance_settings":
            settings = arguments.get("settings", {})
            return await self.meraki_client.create_network_appliance_settings(network_id, settings)
        elif method_name == "network_wireless_settings":
            settings = arguments.get("settings", {})
            return await self.meraki_client.create_network_wireless_settings(network_id, settings)
        elif method_name == "organization_network":
            network_config = arguments.get("networkConfig", {})
            return await self.meraki_client.create_organization_network(organization_id, network_config)
        else:
            return {"error": f"Unknown create method: {method_name}"}
    
    async def run(self):
        """Run the MCP server"""
        # Use stdio transport
        from mcp.server.stdio import stdio_server
        
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="meraki-server",
                    server_version="1.0.0",
                    capabilities=self.server.get_capabilities(
                        notification_options=NotificationOptions(),
                        experimental_capabilities={}
                    )
                )
            )


async def main():
    """Main entry point"""
    server = MerakiMCPServer()
    
    try:
        await server.run()
    except KeyboardInterrupt:
        logger.info("Server shutdown requested")
    except Exception as e:
        logger.error(f"Server error: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())