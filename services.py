import httpx
import os
from dotenv import load_dotenv
from retries import retry_decorator
load_dotenv()
LLM1_key = os.getenv('LLM1_key')

@retry_decorator
async def call_llm1_app(prompt: str):
    headers = {
        'Authorization' : f'Bearer {LLM1_key}'

    }
    payload = {
        'model': 'LLM1',
        'message': [{
            'role' :'user',
            'content':prompt
        }]
    }
    async with httpx.AsyncClient() as client:
        response = await client.post('http://localhost:8001/llm1', json = payload, headers = headers)
        return response.json()
    


