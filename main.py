import FreeSimpleGUI as sg
from Interface.layouts import get_layout_principal, get_layout_cadastro, get_layout_login
from Interface.telas import tela_admin_crud, tela_aluno, tela_professor
from Users.usuarios import cadastrar_usuario, login_usuario

# Cria a janela principal
def main():
    
    window_principal = sg.Window('Sistema Acadêmico - UNIP', get_layout_principal())

    while True:
        event, values = window_principal.read()

        if event in (sg.WINDOW_CLOSED, 'Sair'):
            break

        elif event == 'Cadastrar':
            window_principal.hide()
            window_cadastro = sg.Window('Cadastro de Usuário', get_layout_cadastro())

            while True:
                e, v = window_cadastro.read()
                if e in (sg.WINDOW_CLOSED, 'Voltar'):
                    window_cadastro.close()
                    window_principal.un_hide()
                    break

                elif e == 'Cadastrar':
                    msg = cadastrar_usuario(v['-NOME-'], v['-EMAIL-'], v['-SENHA-'], v['-DATA-'], v['-TIPO-'])
                    window_cadastro['-RESULTADO-'].update(msg)

                    if "Usuário cadastrado com sucesso" in msg:
                        sg.popup('Usuário cadastrado com sucesso! Faça login para continuar.')
                        window_cadastro.close()
                        window_principal.un_hide()
                        break

        elif event == 'Login':
            window_principal.hide()
            window_login = sg.Window('Login', get_layout_login(), finalize=True)

            while True:
                e, v = window_login.read()
                if e in (sg.WINDOW_CLOSED, 'Voltar'):
                    window_login.close()
                    window_principal.un_hide()
                    break

                elif e == 'Login':
                    resultado = login_usuario(v['-RA-'], v['-SENHA-'])
                    if resultado["status"]:
                        nome = resultado["nome"]
                        tipo = resultado["tipo"]
                        usuario_id = resultado.get("id")
                        ra_usuario = v['-RA-']
                        window_login.close()

                        print(f"Tipo detectado: {tipo}, Nome: {nome}, RA: {ra_usuario}")

                        if tipo == "admin":
                            tela_admin_crud(nome)
                        elif tipo == "professor":
                            tela_professor(nome, tipo=tipo, usuario_id=usuario_id, ra_professor=ra_usuario)
                        else:
                            tela_aluno(nome, ra_usuario)

                        window_principal.un_hide()
                        break
                    else:
                        window_login['-RESULTADO-'].update(resultado["mensagem"])

    window_principal.close()


if __name__ == '__main__':
    main()
