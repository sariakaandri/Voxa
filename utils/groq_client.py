import requests

class GroqClient:
    def __init__(self, api_key):
        self.api_key = api_key.strip()
        self.url = "https://api.groq.com/openai/v1/chat/completions"

    def generate(self, prompt):
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "openai/gpt-oss-20b",
            "messages": [
                {"role": "system", "content": "Tu es un assistant vocal français. Réponds très brièvement."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 150
        }
        try:
            r = requests.post(self.url, headers=headers, json=data, timeout=60)
            if r.status_code == 200:
                return r.json()["choices"][0]["message"]["content"]
            else:
                try:
                    err = r.json().get("error", {}).get("message", r.text)
                except Exception:
                    err = r.text
                return f"Erreur API: {r.status_code}: {err}"
            
        except Exception as e:
            return f"Erreur: {e}"