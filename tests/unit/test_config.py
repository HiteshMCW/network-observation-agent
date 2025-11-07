#!/usr/bin/env python3
"""
Unit tests for configuration management
"""

import os
import pytest
from unittest.mock import patch, MagicMock
from pathlib import Path

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from config import Config


class TestConfig:
    """Test suite for Config class"""

    def test_config_initialization_with_valid_env(self, mock_config):
        """Test config initialization with valid environment variables"""
        config = Config()
        
        assert config.gemini_api_key == 'test_gemini_key_12345'
        assert config.meraki_api_key == 'test_meraki_key_67890'
        assert config.network_id == 'L_TEST_NETWORK_123'
        assert config.organization_id == '123456'
        assert config.serial == 'Q2XX-TEST-SERIAL'
        assert config.use_mock is True
        assert config.base_url == 'http://127.0.0.1:8000'
        assert config.llm_model == 'gemini-2.5-flash'
        assert config.llm_temperature == 0.1
        assert config.llm_max_tokens == 512
        assert config.timespan == 86400

    def test_config_without_mock(self):
        """Test config without mock mode"""
        env_vars = {
            'GEMINI_API_KEY': 'test_key',
            'MERAKI_API_KEY': 'test_key',
            'NETWORK_ID': 'L_123',
            'ORGANIZATION_ID': '123',
            'USE_MOCK': 'false',
            'BASE_URL': 'https://api.meraki.com/api/v1'
        }
        
        with patch.dict(os.environ, env_vars):
            with patch('config.load_dotenv'):
                config = Config()
                assert config.use_mock is False
                assert config.base_url == 'https://api.meraki.com/api/v1'

    def test_config_validation_missing_required_vars(self):
        """Test config validation with missing required variables"""
        env_vars = {
            'GEMINI_API_KEY': 'test_key',
            'MERAKI_API_KEY': 'test_key',
            # Missing NETWORK_ID and ORGANIZATION_ID
            'USE_MOCK': 'false'
        }
        
        with patch.dict(os.environ, env_vars, clear=True):
            with patch('config.load_dotenv'):
                with pytest.raises(ValueError, match="Missing required environment variables"):
                    Config()

    def test_config_validation_with_mock_no_required_vars(self):
        """Test config validation with mock mode (no required vars needed)"""
        env_vars = {
            'USE_MOCK': 'true',
            'BASE_URL': 'http://127.0.0.1:8000'
        }
        
        with patch.dict(os.environ, env_vars, clear=True):
            with patch('config.load_dotenv'):
                config = Config()  # Should not raise error
                assert config.use_mock is True

    def test_config_property_defaults(self):
        """Test config property defaults when environment variables are missing"""
        env_vars = {'USE_MOCK': 'true'}  # Only mock mode enabled
        
        with patch.dict(os.environ, env_vars, clear=True):
            with patch('config.load_dotenv'):
                config = Config()
                
                assert config.gemini_api_key == ''
                assert config.meraki_api_key == ''
                assert config.network_id == ''
                assert config.organization_id == ''
                assert config.serial == ''
                assert config.mock_base_url == 'http://127.0.0.1:8000'
                assert config.llm_model == 'gemini-2.5-flash'
                assert config.llm_temperature == 0.1
                assert config.llm_max_tokens == 512
                assert config.timespan == 86400

    def test_config_type_conversions(self):
        """Test proper type conversions for configuration values"""
        env_vars = {
            'USE_MOCK': 'true',
            'LLM_TEMPERATURE': '0.3',
            'LLM_MAX_TOKENS': '1024',
            'TIMESPAN': '3600'
        }
        
        with patch.dict(os.environ, env_vars, clear=True):
            with patch('config.load_dotenv'):
                config = Config()
                
                assert isinstance(config.use_mock, bool)
                assert isinstance(config.llm_temperature, float)
                assert isinstance(config.llm_max_tokens, int)
                assert isinstance(config.timespan, int)
                
                assert config.llm_temperature == 0.3
                assert config.llm_max_tokens == 1024
                assert config.timespan == 3600

    def test_config_mcp_config_generation(self, mock_config):
        """Test MCP configuration generation"""
        config = Config()
        mcp_config = config.get_mcp_config()
        
        assert 'mcpServers' in mcp_config
        assert 'meraki' in mcp_config['mcpServers']
        
        meraki_config = mcp_config['mcpServers']['meraki']
        assert meraki_config['command'] == 'python'
        assert 'server/meraki_server.py' in meraki_config['args']
        assert 'env' in meraki_config
        
        env_vars = meraki_config['env']
        assert env_vars['MERAKI_API_KEY'] == 'test_meraki_key_67890'
        assert env_vars['NETWORK_ID'] == 'L_TEST_NETWORK_123'
        assert env_vars['ORGANIZATION_ID'] == '123456'
        assert env_vars['USE_MOCK'] == 'true'

    def test_config_boolean_parsing(self):
        """Test various boolean string values"""
        test_cases = [
            ('true', True),
            ('True', True),
            ('TRUE', True),
            ('1', True),
            ('false', False),
            ('False', False),
            ('FALSE', False),
            ('0', False),
            ('invalid', False),
            ('', False)
        ]
        
        for value, expected in test_cases:
            env_vars = {
                'USE_MOCK': value,
                'GEMINI_API_KEY': 'test_key',
                'MERAKI_API_KEY': 'test_key',
                'NETWORK_ID': 'L_123',
                'ORGANIZATION_ID': '123'
            }
            
            with patch.dict(os.environ, env_vars, clear=True):
                with patch('config.load_dotenv'):
                    config = Config()
                    assert config.use_mock == expected, f"Failed for value: {value}"

    def test_config_numeric_edge_cases(self):
        """Test numeric configuration edge cases"""
        env_vars = {
            'USE_MOCK': 'true',
            'LLM_TEMPERATURE': '0.0',
            'LLM_MAX_TOKENS': '0',
            'TIMESPAN': '-1'  # Invalid negative value
        }
        
        with patch.dict(os.environ, env_vars, clear=True):
            with patch('config.load_dotenv'):
                config = Config()
                
                assert config.llm_temperature == 0.0
                assert config.llm_max_tokens == 0
                # Negative values should still be converted (validation is separate)
                assert config.timespan == -1

    @pytest.mark.parametrize("config_property,expected_value", [
        ('gemini_api_key', 'test_gemini_key_12345'),
        ('meraki_api_key', 'test_meraki_key_67890'),
        ('network_id', 'L_TEST_NETWORK_123'),
        ('organization_id', '123456'),
        ('serial', 'Q2XX-TEST-SERIAL'),
        ('use_mock', True),
        ('base_url', 'http://127.0.0.1:8000'),
        ('llm_model', 'gemini-2.5-flash'),
        ('llm_temperature', 0.1),
        ('llm_max_tokens', 512),
        ('timespan', 86400)
    ])
    def test_config_properties(self, mock_config, config_property, expected_value):
        """Test all config properties with expected values"""
        config = Config()
        assert getattr(config, config_property) == expected_value

    def test_config_url_handling(self):
        """Test URL handling in configuration"""
        env_vars = {
            'USE_MOCK': 'true',
            'MOCK_BASE_URL': 'https://mock.example.com',
            'BASE_URL': 'https://api.example.com'
        }
        
        with patch.dict(os.environ, env_vars, clear=True):
            with patch('config.load_dotenv'):
                config = Config()
                assert config.mock_base_url == 'https://mock.example.com'
                assert config.base_url == 'https://mock.example.com'  # mock mode uses mock URL
        
        # Test non-mock mode
        env_vars['USE_MOCK'] = 'false'
        with patch.dict(os.environ, env_vars, clear=True):
            with patch('config.load_dotenv'):
                config = Config()
                assert config.base_url == 'https://api.example.com'

    def test_config_with_load_dotenv_error(self, mock_config):
        """Test config handling when load_dotenv fails"""
        with patch('config.load_dotenv', side_effect=Exception("Failed to load .env")):
            with pytest.raises(Exception, match="Failed to load .env"):
                Config()

    def test_config_singleton_behavior(self, mock_config):
        """Test that config instances are independent"""
        config1 = Config()
        config2 = Config()
        
        # They should have same values but be different instances
        assert config1 is not config2
        assert config1.network_id == config2.network_id
        assert config1.meraki_api_key == config2.meraki_api_key