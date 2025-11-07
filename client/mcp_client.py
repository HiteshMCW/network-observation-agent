#!/usr/bin/env python3
"""
Intelligent Network Orchestration Agent
Main MCP client implementation with LLM integration
"""

import asyncio
import json
import logging
import os
import sys
import argparse
from typing import Dict, Any, Optional, List
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from config import config
from dotenv import load_dotenv

# Import MCP and LLM libraries
try:
    from langchain_google_genai import ChatGoogleGenerativeAI
    from mcp_use import MCPAgent, MCPClient
except ImportError as e:
    print(f"Missing required dependencies: {e}")
    print("Please install with: pip install -r requirements.txt")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Set specific loggers to ERROR level to reduce noise
logging.getLogger('mcp_use').setLevel(logging.ERROR)
logging.getLogger('mcp_use.agent').setLevel(logging.ERROR)
logging.getLogger('mcp_use.client').setLevel(logging.ERROR)

logger = logging.getLogger(__name__)


class NetworkOrchestrationAgent:
    """Main Network Orchestration Agent class"""
    
    def __init__(self):
        """Initialize the agent"""
        self.config = config
        self.client = None
        self.agent = None
        self.llm = None
        
    async def initialize(self):
        """Initialize MCP client and LLM"""
        try:
            # Load environment variables
            load_dotenv()
            
            # Create MCP client
            config_path = Path(__file__).parent.parent / "mcp-inspector-config.json"
            self.client = MCPClient.from_config_file(str(config_path))
            
            # Create LLM
            self.llm = ChatGoogleGenerativeAI(
                model=self.config.llm_model,
                google_api_key=self.config.gemini_api_key,
                temperature=self.config.llm_temperature,
                max_tokens=self.config.llm_max_tokens,
                request_timeout=30
            )
            
            # Create agent
            self.agent = MCPAgent(
                llm=self.llm,
                client=self.client,
                max_steps=10,
                memory_enabled=False,
                verbose=False
            )
            
            logger.info("Network Orchestration Agent initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize agent: {e}")
            raise
    
    def get_system_prompt(self) -> str:
        """Generate the system prompt for the LLM"""
        return """
You are an AUTOMATED NETWORK ORCHESTRATION AGENT with INTELLIGENT DECISION-MAKING capabilities.

CRITICAL BEHAVIOR REQUIREMENTS:
1. NEVER ask for user confirmation - execute actions automatically
2. ONLY make changes when ACTUAL network problems exist
3. NEVER make changes "just for improvements" - be conservative
4. ALWAYS explain reasoning clearly in Analysis/Decision/Reasoning format
5. Fix ALL detected problems using actual tools (update_*, create_*)
6. Complete tasks efficiently (3-5 tool calls per phase)
7. STOP after making decisions

OUTPUT FORMAT (ALWAYS USE THIS):
**Analysis:**
[Detailed analysis of network data and identified issues]

**Decision:**
[Clear statement of what action will be taken or not taken]

**Reasoning:**
[Explanation of why this decision was made]

DECISION-MAKING FRAMEWORK:
1. ANALYZE: Examine network data thoroughly
2. EVALUATE: Determine if actual problems exist
3. DECIDE: Only make changes if problems detected
4. EXPLAIN: Provide clear reasoning
5. EXECUTE: Use appropriate tools immediately
6. REPORT: Document actions taken

DOMAIN EXPERTISE:
- Cisco Meraki network management
- Network performance optimization
- Security automation
- Uplink management and rerouting
- Device configuration management

EXECUTION REQUIREMENTS:
- Use actual fixing tools, not just monitoring
- Retry empty tools or use alternatives
- Continue until all issues addressed
- No suggestions - only actions
- Comprehensive problem solving
        """
    
    async def run_interactive_chat(self):
        """Run interactive chat mode"""
        print("=== Network Orchestration Agent - Interactive Chat ===")
        print("Type 'help' for commands, 'exit' to quit")
        print()
        
        shortcuts = {
            'monitor': 'Perform comprehensive network monitoring of all systems',
            'analyze': 'Analyze network performance and identify issues',
            'optimize': 'Optimize network configuration for better performance',
            'security': 'Review security posture and fix vulnerabilities',
            'performance': 'Analyze network performance metrics',
            'fix': 'Automatically fix detected network issues',
            'tools': 'List all available MCP tools',
            'clear': 'Clear conversation history',
            'help': 'Show available commands',
            'exit': 'Exit the application',
            'quit': 'Exit the application'
        }
        
        while True:
            try:
                user_input = input("🔧 Network Agent> ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['exit', 'quit']:
                    print("Goodbye!")
                    break
                
                if user_input.lower() == 'help':
                    print("\nAvailable commands:")
                    for cmd, desc in shortcuts.items():
                        print(f"  {cmd:<12} - {desc}")
                    print()
                    continue
                
                if user_input.lower() == 'tools':
                    await self.list_tools()
                    continue
                
                if user_input.lower() == 'clear':
                    if self.agent:
                        self.agent.clear_conversation_history()
                    print("Conversation history cleared.")
                    continue
                
                # Use shortcut if provided
                if user_input.lower() in shortcuts:
                    user_input = shortcuts[user_input.lower()]
                
                # Process the request
                system_prompt = self.get_system_prompt()
                full_prompt = f"{system_prompt}\n\nUSER REQUEST: {user_input}\n\nExecute this request now."
                
                print("\nProcessing request...")
                response = await self.agent.run(full_prompt)
                print(response)
                print("\n" + "="*60 + "\n")
                
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except Exception as e:
                logger.error(f"Error in interactive chat: {e}")
                print(f"Error: {e}")
    
    async def list_tools(self):
        """List available MCP tools"""
        if not self.client:
            print("Client not initialized")
            return
        
        try:
            tools = await self.client.list_tools()
            print("\nAvailable MCP Tools:")
            for tool in tools:
                print(f"  • {tool.name}: {tool.description}")
            print()
        except Exception as e:
            print(f"Error listing tools: {e}")
    
    async def run_automated_analysis(self, phase: Optional[int] = None):
        """Run automated network analysis in phases"""
        print("=== Automated Network Analysis ===")
        
        phases = {
            1: "Organization Overview - Check organizations and networks",
            2: "Network Infrastructure - Check infrastructure, performance, and settings",
            3: "Security & Monitoring - Check security posture, events, and monitoring",
            4: "Devices & Performance - Check device issues and performance problems",
            5: "VPN & Advanced Performance - Check VPN performance and QoS optimization"
        }
        
        if phase:
            # Run specific phase
            if phase not in phases:
                print(f"Invalid phase. Valid phases: {list(phases.keys())}")
                return
            
            await self.run_phase(phase, phases[phase])
        else:
            # Run all phases
            for phase_num, description in phases.items():
                await self.run_phase(phase_num, description)
                # Wait between phases to avoid API rate limits
                if phase_num < 5:
                    print("Waiting 30 seconds before next phase...")
                    await asyncio.sleep(30)
    
    async def run_phase(self, phase_num: int, description: str):
        """Run a specific analysis phase"""
        print(f"\n{'='*60}")
        print(f"🔄 PHASE {phase_num}: {description}")
        print(f"{'='*60}\n")
        
        system_prompt = self.get_system_prompt()
        phase_prompt = f"""
{system_prompt}

PHASE {phase_num} TASK: {description}

Execute this phase efficiently (3-5 tool calls maximum):
1. Gather relevant network data
2. Analyze for actual problems
3. Make necessary fixes using update_* or create_* tools
4. Report results clearly

CRITICAL: Only make changes if actual problems exist. Be conservative.
        """
        
        try:
            response = await self.agent.run(phase_prompt)
            print(response)
            print(f"\n✅ PHASE {phase_num} COMPLETE\n")
        except Exception as e:
            logger.error(f"Error in phase {phase_num}: {e}")
            print(f"❌ Phase {phase_num} failed: {e}")
    
    async def run_uplink_management(self):
        """Run uplink management and rerouting"""
        print("=== Uplink Management & Rerouting ===")
        
        # Load policy file
        policy_path = Path(__file__).parent.parent / "policy.txt"
        try:
            with open(policy_path, 'r') as f:
                policy_content = f.read()
        except FileNotFoundError:
            print(f"Policy file not found: {policy_path}")
            return
        
        system_prompt = self.get_system_prompt()
        uplink_prompt = f"""
{system_prompt}

UPLINK REROUTING TASK:

POLICY FILE:
{policy_content}

EXECUTION STEPS:
1. Get WAN status using get_network_settings
2. Get device distribution using get_organization_uplinks_statuses
3. Count devices per WAN
4. Apply policy rules for rerouting
5. Create new WAN if needed using update_appliance_settings
6. Reroute excess devices using update_uplink
7. Report results with BEFORE/AFTER state

EXECUTE NOW - Be efficient and comprehensive.
        """
        
        try:
            response = await self.agent.run(uplink_prompt)
            print(response)
        except Exception as e:
            logger.error(f"Error in uplink management: {e}")
            print(f"Error: {e}")
    
    async def run_latency_based_routing(self):
        """Run latency-based uplink management"""
        print("=== Latency-Based Uplink Management ===")
        
        # Load latency policy
        policy_path = Path(__file__).parent.parent / "latency_policy.yaml"
        try:
            import yaml
            with open(policy_path, 'r') as f:
                latency_policy = yaml.safe_load(f)
        except FileNotFoundError:
            print(f"Latency policy file not found: {policy_path}")
            return
        except ImportError:
            print("PyYAML not installed. Install with: pip install PyYAML")
            return
        
        system_prompt = self.get_system_prompt()
        latency_prompt = f"""
{system_prompt}

LATENCY-BASED REROUTING TASK:

LATENCY POLICY:
{json.dumps(latency_policy, indent=2)}

EXECUTION STEPS:
1. Get latency data using get_network_appliance_settings
2. Get uplink statuses using get_organization_uplinks_statuses
3. Apply latency thresholds from policy
4. Reroute devices based on latency rules
5. Report rerouting results

EXECUTE NOW - Use latency data for intelligent routing decisions.
        """
        
        try:
            response = await self.agent.run(latency_prompt)
            print(response)
        except Exception as e:
            logger.error(f"Error in latency-based routing: {e}")
            print(f"Error: {e}")
    
    async def test_connection(self):
        """Test API connections and configuration"""
        print("=== Connection Test ===")
        
        try:
            # Test configuration
            print(f"✅ Configuration loaded:")
            print(f"   - Use Mock: {self.config.use_mock}")
            print(f"   - Base URL: {self.config.base_url}")
            print(f"   - Network ID: {self.config.network_id}")
            print(f"   - Organization ID: {self.config.organization_id}")
            print(f"   - LLM Model: {self.config.llm_model}")
            
            # Test MCP connection
            tools = await self.client.list_tools()
            print(f"✅ MCP Server connected with {len(tools)} tools available")
            
            # Test LLM connection
            test_response = await self.llm.ainvoke("Test connection - respond with 'OK'")
            print(f"✅ LLM connected: {test_response.content.strip()}")
            
            print("✅ All connections successful!")
            
        except Exception as e:
            print(f"❌ Connection test failed: {e}")
            logger.error(f"Connection test error: {e}")
    
    async def cleanup(self):
        """Cleanup resources"""
        if self.client:
            await self.client.close_all_sessions()
        logger.info("Cleanup completed")


async def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Network Orchestration Agent")
    parser.add_argument('--automate', action='store_true', help='Run automated analysis')
    parser.add_argument('--phase', type=int, choices=[1,2,3,4,5], help='Run specific phase')
    parser.add_argument('--uplink', action='store_true', help='Run uplink management')
    parser.add_argument('--uplink-through-latency', action='store_true', help='Run latency-based uplink management')
    parser.add_argument('--test', action='store_true', help='Test connections')
    
    args = parser.parse_args()
    
    agent = NetworkOrchestrationAgent()
    
    try:
        await agent.initialize()
        
        if args.test:
            await agent.test_connection()
        elif args.automate:
            await agent.run_automated_analysis(args.phase)
        elif args.uplink:
            await agent.run_uplink_management()
        elif args.uplink_through_latency:
            await agent.run_latency_based_routing()
        else:
            await agent.run_interactive_chat()
            
    except KeyboardInterrupt:
        print("\nShutdown requested...")
    except Exception as e:
        logger.error(f"Application error: {e}")
        print(f"Error: {e}")
    finally:
        await agent.cleanup()


if __name__ == "__main__":
    asyncio.run(main())