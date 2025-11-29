from Database.conexao import conectar

# REGISTRA A FREQUÊNCIA DOS ALUNOS
def registrar_frequencia(id_turma, ra_aluno, data_frequencia, presenca):
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Frequencias (id_turma, ra_aluno, data, presenca)
            VALUES (?, ?, ?, ?)
        """, (id_turma, ra_aluno, data_frequencia, presenca))
        conn.commit()
        conn.close()
        print("Frequência registrada com sucesso.")
    except Exception as e:
        print("Erro ao registrar frequência:", e)

# MOSTRA AS FREQUÊNCIAS DOS ALUUNOS
def listar_frequencias_aluno(ra_aluno):
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT t.nome, f.data, f.presenca
            FROM Frequencias f
            JOIN Turmas t ON f.id_turma = t.id
            WHERE f.ra_aluno = ?
            ORDER BY t.nome, f.data
        """, (ra_aluno,))
        resultados = cursor.fetchall()
        conn.close()
        return resultados
    except Exception as e:
        print("Erro ao listar frequências:", e)
        return []