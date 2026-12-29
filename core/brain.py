import requests

class Brain:
    def __init__(self, system_prompt, port, host="localhost"):
        
        self.messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]
        self.port = port
        self.host = host

    def ask(self, user_text):
        self.messages.append({"role": "user", "content": user_text})
        risposta = requests.post(f"http://{self.host}:{self.port}/v1/chat/completions", json={"messages": self.messages})
        testo = risposta.json()["choices"][0]["message"]["content"]
        self.messages.append({"role": "assistant", "content": testo})
        return testo
        
