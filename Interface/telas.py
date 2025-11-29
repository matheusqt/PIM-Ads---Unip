import FreeSimpleGUI as sg
from datetime import date
from Users.usuarios import salvar_atividade,listar_usuarios, buscar_usuarios,atualizar_usuario, excluir_usuario, adicionar_usuario,salvar_notas, buscar_notas
from Database.frequencias import registrar_frequencia, listar_frequencias_aluno
from Database.conexao import conectar
from Database.turmas import listar_turmas_professor,listar_alunos_turma,adicionar_aluno_turma,remover_aluno_turma,criar_turma,excluir_turma,listar_alunos_disponiveis    
from Database.listaUsuarios import listar_todos_alunos
from ChatIA.perguntar import perguntar_ia
sg.theme('LightGray1')

# TELA DO DIRETOR
def tela_admin_crud(nome):
    def atualizar_tabela(filtro_nome=None, filtro_ra=None):
        if filtro_nome or filtro_ra:
            dados = buscar_usuarios(filtro_nome, filtro_ra)
        else:
            dados = listar_usuarios()
        return [[str(x) for x in linha] for linha in dados]

    tabela_dados = atualizar_tabela()

    layout = [
        [sg.Text(f"Painel do Diretor - {nome}", font=('Arial', 14))],
        [sg.Text("Buscar por Nome:"), sg.Input(key='-BUSCA_NOME-', size=(20,1)),
         sg.Text("RA:"), sg.Input(key='-BUSCA_RA-', size=(10,1)),
         sg.Button('Buscar'), sg.Button('Atualizar Lista')],
        [sg.Table(
            headings=['ID', 'Nome', 'Email', 'Nascimento', 'Tipo', 'RA'],
            values=tabela_dados,
            key='-TABELA-',
            auto_size_columns=True,
            enable_events=True,
            justification='center',
            num_rows=10
        )],
        [sg.Button('Adicionar Usuário', button_color=('white', "#119105")),
         sg.Button('Chat de apoio IA'),
         sg.Button('Editar', button_color=('white', "#0078D7")),
         sg.Button('Excluir', button_color=("white", "#d6140d")),
         sg.Button('Voltar')],
        [sg.Text('', key='-MSG-', size=(50,1))]
    ]

    window = sg.Window('Gerenciar Usuários', layout, finalize=True)

    while True:
        event, values = window.read()
        if event in (sg.WINDOW_CLOSED, 'Voltar'):
            break

        elif event == 'Buscar':
            nome_filtro = values['-BUSCA_NOME-']
            ra_filtro = values['-BUSCA_RA-']
            tabela_dados = atualizar_tabela(nome_filtro, ra_filtro)
            window['-TABELA-'].update(tabela_dados)

        elif event == 'Atualizar Lista':
            tabela_dados = atualizar_tabela()
            window['-TABELA-'].update(tabela_dados)
        elif event == 'Chat de apoio IA':
            tela_chat_ia()

        elif event == 'Adicionar Usuário':
            layout_add = [
                [sg.Text("Adicionar Novo Usuário", font=("Arial", 14, "bold"))],
                [sg.Text("Nome:"), sg.Input(key='-NOME-')],
                [sg.Text("Email:"), sg.Input(key='-EMAIL-')],
                [sg.Text("Data de Nascimento (YYYY-MM-DD):"), sg.Input(key='-NASC-')],
                [sg.Text("Tipo:"), sg.Combo(['admin', 'professor', 'aluno'], key='-TIPO-', default_value='aluno')],
                [sg.Button("Salvar", button_color=('white', "#119105")),
                sg.Button("Cancelar", button_color=("white", "#d6140d"))]
            ]
            win_add = sg.Window("Adicionar Usuário", layout_add, modal=True)

            while True:
                e_add, v_add = win_add.read()
                if e_add in (sg.WINDOW_CLOSED, "Cancelar"):
                    break
                elif e_add == "Salvar":
                    try:
                        resultado = adicionar_usuario(
                            v_add['-NOME-'],
                            v_add['-EMAIL-'],
                            v_add['-NASC-'],
                            v_add['-TIPO-']
                        )
                        sg.popup(resultado)
                        tabela_dados = atualizar_tabela()
                        window['-TABELA-'].update(values=tabela_dados)
                        break
                    except Exception as erro:
                        sg.popup_error(f"Erro ao adicionar usuário:\n{erro}")
            win_add.close()

        elif event == 'Editar':
            selecionado = values['-TABELA-']

            if not selecionado:
                sg.popup(" Selecione um usuário antes de editar.")
                continue
            try:
                indice = int(selecionado[0])
                linha = tabela_dados[indice]
                if not isinstance(linha, (list, tuple)) or len(linha) < 6:
                    sg.popup("Erro ao ler dados do usuário selecionado.")
                    continue
                id_usuario = linha[0]
                nome = linha[1]
                email = linha[2]
                nascimento = linha[3]
                tipo = linha[4]

                layout_editar = [
                    [sg.Text("Editar Usuário", font=("Arial", 14, "bold"))],
                    [sg.Text("ID:"), sg.Input(id_usuario, key='-ID-', readonly=True, visible=False)],
                    [sg.Text("Nome:"), sg.Input(nome, key='-NOME-')],
                    [sg.Text("Email:"), sg.Input(email, key='-EMAIL-')],
                    [sg.Text("Nascimento:"), sg.Input(nascimento, key='-NASCIMENTO-')],
                    [sg.Text("Tipo:"), sg.Combo(['admin', 'professor', 'aluno'], default_value=tipo, key='-TIPO-')],
                    [sg.Button("Salvar", button_color=('white', "#119105")),
                    sg.Button("Cancelar", button_color=("white", "#d6140d"))]
                ]
                janela_editar = sg.Window("Editar Usuário", layout_editar, modal=True)

                while True:
                    e, v = janela_editar.read()
                    if e in (sg.WINDOW_CLOSED, "Cancelar"):
                        break
                    elif e == "Salvar":
                        try:
                            resultado = atualizar_usuario(
                                id_usuario,             
                                v['-NOME-'],
                                v['-EMAIL-'],
                                v['-NASCIMENTO-'],
                                v['-TIPO-']
                            )
                            sg.popup("✅ Usuário atualizado com sucesso!", resultado)
                            tabela_dados = atualizar_tabela()
                            window['-TABELA-'].update(values=tabela_dados)
                            break
                        except Exception as erro:                            
                            sg.popup(f"Erro ao atualizar usuário: {erro}")
                janela_editar.close()
            except Exception as e:
                sg.popup(f"Erro ao editar usuário: {e}")

        elif event == "Excluir":
            selecionado = values['-TABELA-']

            if not selecionado:
                sg.popup("Selecione um usuário para excluir.")
                continue
            try:
                indice = int(selecionado[0])
                linha = tabela_dados[indice]

                if isinstance(linha, (list, tuple)):
                    id_usuario = linha[0]
                else:
                    sg.popup("Erro: formato de linha inválido.")
                    continue
                
                confirmar = sg.popup_yes_no(f"Tem certeza que deseja excluir o usuário {linha[1]} (ID: {id_usuario})?")
                if confirmar == "Yes":
                    excluir_usuario(id_usuario)
                    sg.popup("Usuário excluído com sucesso!")

                    tabela_dados = atualizar_tabela()
                    window['-TABELA-'].update(values=tabela_dados)

            except Exception as e:
                sg.popup(f"Erro ao excluir usuário: {e}")

    window.close()

