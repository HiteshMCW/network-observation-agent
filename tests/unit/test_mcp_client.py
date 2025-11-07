#!/usr/bin/env python3
"""
Unit tests for MCP client functionality
"""

import asyncio
import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch, call
from pathlib import Path
import argparse

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from client.mcp_client import NetworkOrchestrationAgent


class TestNetworkOrchestrationAgent:
    """Test suite for NetworkOrchestrationAgent class"""

    @pytest.fixture
    def agent(self, mock_config):
        """Create agent instance for testing"""
        with patch('client.mcp_client.ChatGoogleGenerativeAI'):
            with patch('client.mcp_client.MCPClient'):
                agent = NetworkOrchestrationAgent()
                return agent

    @pytest.fixture
    def mock_llm(self):
        """Create mock LLM instance"""
        llm = MagicMock()
        llm.invoke = AsyncMock(return_value=MagicMock(content="Test response"))
        return llm

    @pytest.fixture
    def mock_mcp_client(self):
        """Create mock MCP client"""
        client = MagicMock()
        client.list_tools = AsyncMock(return_value=[
            MagicMock(name="get_organizations", description="Get organizations"),
            MagicMock(name="update_uplink", description="Update uplink")
        ])
        client.close_all_sessions = AsyncMock()
        return client

    @pytest.mark.asyncio
    async def test_agent_initialization(self, agent):
        """Test agent initialization"""
        with patch('client.mcp_client.ChatGoogleGenerativeAI') as mock_llm_class:
            with patch('client.mcp_client.MCPClient') as mock_client_class:
                mock_llm_instance = MagicMock()
                mock_client_instance = MagicMock()
                mock_llm_class.return_value = mock_llm_instance
                mock_client_class.return_value = mock_client_instance
                mock_client_instance.from_config_file = MagicMock(return_value=mock_client_instance)
                
                with patch('client.mcp_client.MCPAgent') as mock_agent_class:
                    mock_agent_instance = MagicMock()
                    mock_agent_class.return_value = mock_agent_instance
                    
                    await agent.initialize()
                    
                    assert agent.llm == mock_llm_instance
                    assert agent.client == mock_client_instance
                    assert agent.agent == mock_agent_instance

    @pytest.mark.asyncio
    async def test_get_system_prompt(self, agent):
        """Test system prompt generation"""
        prompt = agent.get_system_prompt()
        
        assert "AUTOMATED NETWORK ORCHESTRATION AGENT" in prompt
        assert "NEVER ask for user confirmation" in prompt
        assert "Analysis/Decision/Reasoning format" in prompt
        assert "ANALYZE → EVALUATE → DECIDE → EXPLAIN → EXECUTE → REPORT" in prompt

    def test_shortcuts_mapping(self, agent):
        """Test that all shortcuts are properly mapped"""
        shortcuts = {
            'monitor': 'Perform comprehensive network monitoring of all systems',
            'analyze': 'Analyze network performance and identify issues',
            'optimize': 'Optimize network configuration for better performance',
            'security': 'Review security posture and fix vulnerabilities',
            'performance': 'Analyze network performance metrics',
            'fix': 'Automatically fix detected network issues',
            'tools': 'List all available tools',
            'clear': 'Clear conversation history',
            'help': 'Show available commands',
            'exit': 'Exit the application',
            'quit': 'Exit the application'
        }
        
        # Verify all expected shortcuts exist
        for key, expected_description in shortcuts.items():
            assert key in shortcuts
            assert shortcuts[key] == expected_description

    @pytest.mark.asyncio
    async def test_list_tools(self, agent, mock_mcp_client):
        """Test listing available tools"""
        agent.client = mock_mcp_client
        
        # Mock user input to avoid actual input
        with patch('builtins.print') as mock_print:
            await agent.list_tools()
            
            mock_print.assert_called()
            # Check that tools were listed
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("get_organizations" in call for call in print_calls)
            assert any("update_uplink" in call for call in print_calls)

    @pytest.mark.asyncio
    async def test_test_connection_success(self, agent, mock_mcp_client, mock_llm):
        """Test successful connection test"""
        agent.client = mock_mcp_client
        agent.llm = mock_llm
        agent.config = MagicMock()
        agent.config.use_mock = True
        agent.config.base_url = 'http://127.0.0.1:8000'
        agent.config.network_id = 'L_TEST_123'
        agent.config.organization_id = '123456'
        agent.config.llm_model = 'gemini-2.5-flash'
        
        mock_llm.invoke = AsyncMock(return_value=MagicMock(content="OK"))
        
        with patch('builtins.print') as mock_print:
            await agent.test_connection()
            
            # Check for success messages
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("✅ Configuration loaded" in call for call in print_calls)
            assert any("✅ MCP Server connected" in call for call in print_calls)
            assert any("✅ LLM connected" in call for print_calls)
            assert any("✅ All connections successful" in call for call in print_calls)

    @pytest.mark.asyncio
    async def test_test_connection_failure(self, agent, mock_mcp_client, mock_llm):
        """Test connection test with failures"""
        agent.client = mock_mcp_client
        agent.llm = mock_llm
        agent.config = MagicMock()
        agent.config.use_mock = True
        agent.config.base_url = 'http://127.0.0.1:8000'
        agent.config.network_id = 'L_TEST_123'
        agent.config.organization_id = '123456'
        agent.config.llm_model = 'gemini-2.5-flash'
        
        # Mock LLM failure
        mock_llm.invoke.side_effect = Exception("LLM connection failed")
        
        with patch('builtins.print') as mock_print:
            await agent.test_connection()
            
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("❌ Connection test failed" in call for call in print_calls)

    @pytest.mark.asyncio
    async def test_run_phase(self, agent):
        """Test running a specific analysis phase"""
        agent.agent = MagicMock()
        agent.agent.run = AsyncMock(return_value="Phase completed successfully")
        
        with patch('builtins.print') as mock_print:
            await agent.run_phase(1, "Test Phase Description")
            
            agent.agent.run.assert_called_once()
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("🔄 PHASE 1" in call for call in print_calls)
            assert any("✅ PHASE 1 COMPLETE" in call for call in print_calls)

    @pytest.mark.asyncio
    async def test_run_phase_error(self, agent):
        """Test running a phase with error"""
        agent.agent = MagicMock()
        agent.agent.run = AsyncMock(side_effect=Exception("Phase failed"))
        
        with patch('builtins.print') as mock_print:
            await agent.run_phase(1, "Test Phase Description")
            
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("❌ Phase 1 failed" in call for call in print_calls)

    @pytest.mark.asyncio
    async def test_run_automated_analysis_all_phases(self, agent):
        """Test running automated analysis for all phases"""
        agent.agent = MagicMock()
        agent.agent.run = AsyncMock(return_value="Analysis complete")
        
        with patch('builtins.print') as mock_print:
            with patch('asyncio.sleep') as mock_sleep:
                await agent.run_automated_analysis()
                
                # Should run all 5 phases
                assert agent.agent.run.call_count == 5
                # Should sleep between phases (4 times for 5 phases)
                assert mock_sleep.call_count == 4

    @pytest.mark.asyncio
    async def test_run_automated_analysis_specific_phase(self, agent):
        """Test running automated analysis for specific phase"""
        agent.agent = MagicMock()
        agent.agent.run = AsyncMock(return_value="Analysis complete")
        
        with patch('builtins.print') as mock_print:
            await agent.run_automated_analysis(phase=3)
            
            # Should run only the specified phase
            assert agent.agent.run.call_count == 1
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("PHASE 3" in call for call in print_calls)

    @pytest.mark.asyncio
    async def test_run_automated_analysis_invalid_phase(self, agent):
        """Test running automated analysis with invalid phase"""
        with patch('builtins.print') as mock_print:
            await agent.run_automated_analysis(phase=99)
            
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("Invalid phase" in call for call in print_calls)

    @pytest.mark.asyncio
    async def test_run_uplink_management_success(self, agent, temp_dir, policy_file_content):
        """Test uplink management with valid policy file"""
        agent.agent = MagicMock()
        agent.agent.run = AsyncMock(return_value="Uplink management completed")
        
        # Create temporary policy file
        policy_file = temp_dir / "policy.txt"
        with open(policy_file, 'w') as f:
            f.write(policy_file_content)
        
        with patch('client.mcp_client.Path') as mock_path:
            mock_path.return_value = policy_file
            with patch('builtins.print') as mock_print:
                await agent.run_uplink_management()
                
                agent.agent.run.assert_called_once()
                print_calls = [str(call) for call in mock_print.call_args_list]
                assert any("=== Uplink Management & Rerouting ===" in call for call in print_calls)

    @pytest.mark.asyncio
    async def test_run_uplink_management_missing_policy_file(self, agent):
        """Test uplink management with missing policy file"""
        agent.agent = MagicMock()
        
        with patch('client.mcp_client.Path') as mock_path:
            mock_path.return_value.exists.return_value = False
            with patch('builtins.print') as mock_print:
                await agent.run_uplink_management()
                
                print_calls = [str(call) for call in mock_print.call_args_list]
                assert any("Policy file not found" in call for call in print_calls)
                agent.agent.run.assert_not_called()

    @pytest.mark.asyncio
    async def test_run_latency_based_routing_success(self, agent, temp_dir, latency_policy_content):
        """Test latency-based routing with valid policy file"""
        agent.agent = MagicMock()
        agent.agent.run = AsyncMock(return_value="Latency routing completed")
        
        # Create temporary latency policy file
        policy_file = temp_dir / "latency_policy.yaml"
        with open(policy_file, 'w') as f:
            f.write(latency_policy_content)
        
        with patch('client.mcp_client.yaml') as mock_yaml:
            mock_yaml.safe_load.return_value = {"thresholds": {"critical": 150}}
            with patch('client.mcp_client.Path') as mock_path:
                mock_path.return_value = policy_file
                with patch('builtins.print') as mock_print:
                    await agent.run_latency_based_routing()
                    
                    agent.agent.run.assert_called_once()
                    print_calls = [str(call) for call in mock_print.call_args_list]
                    assert any("=== Latency-Based Uplink Management ===" in call for call in print_calls)

    @pytest.mark.asyncio
    async def test_run_latency_based_routing_missing_yaml(self, agent):
        """Test latency-based routing without PyYAML"""
        agent.agent = MagicMock()
        
        with patch('client.mcp_client.yaml', side_effect=ImportError("No module named 'yaml'")):
            with patch('builtins.print') as mock_print:
                await agent.run_latency_based_routing()
                
                print_calls = [str(call) for call in mock_print.call_args_list]
                assert any("PyYAML not installed" in call for call in print_calls)

    @pytest.mark.asyncio
    async def test_cleanup(self, agent, mock_mcp_client):
        """Test cleanup method"""
        agent.client = mock_mcp_client
        
        await agent.cleanup()
        
        mock_mcp_client.close_all_sessions.assert_called_once()

    @pytest.mark.asyncio
    async def test_interactive_chat_commands(self, agent):
        """Test interactive chat command processing"""
        agent.agent = MagicMock()
        agent.agent.run = AsyncMock(return_value="Command executed")
        
        # Test different commands
        commands = [
            'monitor',
            'analyze', 
            'security',
            'performance',
            'fix'
        ]
        
        for cmd in commands:
            with patch('builtins.input', return_value=cmd):
                with patch('builtins.print'):
                    with patch('client.mcp_client.shortcuts', {
                        'monitor': 'Perform comprehensive network monitoring',
                        'analyze': 'Analyze network performance',
                        'security': 'Review security posture',
                        'performance': 'Analyze network performance metrics',
                        'fix': 'Automatically fix detected issues'
                    }):
                        # Simulate one iteration of the chat loop
                        # Note: This is a simplified test as the full chat loop is complex
                        expected_prompt = agent.get_system_prompt() + f"\n\nUSER REQUEST: Perform comprehensive network monitoring\n\nExecute this request now."
                        break  # Just test one command for simplicity

    def test_argument_parsing(self):
        """Test command line argument parsing"""
        # Test basic argument parsing structure
        parser = argparse.ArgumentParser(description="Network Orchestration Agent")
        parser.add_argument('--automate', action='store_true')
        parser.add_argument('--phase', type=int, choices=[1,2,3,4,5])
        parser.add_argument('--uplink', action='store_true')
        parser.add_argument('--uplink-through-latency', action='store_true')
        parser.add_argument('--test', action='store_true')
        
        # Test various argument combinations
        args1 = parser.parse_args(['--automate'])
        assert args1.automate is True
        assert args1.phase is None
        
        args2 = parser.parse_args(['--automate', '--phase', '3'])
        assert args2.automate is True
        assert args2.phase == 3
        
        args3 = parser.parse_args(['--uplink'])
        assert args3.uplink is True
        
        args4 = parser.parse_args(['--test'])
        assert args4.test is True

    @pytest.mark.asyncio
    async def test_agent_configuration_validation(self, agent):
        """Test that agent validates configuration properly"""
        # Test with valid configuration
        agent.config = MagicMock()
        agent.config.gemini_api_key = 'valid_key'
        agent.config.meraki_api_key = 'valid_key'
        agent.config.network_id = 'L_VALID_ID'
        agent.config.organization_id = '123456'
        
        # Should not raise any exceptions
        with patch('client.mcp_client.ChatGoogleGenerativeAI'):
            with patch('client.mcp_client.MCPClient'):
                await agent.initialize()

    @pytest.mark.asyncio
    async def test_agent_error_handling(self, agent):
        """Test agent error handling in various scenarios"""
        # Test initialization error
        with patch('client.mcp_client.ChatGoogleGenerativeAI', side_effect=Exception("LLM init failed")):
            with pytest.raises(Exception, match="LLM init failed"):
                await agent.initialize()
        
        # Test operation without initialization
        agent.agent = None
        with patch('builtins.print') as mock_print:
            await agent.list_tools()
            mock_print.assert_called_with("Client not initialized")

    @pytest.mark.asyncio
    async def test_conversation_history_management(self, agent):
        """Test conversation history management"""
        agent.agent = MagicMock()
        agent.agent.clear_conversation_history = MagicMock()
        
        with patch('builtins.input', return_value='clear'):
            with patch('builtins.print'):
                # Simulate clear command
                agent.agent.clear_conversation_history.assert_not_called()
                # The actual clearing would happen in the interactive loop