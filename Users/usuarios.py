from Database.conexao import conectar
from Utilidades.utils import gerar_ra
from datetime import datetime
import hashlib
import pyodbc

# CADASTRA O USUÁRIO 
def cadastrar_usuario(nome, email, senha, data_nascimento, tipo):
    senha_criptografada = hashlib.sha256(senha.encode()).hexdigest()
    ra = gerar_ra()  
    try:
        data = datetime.strptime(data_nascimento, "%Y-%m-%d").date()
    except ValueError:
        return "Formato de data inválido. Use AAAA-MM-DD."
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO Usuarios (nome, email, senha, dataNascimento, tipo, RA)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (nome, email, senha_criptografada, data, tipo, ra))
        conn.commit()
        return f"Usuário cadastrado com sucesso! Seu RA é {ra}"
    except pyodbc.IntegrityError:
        conn.rollback()
        return "Erro: Email ou RA já cadastrado."
    except Exception as e:
        conn.rollback()
        return f"Erro inesperado: {e}"
    finally:
        conn.close()

# FAZ O LOGIN DO USUÁRIO
def login_usuario(ra, senha):
    senha_criptografada = hashlib.sha256(senha.encode()).hexdigest()
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, tipo FROM Usuarios WHERE RA=? AND senha=?", (ra, senha_criptografada))
    resultado = cursor.fetchone()
    conn.close()
    if resultado:
        id_u, nome, tipo = resultado
        return {"status": True, "id": id_u, "nome": nome, "tipo": tipo}
    else:
        return {"status": False, "mensagem": "RA ou senha incorretos."}

# ADICIONA O USUÁRIO
def adicionar_usuario(nome, email, data_nascimento, tipo, ra=None):
    from random import randint

    def gerar_ra():
        ano = datetime.now().year
        numero = randint(1000, 9999)
        return f"RA{ano}{numero}"

    try:
        if not ra:
            ra = gerar_ra()

        data = datetime.strptime(data_nascimento, "%Y-%m-%d").date()
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Usuarios (nome, email, dataNascimento, tipo, RA)
            VALUES (?, ?, ?, ?, ?)
        """, (nome, email, data, tipo, ra))
        conn.commit()
        conn.close()
        return f" Usuário adicionado com sucesso! RA gerado: {ra}"
    except Exception as e:
        return f"Erro ao adicionar usuário: {e}"

# MOSTRA OS USUÁRIOS CADASTRADOS
def listar_usuarios():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, email, dataNascimento, tipo, RA FROM Usuarios")
    rows = cursor.fetchall()
    conn.close()
    return rows

def buscar_usuarios(nome=None, ra=None):
    query = "SELECT id, nome, email, dataNascimento, tipo, RA FROM Usuarios WHERE 1=1"
    params = []
    if nome:
        query += " AND nome LIKE ?"
        params.append(f"%{nome}%")
    if ra:
        query += " AND RA LIKE ?"
        params.append(f"%{ra}%")
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return rows

# ATUALIZA INFORMAÇÕES DOS USUÁRIOS
def atualizar_usuario(id, nome, email, data_nascimento, tipo):
    try:
        data = datetime.strptime(data_nascimento, "%Y-%m-%d").date()
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Usuarios
            SET nome=?, email=?, dataNascimento=?, tipo=?
            WHERE id=?
        """, (nome, email, data, tipo, id))
        conn.commit()
        conn.close()
        return "Usuário atualizado com sucesso!"
    except Exception as e:
        return f"Erro ao atualizar: {e}"

# EXCLUI USUÁRIO
def excluir_usuario(id_usuario):
    print(f"Tentando excluir o usuário com ID {id_usuario}...")  # 👈 debug
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Usuarios WHERE id=?", (id_usuario,))
        print("Usuário excluído com sucesso no banco!")  # 👈 debug
        conn.commit()
        
    except Exception as e:
        print("Erro ao excluir usuário:", e)
    finally:
        conn.close()

# SALVA AS NOTAS DO ALUNO
def salvar_notas(aluno_ra, notas):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM Notas WHERE RA = ?", (aluno_ra,))
    existe = cursor.fetchone()

    if existe:
        cursor.execute("""
            UPDATE Notas
            SET engenharia_software=?, estrutura_dados=?, programacao_c=?, analise_sistemas=?
            WHERE RA=?
        """, (notas[0], notas[1], notas[2], notas[3], aluno_ra))
    else:
        cursor.execute("""
            INSERT INTO Notas (RA, engenharia_software, estrutura_dados, programacao_c, analise_sistemas)
            VALUES (?, ?, ?, ?, ?)
        """, (aluno_ra, notas[0], notas[1], notas[2], notas[3]))

    conn.commit()
    conn.close()


def buscar_notas(aluno_ra):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT engenharia_software, estrutura_dados, programacao_c, analise_sistemas
        FROM Notas WHERE RA=?
    """, (aluno_ra,))
    notas = cursor.fetchone()
    conn.close()
    return notas if notas else [None, None, None, None]

# SALVA AS ATIVIDADES 
def salvar_atividade(titulo, descricao, arquivo_path, ra_professor):
    import os
    import PySimpleGUI as sg
    from Database.conexao import conectar

    try:
        if not ra_professor:
            sg.popup_error("RA do professor não encontrado. Faça login novamente.")
            return

        if not arquivo_path or not os.path.exists(arquivo_path):
            sg.popup_error("Arquivo inválido. Selecione um arquivo existente.")
            return

        conn = conectar()
        cursor = conn.cursor()

        with open(arquivo_path, 'rb') as f:
            arquivo_bin = f.read()

        nome_arquivo = os.path.basename(arquivo_path)

        cursor.execute("""
            INSERT INTO Atividades (titulo, descricao, arquivo, nome_arquivo, RA_professor)
            VALUES (?, ?, ?, ?, ?)
        """, (titulo, descricao, arquivo_bin, nome_arquivo, ra_professor))

        conn.commit()
        conn.close()

        sg.popup("✅ Atividade salva com sucesso!")

    except Exception as e:
        sg.popup_error(f"Ocorreu um erro ao salvar a atividade:\n{str(e)}")

# MOSTRA AS ATIVIDADES
def listar_atividades():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, titulo, descricao, data_postagem, nome_arquivo 
        FROM Atividades ORDER BY data_postagem DESC
    """)
    atividades = cursor.fetchall()
    conn.close()
    return atividades

# BAIXA A ATIVIDADE POSTADA
def baixar_atividade(atividade_id, destino):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT nome_arquivo, arquivo FROM Atividades WHERE id=?", (atividade_id,))
    resultado = cursor.fetchone()
    conn.close()

    if resultado:
        nome_arquivo, dados = resultado
        caminho_completo = f"{destino}\\{nome_arquivo}"
        with open(caminho_completo, 'wb') as f:
            f.write(dados)
        return caminho_completo
    else:
        return None