# TELA DO PROFESSOR
def tela_professor(nome, tipo=None, usuario_id=None, ra_professor=None):
    layout = [
        [sg.Text(f"Bem-vindo, {nome} (Professor)", font=('Arial', 14))],
        [sg.Button('Editar Turmas')],
        [sg.Button('Enviar Atividades')],
        [sg.Button('Lançar Notas')],
        [sg.Button('Lançar Frequência')],
        [sg.Button('Ver Alunos')],
        [sg.Button('Chat de apoio IA')],
        [sg.Button('Voltar')]
    ]

    window = sg.Window('Painel do Professor', layout)

    while True:
        event, values = window.read()
        if event in (sg.WINDOW_CLOSED, 'Voltar'):
            break
        elif event == 'Editar Turmas':
            try:
                janela_editar_turmas(ra_professor)
            except Exception as e:
                sg.popup_error(f"Erro ao abrir janela de turmas:\n{e}")
        elif event == 'Enviar Atividades':
            tela_lancar_atividades(ra_professor)
        elif event == 'Lançar Notas':
            usuario = {"tipo": "professor", "id": usuario_id, "nome": nome}
            tela_lancar_notas(usuario)
        elif event == 'Lançar Frequência':           
            tela_lancar_frequencia(ra_professor)
        elif event == 'Ver Alunos':
            alunos = listar_todos_alunos()
        elif event == 'Chat de apoio IA':
            tela_chat_ia()
            if not alunos:
                sg.popup("Nenhum aluno cadastrado.", title="Lista de Alunos")
            else:
                lista_texto = "\n".join([f"{a[0]} - {a[1]}" for a in alunos])
                sg.popup_scrolled(lista_texto, title="📘 Alunos Cadastrados", size=(40, 15))

    window.close()

