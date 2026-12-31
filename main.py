import time
import json
import pathlib
from core.brain import Brain
from core.server_manager import ServerManager  
from audio.speech_to_text import SpeechToText

HOST = "localhost"

if __name__ == "__main__":
    base_dir = pathlib.Path(__file__).resolve().parent
    config_path = base_dir / "config" / "settings.json"
    try:
        with open(config_path, encoding="utf-8") as f:
            config = json.load(f)
    except FileNotFoundError:
        print(f"File di configurazione non trovato: {config_path}")
        exit(1)
    except json.JSONDecodeError as e:
        print(f"Errore nella lettura del file di configurazione: {e}")
        exit(1)

    try:
        with open(base_dir / "config" / "system_prompt.txt", "r", encoding="utf-8") as file:
            system_prompt = file.read()
    except FileNotFoundError:
            print(f"File system_prompt.txt non trovato nella cartella config.")
            exit(1)
    except Exception as e:
            print(f"Errore nella lettura del file system_prompt.txt: {e}")
            exit(1)
    
    manager = ServerManager(config, base_dir=base_dir)
    manager.start_server()
    try:
        if manager.wait_for_server():
            ears = SpeechToText(lang=config["language"])
            testo = ears.transcribe("prova.wav")
            print(testo)
            brain = Brain(system_prompt=system_prompt, port=config["llm"]["port"], host=HOST)
            print("Elisa è pronta!")
            if testo:
                print(f"Elisa: {brain.ask(testo)}")
            brain = Brain(system_prompt=system_prompt, port=config["llm"]["port"], host=HOST)
            print("Elisa è pronta!")
            time.sleep(5)
            while True:
                user_input = input("Tu: ")
                if user_input.lower() in ["exit", "quit","esci"]:
                    print("Uscita dal programma.")
                    break
                response = brain.ask(user_input)
                print(f"Elisa: {response}")
        else:
            print("Elisa non ha fatto in tempo!")
    finally:
        manager.stop_server()
        print("Elisa è andata via.")
