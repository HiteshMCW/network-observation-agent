#!/usr/bin/env python3
"""
Performance and load testing for the Network Orchestration Agent
"""

import asyncio
import json
import time
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from pathlib import Path
import statistics
import psutil
import threading
from concurrent.futures import ThreadPoolExecutor

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from client.mcp_client import NetworkOrchestrationAgent
from server.meraki_client import MerakiClient


class TestPerformanceAndLoad:
    """Test suite for performance and load testing"""

    @pytest.fixture
    async def performance_agent(self, mock_config):
        """Create agent optimized for performance testing"""
        with patch('client.mcp_client.ChatGoogleGenerativeAI') as mock_llm_class:
            with patch('client.mcp_client.MCPClient') as mock_client_class:
                with patch('client.mcp_client.MCPAgent') as mock_agent_class:
                    
                    # Fast mock LLM
                    mock_llm = MagicMock()
                    mock_llm.invoke = AsyncMock(return_value=MagicMock(content="OK"))
                    mock_llm_class.return_value = mock_llm
                    
                    # Fast mock MCP client
                    mock_client = MagicMock()
                    mock_client.list_tools = AsyncMock(return_value=[
                        MagicMock(name=f"tool_{i}", description=f"Test tool {i}") 
                        for i in range(25)
                    ])
                    mock_client.from_config_file = MagicMock(return_value=mock_client)
                    mock_client_class.return_value = mock_client
                    
                    # Fast mock agent
                    mock_agent = MagicMock()
                    mock_agent.run = AsyncMock(return_value="Performance test response")
                    mock_agent_class.return_value = mock_agent
                    
                    agent = NetworkOrchestrationAgent()
                    await agent.initialize()
                    
                    yield agent

    def measure_execution_time(self, func, *args, **kwargs):
        """Measure execution time of a function"""
        start_time = time.time()
        result = func(*args, **kwargs)
        if asyncio.iscoroutine(result):
            # For async functions, we need to run them
            loop = asyncio.get_event_loop()
            result = loop.run_until_complete(result)
        end_time = time.time()
        return end_time - start_time, result

    @pytest.mark.asyncio
    async def test_single_tool_response_time(self, performance_agent):
        """Test response time for single tool execution"""
        response_times = []
        
        # Test multiple single tool executions
        for i in range(10):
            start_time = time.time()
            await performance_agent.agent.run(f"Execute test tool {i}")
            end_time = time.time()
            response_times.append(end_time - start_time)
        
        # Performance assertions
        avg_response_time = statistics.mean(response_times)
        max_response_time = max(response_times)
        
        print(f"Single tool response times: {response_times}")
        print(f"Average response time: {avg_response_time:.4f}s")
        print(f"Max response time: {max_response_time:.4f}s")
        
        # Should be fast with mocks
        assert avg_response_time < 0.1, f"Average response time too slow: {avg_response_time:.4f}s"
        assert max_response_time < 0.2, f"Max response time too slow: {max_response_time:.4f}s"

    @pytest.mark.asyncio
    async def test_concurrent_tool_execution(self, performance_agent):
        """Test concurrent tool execution performance"""
        num_concurrent = 10
        tasks = []
        
        # Create concurrent tasks
        for i in range(num_concurrent):
            task = performance_agent.agent.run(f"Concurrent test {i}")
            tasks.append(task)
        
        # Measure concurrent execution time
        start_time = time.time()
        results = await asyncio.gather(*tasks)
        end_time = time.time()
        
        concurrent_time = end_time - start_time
        
        # Verify all tasks completed
        assert len(results) == num_concurrent
        assert all(result == "Performance test response" for result in results)
        
        print(f"Concurrent execution time ({num_concurrent} tasks): {concurrent_time:.4f}s")
        print(f"Average time per task: {concurrent_time/num_concurrent:.4f}s")
        
        # Concurrent execution should be faster than sequential
        assert concurrent_time < 2.0, f"Concurrent execution too slow: {concurrent_time:.4f}s"

    @pytest.mark.asyncio
    async def test_memory_usage_during_load(self, performance_agent):
        """Test memory usage during load testing"""
        process = psutil.Process()
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Execute many operations
        num_operations = 100
        for i in range(num_operations):
            await performance_agent.agent.run(f"Memory test operation {i}")
            
            # Check memory every 10 operations
            if i % 10 == 0:
                current_memory = process.memory_info().rss / 1024 / 1024
                memory_increase = current_memory - initial_memory
                
                print(f"Operation {i}: Memory usage: {current_memory:.2f}MB (+{memory_increase:.2f}MB)")
                
                # Memory increase should be reasonable
                assert memory_increase < 100, f"Memory increase too high: {memory_increase:.2f}MB"
        
        final_memory = process.memory_info().rss / 1024 / 1024
        total_increase = final_memory - initial_memory
        
        print(f"Initial memory: {initial_memory:.2f}MB")
        print(f"Final memory: {final_memory:.2f}MB")
        print(f"Total memory increase: {total_increase:.2f}MB")
        
        # Total memory increase should be reasonable
        assert total_increase < 200, f"Total memory increase too high: {total_increase:.2f}MB"

    @pytest.mark.asyncio
    async def test_automated_analysis_performance(self, performance_agent):
        """Test performance of automated analysis across all phases"""
        # Mock phase responses
        phase_responses = [f"Phase {i} complete" for i in range(1, 6)]
        performance_agent.agent.run = AsyncMock(side_effect=phase_responses)
        
        # Measure full analysis time
        start_time = time.time()
        await performance_agent.run_automated_analysis()
        end_time = time.time()
        
        total_time = end_time - start_time
        avg_phase_time = total_time / 5
        
        print(f"Full automated analysis time: {total_time:.4f}s")
        print(f"Average time per phase: {avg_phase_time:.4f}s")
        
        # Should complete quickly with mocks
        assert total_time < 5.0, f"Automated analysis too slow: {total_time:.4f}s"
        assert avg_phase_time < 1.0, f"Average phase time too slow: {avg_phase_time:.4f}s"

    @pytest.mark.asyncio
    async def test_uplink_management_performance(self, performance_agent, temp_dir, policy_file_content):
        """Test uplink management performance"""
        # Create temporary policy file
        policy_file = temp_dir / "policy.txt"
        with open(policy_file, 'w') as f:
            f.write(policy_file_content)
        
        # Mock uplink management response
        performance_agent.agent.run = AsyncMock(return_value="Uplink management complete")
        
        with patch('client.mcp_client.Path') as mock_path:
            mock_path.return_value = policy_file
            
            # Measure uplink management time
            start_time = time.time()
            await performance_agent.run_uplink_management()
            end_time = time.time()
            
            execution_time = end_time - start_time
            
            print(f"Uplink management execution time: {execution_time:.4f}s")
            
            # Should complete quickly
            assert execution_time < 2.0, f"Uplink management too slow: {execution_time:.4f}s"

    @pytest.mark.asyncio
    async def test_stress_test_high_volume_requests(self, performance_agent):
        """Stress test with high volume of requests"""
        num_requests = 100
        request_times = []
        
        # Execute many requests sequentially
        for i in range(num_requests):
            start_time = time.time()
            await performance_agent.agent.run(f"Stress test request {i}")
            end_time = time.time()
            request_times.append(end_time - start_time)
        
        # Analyze performance metrics
        avg_time = statistics.mean(request_times)
        median_time = statistics.median(request_times)
        p95_time = sorted(request_times)[int(0.95 * len(request_times))]
        max_time = max(request_times)
        
        print(f"Stress test results ({num_requests} requests):")
        print(f"Average time: {avg_time:.4f}s")
        print(f"Median time: {median_time:.4f}s")
        print(f"95th percentile: {p95_time:.4f}s")
        print(f"Max time: {max_time:.4f}s")
        
        # Performance assertions
        assert avg_time < 0.1, f"Average response time too slow: {avg_time:.4f}s"
        assert p95_time < 0.2, f"95th percentile too slow: {p95_time:.4f}s"
        assert max_time < 0.5, f"Max response time too slow: {max_time:.4f}s"

    @pytest.mark.asyncio
    async def test_concurrent_users_simulation(self, performance_agent):
        """Simulate multiple concurrent users"""
        num_users = 20
        requests_per_user = 5
        
        async def simulate_user(user_id):
            """Simulate a single user's requests"""
            user_times = []
            for request_id in range(requests_per_user):
                start_time = time.time()
                await performance_agent.agent.run(f"User {user_id} request {request_id}")
                end_time = time.time()
                user_times.append(end_time - start_time)
            return user_times
        
        # Create tasks for all users
        user_tasks = [simulate_user(user_id) for user_id in range(num_users)]
        
        # Execute all user tasks concurrently
        start_time = time.time()
        all_user_times = await asyncio.gather(*user_tasks)
        end_time = time.time()
        
        total_time = end_time - start_time
        total_requests = num_users * requests_per_user
        flat_times = [time for user_times in all_user_times for time in user_times]
        
        # Calculate metrics
        requests_per_second = total_requests / total_time
        avg_response_time = statistics.mean(flat_times)
        
        print(f"Concurrent users simulation results:")
        print(f"Users: {num_users}, Requests per user: {requests_per_user}")
        print(f"Total requests: {total_requests}")
        print(f"Total time: {total_time:.4f}s")
        print(f"Requests per second: {requests_per_second:.2f}")
        print(f"Average response time: {avg_response_time:.4f}s")
        
        # Performance assertions
        assert requests_per_second > 50, f"Throughput too low: {requests_per_second:.2f} req/s"
        assert avg_response_time < 0.1, f"Average response time too slow: {avg_response_time:.4f}s"

    @pytest.mark.asyncio
    async def test_large_data_handling_performance(self, performance_agent, test_data_generator):
        """Test performance with large data sets"""
        # Generate large test data
        large_networks = test_data_generator['networks'](100)
        large_devices = test_data_generator['devices'](500)
        large_clients = test_data_generator['clients'](1000)
        
        # Create mock responses with large data
        large_responses = [
            json.dumps(large_networks),
            json.dumps(large_devices),
            json.dumps(large_clients)
        ]
        
        performance_agent.agent.run = AsyncMock(side_effect=large_responses)
        
        # Measure processing time for large data
        start_time = time.time()
        for i, response in enumerate(large_responses):
            await performance_agent.agent.run(f"Process large data set {i}")
        end_time = time.time()
        
        processing_time = end_time - start_time
        
        print(f"Large data processing time: {processing_time:.4f}s")
        print(f"Data sizes: Networks={len(large_networks)}, Devices={len(large_devices)}, Clients={len(large_clients)}")
        
        # Should handle large data efficiently
        assert processing_time < 5.0, f"Large data processing too slow: {processing_time:.4f}s"

    @pytest.mark.asyncio
    async def test_resource_cleanup_performance(self, performance_agent):
        """Test performance of resource cleanup"""
        cleanup_times = []
        
        # Test multiple cleanup operations
        for i in range(10):
            start_time = time.time()
            await performance_agent.cleanup()
            end_time = time.time()
            cleanup_times.append(end_time - start_time)
        
        avg_cleanup_time = statistics.mean(cleanup_times)
        max_cleanup_time = max(cleanup_times)
        
        print(f"Cleanup performance:")
        print(f"Average cleanup time: {avg_cleanup_time:.4f}s")
        print(f"Max cleanup time: {max_cleanup_time:.4f}s")
        
        # Cleanup should be fast
        assert avg_cleanup_time < 0.01, f"Average cleanup time too slow: {avg_cleanup_time:.4f}s"
        assert max_cleanup_time < 0.05, f"Max cleanup time too slow: {max_cleanup_time:.4f}s"

    @pytest.mark.asyncio
    async def test_error_handling_performance(self, performance_agent):
        """Test performance of error handling"""
        # Test with errors
        performance_agent.agent.run = AsyncMock(side_effect=Exception("Test error"))
        
        error_handling_times = []
        
        for i in range(20):
            start_time = time.time()
            try:
                await performance_agent.agent.run(f"Error test {i}")
            except Exception:
                pass  # Expected
            end_time = time.time()
            error_handling_times.append(end_time - start_time)
        
        avg_error_time = statistics.mean(error_handling_times)
        
        print(f"Error handling performance:")
        print(f"Average error handling time: {avg_error_time:.4f}s")
        
        # Error handling should be fast
        assert avg_error_time < 0.01, f"Error handling too slow: {avg_error_time:.4f}s"

    def test_system_resource_limits(self, performance_agent):
        """Test system resource limits"""
        process = psutil.Process()
        
        # Check current resource usage
        cpu_percent = process.cpu_percent()
        memory_percent = process.memory_percent()
        
        print(f"System resource usage:")
        print(f"CPU: {cpu_percent}%")
        print(f"Memory: {memory_percent}%")
        
        # Resource usage should be reasonable for a test
        assert memory_percent < 10, f"Memory usage too high: {memory_percent}%"

    @pytest.mark.asyncio
    async def test_scalability_limits(self, performance_agent):
        """Test scalability limits"""
        # Test increasing load
        concurrent_levels = [1, 5, 10, 20, 50]
        performance_results = {}
        
        for concurrent_count in concurrent_levels:
            tasks = [
                performance_agent.agent.run(f"Scalability test {i}")
                for i in range(concurrent_count)
            ]
            
            start_time = time.time()
            await asyncio.gather(*tasks)
            end_time = time.time()
            
            total_time = end_time - start_time
            avg_time = total_time / concurrent_count
            throughput = concurrent_count / total_time
            
            performance_results[concurrent_count] = {
                'total_time': total_time,
                'avg_time': avg_time,
                'throughput': throughput
            }
            
            print(f"Concurrent level {concurrent_count}: Total={total_time:.3f}s, Avg={avg_time:.3f}s, Throughput={throughput:.1f} req/s")
        
        # Analyze scalability
        throughputs = [result['throughput'] for result in performance_results.values()]
        
        # Throughput should generally increase with concurrency (up to a point)
        assert max(throughputs) > min(throughputs), "Scalability test failed - throughput should vary with concurrency"
        
        # Performance shouldn't degrade severely
        avg_times = [result['avg_time'] for result in performance_results.values()]
        max_avg_time = max(avg_times)
        min_avg_time = min(avg_times)
        
        # Average time shouldn't increase by more than 10x with 50x more concurrency
        assert max_avg_time < min_avg_time * 10, "Performance degrades too much with increased concurrency"