import subprocess
import webbrowser
import threading
import time

def start_server():
    subprocess.call(["python", "manage.py", "runserver"])

# Inicia o servidor em uma thread separada
threading.Thread(target=start_server).start()

# Aguarda um pouco para garantir que o servidor inicie
time.sleep(3)

# Abre o navegador
webbrowser.open("http://127.0.0.1:8000")
