import requests


class OllamaRuntime:

    def generate(

        self,

        prompt,

        model="qwen2.5:7b"
    ):

        url = "http://localhost:11434/api/generate"

        payload = {

            "model": model,

            "prompt": prompt,

            "stream": False
        }

        response = requests.post(

            url,

            json=payload
        )

        return response.json().get(
            "response",
            ""
        )