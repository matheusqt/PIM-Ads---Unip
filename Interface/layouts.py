import FreeSimpleGUI as sg
import os
from PIL import Image

# TELA INICIAL
def get_layout_principal():
    caminho_logo = os.path.abspath(os.path.join("Interface", "assets", "unip_logo.png"))
    print("Logo tela principal:", caminho_logo, "| Existe?", os.path.exists(caminho_logo))  # debug

    layout = [
        [sg.Image(filename=caminho_logo, key='-LOGO-')],
        [sg.Text("Bem-vindo ao Sistema Acadêmico UNIP", font=("Helvetica", 14))],
        [sg.Button("Login"), sg.Button("Cadastrar"), sg.Button("Sair")]
    ]
    return layout

# TELA DE CADASTRO
def get_layout_cadastro():
    layout = [
        [sg.Text("Nome:"), sg.Input(key='-NOME-')],
        [sg.Text("Email:"), sg.Input(key='-EMAIL-')],
        [sg.Text("Senha:"), sg.Input(key='-SENHA-', password_char='*')],
        [sg.Text("Data de Nascimento:"), sg.Input(key='-DATA-')],
        [sg.Text("Tipo:"), sg.Combo(["aluno", "professor", "admin"], key='-TIPO-')],
        [sg.Button("Cadastrar"), sg.Button("Voltar")],
        [sg.Text("", key='-RESULTADO-', size=(40, 2))]
    ]
    return layout

# TELA DE LOGIN
def get_layout_login():
    caminho_logo_original = os.path.abspath(os.path.join("Interface", "assets", "unip_logo.png"))
    caminho_logo_temp = os.path.abspath(os.path.join("Interface", "assets", "unip_logo_login_resized.png"))

    if os.path.exists(caminho_logo_original):
        img = Image.open(caminho_logo_original)
        img = img.resize((250, 200))  
        img.save(caminho_logo_temp)

    layout = [
        [sg.Push(), sg.Image(filename=caminho_logo_temp, key='-LOGO-LOGIN-', pad=(0, 15)), sg.Push()],
        [sg.Text("RA:"), sg.Input(key='-RA-')],
        [sg.Text("Senha:"), sg.Input(key='-SENHA-', password_char='*')], 
        [sg.Push(), sg.Button("Login", size=(10, 1)), sg.Button("Voltar", size=(10, 1)), sg.Push()],
        [sg.Text("", key='-RESULTADO-', size=(40, 2), justification='center')]
    ]
    return layout