# TELA DO PROFESSOR LANÇAR FREQUÊNCIA
def tela_lancar_frequencia(ra_professor):
    turmas = listar_turmas_professor(ra_professor)
    layout = [
        [sg.Text("Selecione a Turma:")],
        [sg.Combo([f"{t[0]} - {t[1]}" for t in turmas], key="-TURMA-")],
        [sg.Button("Carregar Alunos", key="-CARREGAR-")],
        [sg.Text("_"*60)],
        [sg.Text("Data:"), sg.Input(default_text=str(date.today()), key="-DATA-")],
        [sg.Text("Alunos:"), sg.Listbox([], size=(40, 10), key="-ALUNOS-", select_mode="multiple")],
        [sg.Button("Marcar Presente", button_color=('white', "#119105"),key="-PRESENTE-"),
        sg.Button("Marcar Ausente",button_color=("white", "#d6140d"),key="-AUSENTE-")],
        [sg.Button("Voltar")]
    ]

    window = sg.Window("Lançar Frequência", layout, modal=True)

    alunos = []

    while True:
        event, values = window.read()
        if event in (sg.WINDOW_CLOSED, "Voltar"):
            break
        elif event == "-CARREGAR-":
            if values["-TURMA-"]:
                id_turma = int(values["-TURMA-"].split(" - ")[0])
                alunos = listar_alunos_turma(id_turma)
                nomes = [f"{a[0]} - {a[1]}" for a in alunos]
                window["-ALUNOS-"].update(nomes)
        elif event in ("-PRESENTE-", "-AUSENTE-"):
            if values["-ALUNOS-"] and values["-TURMA-"]:
                id_turma = int(values["-TURMA-"].split(" - ")[0])
                presenca = 1 if event == "-PRESENTE-" else 0
                data_frequencia = values["-DATA-"]
                for aluno in values["-ALUNOS-"]:
                    ra = aluno.split(" - ")[0]
                    registrar_frequencia(id_turma, ra, data_frequencia, presenca)
                sg.popup("Frequência registrada com sucesso!")
            else:
                sg.popup("Selecione pelo menos uma turma e aluno(s).")

    window.close()

