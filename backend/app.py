from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
import os
import json

app = FastAPI()

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")


class AddressRequest(BaseModel):
    text: str


@app.post("/parse")
def parse_address(request: AddressRequest):
    prompt = f"""Extract JSON.

Input: "Alexanderplatz 4, Berlin, Germany, 10178"
Output: {{"street": "Alexanderplatz 4", "city": "Berlin", "country": "Germany", "postal": "10178"}}

Input: "Україна, 49000, Дніпропетровська обл., місто Дніпро, вул. Мечникова, будинок 10-Б, офіс 402"
Output: {{"street": "вул. Мечникова, будинок 10-Б, офіс 402", "city": "Дніпро", "country": "Україна", "postal": "49000"}}

Input: "{request.text}"
Output: {{"""

    try:
        print(f"Sending request to OLLAMA: {prompt}")
        response = requests.post(
            f"{OLLAMA_HOST}/api/generate",
            json={
                "model": "tinydolphin",
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.0
                }
            },
            timeout=30
        )
        data = response.json()
        raw_response = "{" + data.get("response", "{}")
        print(f"Raw response from OLLAMA: {raw_response}")

        result = extract_json(raw_response)
        return result

    except json.JSONDecodeError:
        print(f"Failed to parse JSON. Raw: {raw_response}")
        raise HTTPException(status_code=500, detail=f"Failed to parse JSON from model: {raw_response}")
    except ValueError as e:
         print(f"No valid JSON found. Raw: {raw_response}")
         raise HTTPException(status_code=500, detail=f"No valid JSON found in model response: {str(e)}")
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def extract_json(text: str) -> dict:
    """
    Attempts to extract a valid JSON object from a string.
    It searches for the first substring starting with '{' and ending with '}'
    that can be successfully parsed as JSON.
    """
    text = text.strip()
    
    # Simple case: the whole text is JSON
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Search for JSON object
    # We'll look for the first '{'
    start_indices = [i for i, char in enumerate(text) if char == '{']
    
    for start in start_indices:
        # For each start, look for the last '}' and work backwards
        # This is a heuristic; for nested JSON it might be tricky but 
        # for this use case we expect a single object.
        # A more robust way is to track brace balance, but let's try 
        # finding the matching closing brace.
        
        balance = 0
        for i in range(start, len(text)):
            if text[i] == '{':
                balance += 1
            elif text[i] == '}':
                balance -= 1
                
            if balance == 0:
                # Found a potential closing brace
                candidate = text[start:i+1]
                try:
                    return json.loads(candidate)
                except json.JSONDecodeError:
                    # Continue searching if this wasn't valid JSON
                    # (e.g. inside a string or comment, though less likely here)
                    continue
                    
    raise ValueError("Could not find valid JSON in response")
