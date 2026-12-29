import subprocess
import time
import requests
import pathlib
import os

class ServerManager:
    def __init__(self, config, base_dir: pathlib.Path | None = None):
        self.config=config
        self.process = None
        self.base_dir = pathlib.Path(base_dir).resolve() if base_dir else pathlib.Path(__file__).resolve().parent
        self.base_url = f"http://localhost:{self.config['llm']['port']}"

    def start_server(self):
        #in python lo slash con le stringhe serve a concatenarle mettendo fra di loro il separatore dei percorsi del sistema operativo, 
        #quindi in questo caso viene creato il path del binario del server (come fare os.path.join) 
        binary = self.base_dir / self.config["llm"]["engine_path"]
        if not binary.exists():
            raise FileNotFoundError(f"Binario non trovato: {binary}")
        # dentro start_server(), prima del Popen:
        env = os.environ.copy()
        env["LD_LIBRARY_PATH"] = str(self.base_dir / "bin" / "llama")
        args = [
        str(binary),
        "--model", str(self.base_dir / self.config["llm"]["model_path"]),
        "--port", str(self.config["llm"]["port"]),
        "--ctx-size", str(self.config["llm"]["context_tokens"]),
        "--parallel", "1",
        "--n-gpu-layers", "99",
        ]
        print("Avvio con:", args)

        self.process = subprocess.Popen(args,cwd=self.base_dir,env=env)
        return self.process

    def wait_for_server(self, timeout=30):
        if self.process is None: # se il processo non è stato ancora creato viene sollevata un eccezione che poi dovra essere gestita
            raise RuntimeError("Server process not started.")
        scadenza = time.time() + timeout
        while time.time() < scadenza: #finche non si è superato il timeout 
            if self.process.poll() is not None:
                #None se il processo è ancora in esecuzione, se è terminato restituisce invece il codice di uscita del processo.
                return False          # quindi se il processo è terminato prima del timeout, ritorna False
            try:
                response = requests.get(f"{self.base_url}/health", timeout=1)
                if response.status_code == 200:
                    return True
            except requests.ConnectionError:
                pass
            time.sleep(1)
        return False
    
    def stop_server(self, timeout=5):
        if self.process is None:
            return

        if self.process.poll() is None: #se è ancora in esecuzione, allora lo termina
            self.process.terminate()
            try:
                self.process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()

        self.process = None