# TELA VER FREQUÊNCIA DO ALUNO
def tela_ver_frequencia(ra_aluno):
    frequencias = listar_frequencias_aluno(ra_aluno)

    if not frequencias:
        sg.popup("Nenhuma frequência registrada para este aluno.")
        return

    materias = {}
    for nome_turma, _, presenca in frequencias:
        if nome_turma not in materias:
            materias[nome_turma] = {'presencas': 0, 'faltas': 0}
        if presenca == 1:
            materias[nome_turma]['presencas'] += 1
        else:
            materias[nome_turma]['faltas'] += 1

    layout = [
        [sg.Text("Minhas Frequências", font=("Arial", 14, "bold"))],
    ]

    for nome, dados in materias.items():
        layout += [
            [sg.Text(f"📘 {nome}", font=("Arial", 12, "bold"))],
            [sg.Text(f"   Presenças: {dados['presencas']}   |   Faltas: {dados['faltas']}")],
            [sg.HorizontalSeparator()]
        ]

    layout.append([sg.Button("Fechar", size=(8,1), button_color=("white", "#d6140d"))])

    janela = sg.Window("Frequência do Aluno", layout)

    while True:
        event, _ = janela.read()
        if event in (sg.WIN_CLOSED, "Fechar"):
            break

    janela.close()

