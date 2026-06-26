#!/usr/bin/env python
"""Test Delta Exchange API connection with whitelisted IP."""

import asyncio
import sys
sys.path.insert(0, "backend")

from app.exchanges.delta_exchange import DeltaExchange

async def test_delta():
    delta = DeltaExchange()
    
    print("Testing Delta Exchange India API...")
    print(f"Base URL: {delta.base_url}")
    print(f"API Key: {delta.api_key[:20]}...")
    print()
    
    # Test connection
    print("1. Testing connection...")
    connected = await delta.connect()
    print(f"   Connected: {connected}")
    print()
    
    # Test balance
    print("2. Testing balance...")
    balance = await delta.get_balance()
    print(f"   Balance: {balance}")
    print()
    
    # Test price
    print("3. Testing BTC price...")
    btc_price = await delta.get_price("BTC")
    print(f"   BTC Price: ${btc_price:.2f}")
    print()
    
    # Test ETH price
    print("4. Testing ETH price...")
    eth_price = await delta.get_price("ETH")
    print(f"   ETH Price: ${eth_price:.2f}")
    print()
    
    print("✅ Delta Exchange API is working!")
    
    await delta.close()

if __name__ == "__main__":
    asyncio.run(test_delta())
