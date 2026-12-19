import requests


class OllamaRuntime:
    def generate(self, prompt, model="qwen2.5:7b", timeout=120):
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": model, "prompt": prompt, "stream": False},
            timeout=timeout,
        )
        response.raise_for_status()
        text = (response.json().get("response") or "").strip()
        if not text:
            raise RuntimeError("Ollama رجع رد فاضي (الموديل موجود؟)")
        return text