# TELA DO PROFESSOR PARA EDITAR TURMAS
def janela_editar_turmas(ra_professor):
    turmas = listar_turmas_professor(ra_professor)
    nomes_turmas = [f"{t[1]} - {t[2]}" for t in turmas]

    layout = [
        [sg.Text("Turmas do Professor:")],
        [sg.Listbox(values=nomes_turmas, size=(40, 5), key='-TURMAS-', enable_events=True)],
        [sg.Button("Criar Nova Turma",button_color=('white', "#119105")),
        sg.Button("Excluir Turma", button_color=("white", "#d6140d")), 
        sg.Button("Fechar",button_color=("white", "#d6140d"))],
        [sg.HorizontalSeparator()],
        [sg.Text("Alunos da Turma Selecionada:")],
        [sg.Listbox(values=[], size=(40, 8), key='-ALUNOS-')],
        [sg.Input(key='-RA_ALUNO-', size=(20,1), tooltip="RA do aluno para adicionar/remover")],
        [sg.Button("Ver Alunos Disponíveis"),
        sg.Button("Adicionar Aluno",button_color=('white', "#119105")),
        sg.Button("Remover Aluno",button_color=("white", "#d6140d"))]
    ]

    janela = sg.Window("Editar Turmas", layout)
    id_turma_selecionada = None

    while True:
        e, v = janela.read()
        if e in (sg.WINDOW_CLOSED, "Fechar"):
            break

        if e == "Criar Nova Turma":
            nome = sg.popup_get_text("Nome da turma:")
        
            descricao = sg.popup_get_text("Descrição da turma:")
            if nome:
                criar_turma(nome, descricao or "", ra_professor)
                sg.popup("Turma criada com sucesso!")
                janela.close()
                return janela_editar_turmas(ra_professor)

        if e == '-TURMAS-':
            if v['-TURMAS-']:
                index = nomes_turmas.index(v['-TURMAS-'][0])
                id_turma_selecionada = turmas[index][0]
                alunos = listar_alunos_turma(id_turma_selecionada)
                janela['-ALUNOS-'].update([f"{a[0]} - {a[1]}" for a in alunos])

        if e == "Excluir Turma" and id_turma_selecionada:
            turma_nome = v['-TURMAS-'][0]
            confirmar = sg.popup_yes_no(f"Tem certeza que deseja excluir a turma:\n\n{turma_nome}?")
            if confirmar == "Yes":
                msg = excluir_turma(id_turma_selecionada)
                sg.popup(msg)
                janela.close()
                return janela_editar_turmas(ra_professor)

        if e == "Adicionar Aluno" and id_turma_selecionada:
            ra_aluno = v['-RA_ALUNO-'].strip()
            if not ra_aluno:
                sg.popup_ok(" Você precisa digitar o RA do aluno antes de adicionar.", title="Aviso")
                continue
            msg = adicionar_aluno_turma(id_turma_selecionada, ra_aluno)
            sg.popup(msg)
            alunos = listar_alunos_turma(id_turma_selecionada)
            janela['-ALUNOS-'].update([f"{a[0]} - {a[1]}" for a in alunos])

        if e == "Remover Aluno" and id_turma_selecionada:
            ra_aluno = v['-RA_ALUNO-'].strip()
            if not ra_aluno:
                sg.popup_ok(" Você precisa digitar o RA do aluno antes de remover.", title="Aviso")
                continue
            msg = remover_aluno_turma(id_turma_selecionada, ra_aluno)
            sg.popup(msg)
            alunos = listar_alunos_turma(id_turma_selecionada)
            janela['-ALUNOS-'].update([f"{a[0]} - {a[1]}" for a in alunos])

        if e == "Ver Alunos Disponíveis" and id_turma_selecionada:
            alunos_disp = listar_alunos_disponiveis(id_turma_selecionada)
            if not alunos_disp:
                sg.popup("Todos os alunos já estão matriculados nesta turma!", title="Aviso")
            else:
                dados_tabela = [[a[0], a[1]] for a in alunos_disp]

                layout_disp = [
                    [sg.Text(" Alunos Disponíveis para Adicionar", font=("Segoe UI", 13, "bold"), pad=(5, 10))],
                    [sg.Table(
                        values=dados_tabela,
                        headings=["RA", "Nome"],
                        justification="left",
                        num_rows=min(15, len(dados_tabela)),
                        auto_size_columns=False,
                        col_widths=[12, 40],
                        alternating_row_color="#f0f0f0",
                        header_background_color="#0078D7",
                        header_text_color="white",
                        font=("Segoe UI", 10),
                        key="-TABELA_ALUNOS_DISP-",
                        enable_events=True,
                        select_mode=sg.TABLE_SELECT_MODE_BROWSE
                    )],
                    [sg.Button("Adicionar Selecionado", button_color=("white", "#0078D7")),
                     sg.Button("Fechar", button_color=("white", "#d9534f"))]
                ]

                win_disp = sg.Window(
                    "Alunos Disponíveis",
                    layout_disp,
                    modal=True,
                    resizable=True,
                    size=(600, 400),  # 🟢 janela maior
                    element_justification="center"
                )

                while True:
                    e2, v2 = win_disp.read()
                    if e2 in (sg.WINDOW_CLOSED, "Fechar"):
                        break

                    # 🟢 Permite adicionar direto da lista
                    if e2 == "Adicionar Selecionado":
                        if v2["-TABELA_ALUNOS_DISP-"]:
                            idx = v2["-TABELA_ALUNOS_DISP-"][0]
                            ra_aluno = dados_tabela[idx][0]
                            msg = adicionar_aluno_turma(id_turma_selecionada, ra_aluno)
                            sg.popup(msg)
                            alunos = listar_alunos_turma(id_turma_selecionada)
                            janela["-ALUNOS-"].update([f"{a[0]} - {a[1]}" for a in alunos])
                            # Atualiza a lista de disponíveis sem fechar
                            alunos_disp = listar_alunos_disponiveis(id_turma_selecionada)
                            dados_tabela = [[a[0], a[1]] for a in alunos_disp]
                            win_disp["-TABELA_ALUNOS_DISP-"].update(values=dados_tabela)
                        else:
                            sg.popup_ok("Selecione um aluno na tabela para adicionar.", title="Aviso")

                win_disp.close()
    janela.close()

