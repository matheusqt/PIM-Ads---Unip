import subprocess
import os

def perguntar_ia(pergunta):
    # Caminho EXATO da pasta onde estão o exe + manual
    base_path = os.path.join(os.path.dirname(__file__))

    exe_path = os.path.join(base_path, "ia_chatbot.exe")

    proc = subprocess.Popen(
        [exe_path],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        cwd=base_path  # <-- ESSA LINHA É MUITO IMPORTANTE
    )

    resposta, _ = proc.communicate(pergunta)
    return resposta

import os

print(os.listdir("ChatIA"))