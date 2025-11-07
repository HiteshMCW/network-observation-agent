#!/usr/bin/env python3
"""
Configuration management for the Intelligent Network Orchestration Agent
"""

import os
from typing import Dict, Any, Optional
from dotenv import load_dotenv


class Config:
    """Centralized configuration management"""
    
    def __init__(self):
        load_dotenv()
        self.validate_config()
    
    def validate_config(self):
        """Validate required configuration"""
        required_vars = ['GEMINI_API_KEY', 'MERAKI_API_KEY', 'NETWORK_ID', 'ORGANIZATION_ID']
        missing_vars = [var for var in required_vars if not os.getenv(var)]
        
        if missing_vars and not self.use_mock:
            raise ValueError(f"Missing required environment variables: {missing_vars}")
    
    @property
    def gemini_api_key(self) -> str:
        return os.getenv('GEMINI_API_KEY', '')
    
    @property
    def meraki_api_key(self) -> str:
        return os.getenv('MERAKI_API_KEY', '')
    
    @property
    def network_id(self) -> str:
        return os.getenv('NETWORK_ID', '')
    
    @property
    def organization_id(self) -> str:
        return os.getenv('ORGANIZATION_ID', '')
    
    @property
    def serial(self) -> str:
        return os.getenv('SERIAL', '')
    
    @property
    def use_mock(self) -> bool:
        return os.getenv('USE_MOCK', 'false').lower() == 'true'
    
    @property
    def mock_base_url(self) -> str:
        return os.getenv('MOCK_BASE_URL', 'http://127.0.0.1:8000')
    
    @property
    def base_url(self) -> str:
        if self.use_mock:
            return self.mock_base_url
        return os.getenv('BASE_URL', 'https://api.meraki.com/api/v1')
    
    @property
    def llm_model(self) -> str:
        return os.getenv('LLM_MODEL', 'gemini-2.5-flash')
    
    @property
    def llm_temperature(self) -> float:
        return float(os.getenv('LLM_TEMPERATURE', '0.1'))
    
    @property
    def llm_max_tokens(self) -> int:
        return int(os.getenv('LLM_MAX_TOKENS', '512'))
    
    @property
    def timespan(self) -> int:
        return int(os.getenv('TIMESPAN', '86400'))
    
    def get_mcp_config(self) -> Dict[str, Any]:
        """Get MCP server configuration"""
        return {
            "mcpServers": {
                "meraki": {
                    "command": "python",
                    "args": ["server/meraki_server.py"],
                    "env": {
                        "MERAKI_API_KEY": self.meraki_api_key,
                        "NETWORK_ID": self.network_id,
                        "ORGANIZATION_ID": self.organization_id,
                        "USE_MOCK": str(self.use_mock).lower(),
                        "BASE_URL": self.base_url,
                        "SERIAL": self.serial
                    }
                }
            }
        }


# Global config instance
config = Config()