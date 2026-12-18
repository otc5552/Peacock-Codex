class OllamaClient:

    def __init__(self):

        self.base_url = "http://localhost:11434/api/chat"

    def generate(
        self,
        model,
        prompt,
        timeout=600
    ):

        print(f"\n🚀 جاري إرسال الطلب إلى: {model}")

        try:

            try:

                import requests

            except ImportError:

                return "Error: requests is not installed. Run: pip install -r requirements.txt"

            response = requests.post(

                self.base_url,

                json={

                    "model": model,

                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],

                    "stream": False
                },

                timeout=timeout
            )

            print(f"✅ Status Code: {response.status_code}")

            data = response.json()

            print("✅ تم استلام الرد")

            return data["message"]["content"]

        except requests.exceptions.Timeout:

            return "⏱️ انتهى وقت الانتظار"

        except requests.exceptions.ConnectionError:

            return "❌ فشل الاتصال بـ Ollama"

        except Exception as e:

            return f"❌ Error: {str(e)}"
