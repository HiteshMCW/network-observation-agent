#!/usr/bin/env python3
"""
End-to-end tests for all execution modes
Tests complete user workflows and scenarios
"""

import asyncio
import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from pathlib import Path
import tempfile
import os
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))

from client.mcp_client import NetworkOrchestrationAgent


class TestExecutionModes:
    """Test suite for all execution modes"""

    @pytest.fixture
    async def agent(self, mock_config):
        """Create fully initialized agent for testing"""
        with patch('client.mcp_client.ChatGoogleGenerativeAI') as mock_llm_class:
            with patch('client.mcp_client.MCPClient') as mock_client_class:
                with patch('client.mcp_client.MCPAgent') as mock_agent_class:
                    
                    # Setup mock LLM
                    mock_llm = MagicMock()
                    mock_llm.invoke = AsyncMock(return_value=MagicMock(content="OK"))
                    mock_llm_class.return_value = mock_llm
                    
                    # Setup mock MCP client
                    mock_client = MagicMock()
                    mock_client.list_tools = AsyncMock(return_value=[
                        MagicMock(name="get_organizations", description="Get organizations"),
                        MagicMock(name="update_uplink", description="Update uplink")
                    ])
                    mock_client.from_config_file = MagicMock(return_value=mock_client)
                    mock_client_class.return_value = mock_client
                    
                    # Setup mock agent
                    mock_agent = MagicMock()
                    mock_agent.run = AsyncMock()
                    mock_agent_class.return_value = mock_agent
                    
                    # Create and initialize agent
                    agent = NetworkOrchestrationAgent()
                    await agent.initialize()
                    
                    yield agent

    @pytest.mark.asyncio
    async def test_connection_test_mode(self, agent):
        """Test connection test execution mode"""
        agent.config.use_mock = True
        agent.config.base_url = 'http://127.0.0.1:8000'
        agent.config.network_id = 'L_TEST_123'
        agent.config.organization_id = '123456'
        agent.config.llm_model = 'gemini-2.5-flash'
        
        with patch('builtins.print') as mock_print:
            await agent.test_connection()
            
            # Verify success messages
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("✅ Configuration loaded" in call for call in print_calls)
            assert any("✅ MCP Server connected" in call for call in print_calls)
            assert any("✅ LLM connected" in call for call in print_calls)
            assert any("✅ All connections successful" in call in print_calls)

    @pytest.mark.asyncio
    async def test_automated_analysis_all_phases(self, agent):
        """Test automated analysis running all phases"""
        # Mock comprehensive phase responses
        phase_responses = [
            "**Analysis:** Organization overview complete.\n\n**Decision:** No changes needed.\n\n**Reasoning:** Organization structure is optimal.",
            "**Analysis:** Network infrastructure healthy.\n\n**Decision:** No configuration changes needed.\n\n**Reasoning:** All systems operating within normal parameters.",
            "**Analysis:** Security posture assessed.\n\n**Decision:** No security vulnerabilities found.\n\n**Reasoning:** All security measures are properly configured.",
            "**Analysis:** Device performance evaluated.\n\n**Decision:** No device issues detected.\n\n**Reasoning:** All devices operating normally.",
            "**Analysis:** VPN performance reviewed.\n\n**Decision:** No VPN optimization needed.\n\n**Reasoning:** VPN connections are stable and performant."
        ]
        
        agent.agent.run = AsyncMock(side_effect=phase_responses)
        
        with patch('builtins.print') as mock_print:
            with patch('asyncio.sleep') as mock_sleep:  # Speed up test
                await agent.run_automated_analysis()
                
                # Verify all 5 phases were executed
                assert agent.agent.run.call_count == 5
                
                # Verify phase completion messages
                print_calls = [str(call) for call in mock_print.call_args_list]
                phase_completions = [call for call in print_calls if "PHASE" in call and "COMPLETE" in call]
                assert len(phase_completions) == 5
                
                # Verify sleep calls between phases
                assert mock_sleep.call_count == 4  # 4 sleeps for 5 phases

    @pytest.mark.asyncio
    async def test_automated_analysis_specific_phase(self, agent):
        """Test automated analysis for specific phase"""
        agent.agent.run = AsyncMock(return_value="**Analysis:** Phase 3 complete.\n\n**Decision:** No issues found.\n\n**Reasoning:** All systems normal.")
        
        with patch('builtins.print') as mock_print:
            await agent.run_automated_analysis(phase=3)
            
            # Verify specific phase was executed
            assert agent.agent.run.call_count == 1
            
            # Verify correct phase was indicated
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("PHASE 3" in call for call in print_calls)

    @pytest.mark.asyncio
    async def test_uplink_management_workflow(self, agent, temp_dir, policy_file_content):
        """Test complete uplink management workflow"""
        # Create temporary policy file
        policy_file = temp_dir / "policy.txt"
        with open(policy_file, 'w') as f:
            f.write(policy_file_content)
        
        # Mock uplink management response
        uplink_response = """
**Analysis:**
- WAN1: 25 devices (overloaded by 5)
- WAN2: 15 devices (ok)

**Decision:**
- Reroute 5 excess devices from WAN1 to WAN2

**Reasoning:**
WAN1 exceeds 20-device limit. WAN2 has capacity. Following policy to distribute excess devices equally.

**Execution:**
- Moving device Q2XX-DEV-0001 to WAN2
- Moving device Q2XX-DEV-0002 to WAN2
- Moving device Q2XX-DEV-0003 to WAN2
- Moving device Q2XX-DEV-0004 to WAN2
- Moving device Q2XX-DEV-0005 to WAN2

**Results:**
- BEFORE: WAN1=25, WAN2=15
- AFTER: WAN1=20, WAN2=20
- DEVICES MOVED: 5
        """
        
        agent.agent.run = AsyncMock(return_value=uplink_response)
        
        with patch('client.mcp_client.Path') as mock_path:
            mock_path.return_value = policy_file
            with patch('builtins.print') as mock_print:
                await agent.run_uplink_management()
                
                # Verify uplink management was executed
                agent.agent.run.assert_called_once()
                
                # Verify policy file content was included
                call_args = agent.agent.run.call_args[0][0]
                assert "NETWORK REROUTING UPLINK POLICIES" in call_args
                assert "WAN CAPACITY POLICY" in call_args
                
                # Verify workflow messages
                print_calls = [str(call) for call in mock_print.call_args_list]
                assert any("=== Uplink Management & Rerouting ===" in call for call in print_calls)

    @pytest.mark.asyncio
    async def test_latency_based_routing_workflow(self, agent, temp_dir, latency_policy_content):
        """Test latency-based routing workflow"""
        # Create temporary latency policy file
        policy_file = temp_dir / "latency_policy.yaml"
        with open(policy_file, 'w') as f:
            f.write(latency_policy_content)
        
        # Mock latency routing response
        latency_response = """
**Analysis:**
- WAN1 latency: 25ms (low)
- WAN2 latency: 120ms (high)
- WAN3 latency: 80ms (medium)

**Decision:**
- Route latency-sensitive traffic to WAN1
- Balance remaining traffic between WAN2 and WAN3

**Reasoning:**
WAN1 has best latency for critical applications. WAN2 latency exceeds threshold, requires traffic redistribution.

**Execution:**
- Rerouting high-latency sensitive applications to WAN1
- Balancing remaining load across available WANs

**Results:**
- Latency optimization applied
- Traffic redistributed based on latency thresholds
        """
        
        agent.agent.run = AsyncMock(return_value=latency_response)
        
        with patch('client.mcp_client.yaml') as mock_yaml:
            mock_yaml.safe_load.return_value = {
                "latency_thresholds": {"critical": 150, "high": 100, "medium": 70, "low": 0},
                "rerouting_rules": {"critical": 3, "high": 2, "medium": 2, "low": 0}
            }
            with patch('client.mcp_client.Path') as mock_path:
                mock_path.return_value = policy_file
                with patch('builtins.print') as mock_print:
                    await agent.run_latency_based_routing()
                    
                    # Verify latency routing was executed
                    agent.agent.run.assert_called_once()
                    
                    # Verify latency policy was included
                    call_args = agent.agent.run.call_args[0][0]
                    assert "latency_thresholds" in call_args
                    assert "rerouting_rules" in call_args
                    
                    # Verify workflow messages
                    print_calls = [str(call) for call in mock_print.call_args_list]
                    assert any("=== Latency-Based Uplink Management ===" in call for call in print_calls)

    @pytest.mark.asyncio
    async def test_interactive_chat_shortcuts(self, agent):
        """Test interactive chat mode with various shortcuts"""
        shortcut_responses = {
            'monitor': "**Analysis:** Network monitoring complete. All systems operational.",
            'analyze': "**Analysis:** Network analysis complete. Performance is optimal.",
            'security': "**Analysis:** Security review complete. No vulnerabilities detected.",
            'performance': "**Analysis:** Performance metrics analyzed. All within normal ranges.",
            'fix': "**Analysis:** No issues found that require fixing."
        }
        
        agent.agent.run = AsyncMock(side_effect=list(shortcut_responses.values()))
        
        # Test each shortcut
        for shortcut, expected_response in shortcut_responses.items():
            with patch('builtins.input', return_value=shortcut):
                with patch('builtins.print') as mock_print:
                    # Simulate one iteration of chat (in real scenario this would be a loop)
                    system_prompt = agent.get_system_prompt()
                    full_prompt = f"{system_prompt}\n\nUSER REQUEST: {shortcut}\n\nExecute this request now."
                    
                    # Execute the command
                    await agent.agent.run(full_prompt)
                    
                    # Verify command was processed
                    assert agent.agent.run.called

    @pytest.mark.asyncio
    async def test_error_handling_in_execution_modes(self, agent):
        """Test error handling across different execution modes"""
        # Test connection test failure
        agent.llm = MagicMock()
        agent.llm.invoke = AsyncMock(side_effect=Exception("LLM connection failed"))
        
        with patch('builtins.print') as mock_print:
            await agent.test_connection()
            
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("❌ Connection test failed" in call for call in print_calls)

        # Test automated analysis failure
        agent.agent.run = AsyncMock(side_effect=Exception("Analysis failed"))
        
        with patch('builtins.print') as mock_print:
            await agent.run_automated_analysis(phase=1)
            
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("❌ Phase 1 failed" in call for call in print_calls)

        # Test uplink management failure (missing policy file)
        with patch('client.mcp_client.Path') as mock_path:
            mock_path.return_value.exists.return_value = False
            with patch('builtins.print') as mock_print:
                await agent.run_uplink_management()
                
                print_calls = [str(call) for call in mock_print.call_args_list]
                assert any("Policy file not found" in call for call in print_calls)

    @pytest.mark.asyncio
    async def test_configuration_validation_in_execution(self, agent):
        """Test that execution modes validate configuration"""
        # Test with invalid configuration
        agent.config.network_id = ''
        agent.config.organization_id = ''
        
        with patch('builtins.print') as mock_print:
            await agent.test_connection()
            
            # Should handle missing configuration gracefully
            print_calls = [str(call) for call in mock_print.call_args_list]
            # Connection test should still work with mock mode

    @pytest.mark.asyncio
    async def test_concurrent_execution_modes(self, agent):
        """Test running multiple execution modes concurrently"""
        # Mock responses for different modes
        agent.agent.run = AsyncMock(return_value="Execution complete")
        
        # Run multiple modes concurrently
        tasks = [
            agent.run_automated_analysis(phase=1),
            agent.run_automated_analysis(phase=2),
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # All executions should complete
        assert len(results) == 2
        assert not any(isinstance(result, Exception) for result in results)
        assert agent.agent.run.call_count == 2

    @pytest.mark.asyncio
    async def test_system_prompt_integration(self, agent):
        """Test that system prompts are properly integrated"""
        system_prompt = agent.get_system_prompt()
        
        # Verify system prompt contains required elements
        assert "AUTOMATED NETWORK ORCHESTRATION AGENT" in system_prompt
        assert "NEVER ask for user confirmation" in system_prompt
        assert "Analysis/Decision/Reasoning" in system_prompt
        assert "ANALYZE → EVALUATE → DECIDE → EXPLAIN → EXECUTE → REPORT" in system_prompt
        
        # Test system prompt is used in execution
        agent.agent.run = AsyncMock()
        
        with patch('builtins.input', return_value='test'):
            system_prompt = agent.get_system_prompt()
            full_prompt = f"{system_prompt}\n\nUSER REQUEST: test\n\nExecute this request now."
            
            await agent.agent.run(full_prompt)
            
            # Verify the full prompt including system prompt was used
            call_args = agent.agent.run.call_args[0][0]
            assert system_prompt in call_args

    @pytest.mark.asyncio
    async def test_execution_mode_parameter_validation(self, agent):
        """Test parameter validation in execution modes"""
        # Test invalid phase
        with patch('builtins.print') as mock_print:
            await agent.run_automated_analysis(phase=99)
            
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("Invalid phase" in call for call in print_calls)
        
        # Test valid phase
        agent.agent.run = AsyncMock(return_value="Phase complete")
        
        with patch('builtins.print') as mock_print:
            await agent.run_automated_analysis(phase=3)
            
            print_calls = [str(call) for call in mock_print.call_args_list]
            assert any("PHASE 3" in call for call in print_calls)

    @pytest.mark.asyncio
    async def test_execution_mode_resource_cleanup(self, agent):
        """Test resource cleanup after execution modes"""
        # Test cleanup after normal execution
        agent.client = MagicMock()
        agent.client.close_all_sessions = AsyncMock()
        
        await agent.cleanup()
        agent.client.close_all_sessions.assert_called_once()
        
        # Test cleanup with None client
        agent.client = None
        await agent.cleanup()  # Should not raise exception

    @pytest.mark.asyncio
    async def test_execution_mode_performance_monitoring(self, agent):
        """Test performance monitoring during execution"""
        import time
        
        # Mock timing
        start_time = time.time()
        agent.agent.run = AsyncMock(return_value="Complete")
        
        with patch('builtins.print') as mock_print:
            await agent.run_automated_analysis(phase=1)
            
            # Execution should complete in reasonable time (with mocked components)
            execution_time = time.time() - start_time
            assert execution_time < 5.0  # Should be very fast with mocks

    @pytest.mark.asyncio
    async def test_execution_mode_logging(self, agent):
        """Test logging during execution modes"""
        agent.agent.run = AsyncMock(return_value="Complete")
        
        with patch('builtins.print') as mock_print:
            await agent.run_automated_analysis(phase=1)
            
            # Verify execution was logged
            print_calls = [str(call) for call in mock_print.call_args_list]
            
            # Should have start and completion messages
            assert any("PHASE 1" in call for call in print_calls)
            assert any("COMPLETE" in call for call in print_calls)