# TELA DO ALUNO
def tela_aluno(nome, ra):
    sg.theme('LightGray1')

    layout = [
        [sg.Text(f"Bem-vindo, {nome} (Aluno)", font=('Arial', 14))],
        [sg.Button('Ver Atividades')],
        [sg.Button('Ver Notas')],
        [sg.Button('Ver Frequência')],
        [sg.Button('Chat de apoio IA')],
        [sg.Button('Voltar')]
    ]

    window = sg.Window('Painel do Aluno', layout)

    while True:
        event, values = window.read()
        if event in (sg.WINDOW_CLOSED, 'Voltar'):
            break
        elif event == 'Ver Atividades':
            from Users.usuarios import listar_atividades, baixar_atividade
            atividades = listar_atividades()
            if not atividades:
                sg.popup("Nenhuma atividade disponível.")
                continue
            layout_ativ = [
                [sg.Text("Atividades Disponíveis", font=('Arial', 14))],
                [sg.Listbox(values=[f"{a[1]} - {a[2]} ({a[4]})" for a in atividades],
                    size=(60, 10), key='-ATV-')],
                [sg.Button('Visualizar Atividade', button_color=('white', "#119105")),
                sg.Button('Fechar', button_color=("white", "#d6140d"))]
            ]

            win_ativ = sg.Window("Atividades", layout_ativ)

            while True:
                e2, v2 = win_ativ.read()
                if e2 in (sg.WINDOW_CLOSED, 'Fechar'):
                    break
                elif e2 == 'Visualizar Atividade' and v2['-ATV-']:
                    try:
                        index = [f"{a[1]} - {a[2]} ({a[4]})" for a in atividades].index(v2['-ATV-'][0])
                        atividade_id = atividades[index][0]

                        conn = conectar()
                        cursor = conn.cursor()
                        cursor.execute("SELECT nome_arquivo, arquivo FROM Atividades WHERE id=?", (atividade_id,))
                        resultado = cursor.fetchone()
                        conn.close()

                        if resultado:
                            nome_arquivo, dados = resultado

                            import tempfile, os
                            temp_dir = tempfile.gettempdir()
                            caminho_temp = os.path.join(temp_dir, nome_arquivo)

                            with open(caminho_temp, 'wb') as f:
                                f.write(dados)

                            os.startfile(caminho_temp)  
                        else:
                            sg.popup_error("Arquivo não encontrado no banco de dados.")
                    except Exception as e:
                        sg.popup_error(f"Erro ao visualizar atividade:\n{e}")

            win_ativ.close()

        elif event == 'Ver Frequência':
            tela_ver_frequencia(ra)
        elif event == 'Ver Notas':
            notas = buscar_notas(ra)

            notas_formatadas = [
                str(float(n)).rstrip('0').rstrip('.') if n is not None else "-" for n in notas
            ]
            layout_notas = [
                [sg.Text("Minhas Notas", font=('Arial', 14))],
                [sg.Text("Engenharia de Software:"), sg.Text(notas_formatadas[0], key='eng')],
                [sg.Text("Estrutura de Dados em Python:"), sg.Text(notas_formatadas[1], key='estrut')],
                [sg.Text("Programação Estruturada em C:"), sg.Text(notas_formatadas[2], key='c')],
                [sg.Text("Análise e Projetos de Sistemas:"), sg.Text(notas_formatadas[3], key='analise')],
                [sg.Button("Fechar", button_color=("white", "#d6140d"))]
            ]

            win_notas = sg.Window("Minhas Notas", layout_notas)
            while True:
                e2, v2 = win_notas.read()
                if e2 in (sg.WINDOW_CLOSED, "Fechar"):
                    break
            win_notas.close()

        elif event == 'Chat de apoio IA':
            tela_chat_ia()

    window.close()

def tela_chat_ia():
    layout = [
        [sg.Text("Assistente Inteligente")],
        [sg.Multiline(size=(50, 16), key="-CHAT-", disabled=True)],
        [sg.Input(key="-PERGUNTA-", size=(40,1)), sg.Button("Enviar")],
        [sg.Button("Voltar")]
    ]

    win = sg.Window("Chat IA", layout)

    while True:
        e, v = win.read()
        if e in (sg.WINDOW_CLOSED, "Voltar"):
            break
        if e == "Enviar":
            pergunta = v["-PERGUNTA-"]
            resposta = perguntar_ia(pergunta)
            win["-CHAT-"].update(f"\nVocê: {pergunta}\nIA: {resposta}\n", append=True)

    win.close()


