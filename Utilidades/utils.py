import hashlib
import random
from datetime import datetime

# Criptografia de senha
def criptografar_senha(senha):
    return hashlib.sha256(senha.encode()).hexdigest()

# Função para gerar RA aleatoriamente 
def gerar_ra():
    ano = datetime.now().year
    numero = random.randint(1000, 9999)
    return f"RA{ano}{numero}"
