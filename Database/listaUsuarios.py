from Database.conexao import conectar

# MOSTRA TODOS OS ALUNOS CADASTRADOS NO SISTEMA
def listar_todos_alunos():
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("""
        SELECT RA, nome 
        FROM Usuarios
        WHERE tipo = 'aluno'
    """)
    alunos = cursor.fetchall()
    conexao.close()
    return alunos