# TELA DE LANÇAR NOTAS DOS ALUNOS
def tela_lancar_notas(usuario):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, RA FROM Usuarios WHERE tipo='aluno'")
    alunos = cursor.fetchall()
    conn.close()

    nomes_alunos = [f"{a[1]} - RA: {a[2]}" for a in alunos]
    ids_alunos = [a[0] for a in alunos]

    layout = [
        [sg.Text("Selecione o aluno:"), sg.Combo(nomes_alunos, key='aluno', size=(40, 1))],
        [sg.Text("Engenharia de Software:"), sg.Input(key='eng', size=(7,1))],
        [sg.Text("Estrutura de Dados em Python:"), sg.Input(key='estrut', size=(7,1))],
        [sg.Text("Programação Estruturada em C:"), sg.Input(key='c', size=(7,1))],
        [sg.Text("Análise e Projetos de Sistemas:"), sg.Input(key='analise', size=(7,1))],
        [sg.Button("Buscar Notas", button_color=("white", "#0078D7")),
        sg.Button("Salvar Notas", button_color=('white', "#119105")),
        sg.Button("Voltar")]
    ]

    window = sg.Window("Lançamento de Notas", layout)

    while True:
        event, values = window.read()
        if event in (sg.WINDOW_CLOSED, "Voltar"):
            break

        if event == "Buscar Notas":
            if not values['aluno']:
                sg.popup("Selecione um aluno.")
                continue
            aluno_index = nomes_alunos.index(values['aluno'])
            aluno_ra = alunos[aluno_index][2]
            notas = buscar_notas(aluno_ra)
            window['eng'].update(notas[0] or "")
            window['estrut'].update(notas[1] or "")
            window['c'].update(notas[2] or "")
            window['analise'].update(notas[3] or "")

        if event == "Salvar Notas":
            if not values['aluno']:
                sg.popup("Selecione um aluno primeiro.")
                continue
            aluno_index = nomes_alunos.index(values['aluno'])
            aluno_ra = alunos[aluno_index][2]
            try:
                notas = [
                    float(values['eng']) if values['eng'] else None,
                    float(values['estrut']) if values['estrut'] else None,
                    float(values['c']) if values['c'] else None,
                    float(values['analise']) if values['analise'] else None
                ]
                salvar_notas(aluno_ra, notas)
                sg.popup("Notas salvas com sucesso!")
            except ValueError:
                sg.popup_error("Digite apenas números válidos para as notas.")

    window.close()

# TELA DE LANÇAR ATIVIDADES
def tela_lancar_atividades(ra_professor):


    sg.theme('LightGray1')

    layout = [
        [sg.Text('Título da Atividade:'), sg.Input(key='-TITULO-')],
        [sg.Text('Descrição:'), sg.Input(key='-DESC-')],
        [sg.Text('Arquivo:'), sg.Input(key='-ARQ-', enable_events=True), sg.FileBrowse('Selecionar')],
        [sg.Button('Salvar', button_color=('white', "#119105")), 
        sg.Button('Voltar')]
    ]

    window = sg.Window('Lançar Atividade', layout)

    while True:
        event, values = window.read()
        if event in (sg.WINDOW_CLOSED, 'Voltar'):
            break
        elif event == 'Salvar':
            if values['-TITULO-'] and values['-ARQ-']:
                salvar_atividade(values['-TITULO-'], values['-DESC-'], values['-ARQ-'], ra_professor)
                sg.popup('Atividade salva com sucesso!')
            else:
                sg.popup('Preencha o título e selecione um arquivo.')
    window.close()