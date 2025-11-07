#!/usr/bin/env python3
"""
Network Orchestration Agent - Main Entry Point
AI-powered automated network management system
"""

import sys
import asyncio
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from client.mcp_client import main

if __name__ == "__main__":
    print("🚀 Starting Network Orchestration Agent...")
    print("📋 AI-powered network management for Cisco Meraki")
    print("="*60)
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Network Orchestration Agent stopped by user")
    except Exception as e:
        print(f"❌ Error starting agent: {e}")
        sys.exit(1)