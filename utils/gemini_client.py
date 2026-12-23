"""
Client pour l'API Google Gemini (gratuit)
"""

import requests


class GeminiClient:
    def __init__(self, api_key):
        self.api_key = api_key.strip().replace("\n", "").replace("\r", "").replace(" ", "")
        self.url = "https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent"

    def generate(self, prompt):
        headers = {"Content-Type": "application/json"}
        data = {
            "contents": [{
                "parts": [{
                    "text": f"Tu es un assistant vocal français. Réponds très brièvement en 1-2 phrases.\n\nUtilisateur: {prompt}"
                }]
            }],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 150
            }
        }
        try:
            r = requests.post(
                f"{self.url}?key={self.api_key}",
                headers=headers,
                json=data,
                timeout=30
            )
            if r.status_code == 200:
                return r.json()["candidates"][0]["content"]["parts"][0]["text"]
            return f"Erreur API {r.status_code}: {r.text[:100]}"
        except Exception as e:
            return f"Erreur: {e}"
