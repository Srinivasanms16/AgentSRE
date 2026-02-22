#!/usr/bin/env python3
"""
Entry point for the Agentic SRE System
"""
import asyncio
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.main import demo_scenario

if __name__ == "__main__":
    asyncio.run(demo_scenario())
