from Database.conexao import conectar

# CRIA A TURMA
def criar_turma(nome, descricao, ra_professor):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO Turmas (nome, descricao, ra_professor)
        VALUES (?, ?, ?)
    """, (nome, descricao, ra_professor))
    conn.commit()
    conn.close()

# MOSTRA AS TURMAS CRIADAS
def listar_turmas_professor(ra_professor):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, descricao FROM Turmas WHERE ra_professor = ?", (ra_professor,))
    turmas = cursor.fetchall()
    conn.close()
    return turmas

# MOSTRA OS ALUNOS DA TURMAS
def listar_alunos_turma(id_turma):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT U.RA, U.nome
        FROM Usuarios U
        JOIN TurmaAlunos TA ON TA.ra_aluno = U.RA
        WHERE TA.id_turma = ?
    """, (id_turma,))
    alunos = cursor.fetchall()
    conn.close()
    return alunos

# MOSTRA OS ALUNOS DISPÓNIVEIS
def listar_alunos_disponiveis(id_turma):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT U.RA, U.nome
        FROM Usuarios U
        WHERE U.tipo = 'aluno'
        AND U.RA NOT IN (
            SELECT TA.ra_aluno FROM TurmaAlunos TA WHERE TA.id_turma = ?
        )
    """, (id_turma,))
    alunos = cursor.fetchall()
    conn.close()
    return alunos

# ADICIONA O ALUNO NA TURMA
def adicionar_aluno_turma(id_turma, ra_aluno):
    conn = conectar()
    cursor = conn.cursor()
    try:
        # Verifica se o aluno existe
        cursor.execute("SELECT RA FROM Usuarios WHERE RA = ?", (ra_aluno,))
        if not cursor.fetchone():
            return f"Erro: aluno com RA {ra_aluno} não encontrado!"

        cursor.execute("INSERT INTO TurmaAlunos (id_turma, ra_aluno) VALUES (?, ?)", (id_turma, ra_aluno))
        conn.commit()
        return f"Aluno {ra_aluno} adicionado com sucesso!"
    except Exception as e:
        return f"Erro ao adicionar aluno: {e}"
    finally:
        conn.close()

# REMOVE O ALUNO DA TURMA
def remover_aluno_turma(id_turma, ra_aluno):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM TurmaAlunos WHERE id_turma = ? AND ra_aluno = ?", (id_turma, ra_aluno))
        conn.commit()
        return f"Aluno {ra_aluno} removido da turma!"
    except Exception as e:
        return f"Erro ao remover aluno: {e}"
    finally:
        conn.close()

# EXCLUI A TURMA E TUDO QUE ESTAVA RELACIONADA A ELA
def excluir_turma(id_turma):
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM TurmaAlunos WHERE id_turma = ?", (id_turma,))

        cursor.execute("DELETE FROM Frequencias WHERE id_turma = ?", (id_turma,))

        cursor.execute("DELETE FROM Turmas WHERE id = ?", (id_turma,))

        conn.commit()
        conn.close()
        return "Turma e frequências associadas excluídas com sucesso!"
    except Exception as e:
        return f"Erro ao excluir turma: {e}"