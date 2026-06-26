#!/usr/bin/env python
"""Test CoinSwitch PRO API endpoints to find the correct ones."""

import asyncio
import httpx
import json
from dotenv import load_dotenv
import os

load_dotenv("backend/.env")

API_KEY = os.getenv("COINSWITCH_API_KEY")
API_SECRET = os.getenv("COINSWITCH_API_SECRET")
BASE_URL = "https://coinswitch.co"  # Correct base URL from docs

async def test_endpoint(method, endpoint, authenticated=False, params=None):
    """Test an API endpoint."""
    headers = {"api-key": API_KEY}
    if authenticated:
        # Add HMAC-SHA256 signature
        import hashlib
        import hmac
        timestamp = str(int(__import__('time').time()))
        query_string = ""
        if params:
            query_string = "&".join(f"{k}={v}" for k, v in sorted(params.items()))
        signature_string = method + timestamp + endpoint + query_string + ""
        signature = hmac.new(
            API_SECRET.encode("utf-8"),
            signature_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        headers["signature"] = signature
        headers["timestamp"] = timestamp
    
    url = f"{BASE_URL}{endpoint}"
    
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            if method == "GET":
                resp = await client.get(url, headers=headers, params=params)
            
            print(f"\n{'='*80}")
            print(f"URL: {url}")
            print(f"Status: {resp.status_code}")
            print(f"Headers sent: {headers}")
            
            if resp.status_code == 200:
                try:
                    data = resp.json()
                    print(f"Response type: {type(data)}")
                    if isinstance(data, dict):
                        print(f"Response keys: {list(data.keys())}")
                    print(f"\nResponse (first 1000 chars):")
                    print(json.dumps(data, indent=2)[:1000])
                except:
                    print(f"Response (not JSON, first 500 chars): {resp.text[:500]}")
            else:
                print(f"Error: {resp.text[:500]}")
                
    except Exception as e:
        print(f"Exception: {e}")

async def main():
    print("Testing CoinSwitch PRO API Endpoints...")
    print(f"API Key: {API_KEY[:20]}...")
    
    # Test balance endpoints
    print("\n\n### TESTING BALANCE ENDPOINTS ###")
    
    balance_endpoints = [
        "/trade/api/v2/futures/wallet_balance",
    ]
    
    for endpoint in balance_endpoints:
        await test_endpoint("GET", endpoint, authenticated=True)
        await asyncio.sleep(1)  # Rate limit
    
    # Test price endpoints
    print("\n\n### TESTING PRICE ENDPOINTS ###")
    
    price_endpoints = [
        ("/trade/api/v2/futures/ticker", {"symbol": "BTCUSDT", "exchange": "EXCHANGE_2"}),
    ]
    
    for endpoint, params in price_endpoints:
        await test_endpoint("GET", endpoint, authenticated=False, params=params)
        await asyncio.sleep(1)
    
    print("\n\n### TESTING COMPLETE ###")

if __name__ == "__main__":
    asyncio.run(main())
