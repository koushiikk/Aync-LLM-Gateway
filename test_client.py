"""
Test script for the Async Multi-LLM Gateway
Simulates client requests and tests the endpoint
"""

import httpx
import asyncio
import json
from datetime import datetime

async def test_query_endpoint():
    """Test the /query endpoint with a sample prompt"""
    
    async with httpx.AsyncClient() as client:
        url = "http://localhost:8000/query"
        
        test_prompt = "What are the main differences between supervised and unsupervised learning?"
        
        print("=" * 80)
        print("Testing Async Multi-LLM Gateway")
        print("=" * 80)
        print(f"\nSending prompt: {test_prompt}")
        print(f"Timestamp: {datetime.now()}\n")
        
        try:
            response = await client.post(
                url,
                json={"prompt": test_prompt},
                timeout=15.0  # Give it extra time for all LLMs
            )
            
            print(f"Status Code: {response.status_code}")
            print(f"Response Time: {datetime.now()}\n")
            
            if response.status_code == 200:
                data = response.json()
                print("Results from all LLMs:")
                print("-" * 80)
                
                for result in data['results']:
                    print(f"\nModel: {result['model']}")
                    print(f"Status: {result['status']}")
                    
                    if result['status'] == 'success':
                        print(f"Response Preview: {str(result['response'])[:100]}...")
                    elif result['status'] == 'timeout':
                        print("Response: Timed out after 10 seconds")
                    elif result['status'] == 'error':
                        print(f"Error: {result['error']}")
                
                print("\n" + "-" * 80)
                print(f"Message: {data['message']}")
            else:
                print(f"Error: {response.text}")
                
        except Exception as e:
            print(f"Connection Error: {str(e)}")
            print("\nMake sure:")
            print("1. FastAPI server is running (python main.py)")
            print("2. LLM backend services are accessible on localhost:8001, 8002, 8003")
            print("3. API keys are configured in .env file")

async def test_health_endpoint():
    """Test the /health endpoint"""
    
    async with httpx.AsyncClient() as client:
        url = "http://localhost:8000/health"
        
        try:
            response = await client.get(url)
            if response.status_code == 200:
                print("\n✓ Health check passed:")
                print(json.dumps(response.json(), indent=2))
            else:
                print(f"✗ Health check failed with status {response.status_code}")
        except Exception as e:
            print(f"✗ Could not reach health endpoint: {str(e)}")

async def test_root_endpoint():
    """Test the root endpoint"""
    
    async with httpx.AsyncClient() as client:
        url = "http://localhost:8000/"
        
        try:
            response = await client.get(url)
            if response.status_code == 200:
                print("\n✓ Root endpoint:")
                print(json.dumps(response.json(), indent=2))
            else:
                print(f"✗ Root endpoint failed with status {response.status_code}")
        except Exception as e:
            print(f"✗ Could not reach root endpoint: {str(e)}")

async def main():
    """Run all tests"""
    
    # Test basic connectivity
    print("\n1. Testing basic endpoints...")
    await test_health_endpoint()
    await test_root_endpoint()
    
    # Test the main query endpoint
    print("\n2. Testing query endpoint...")
    print("=" * 80)
    await test_query_endpoint()
    
    print("\n" + "=" * 80)
    print("Tests completed!")
    print("=" * 80)

if __name__ == "__main__":
    asyncio.run(main())
