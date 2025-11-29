from Database.conexao import conectar

# ATUALIZA O USUÁRIO NO BANCO DE DADOS
def atualizar_usuario(id_usuario, nome, email, data_nascimento, tipo):
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Usuarios
            SET nome = ?, email = ?, dataNascimento = ?, tipo = ?
            WHERE id = ?
        """, (nome, email, data_nascimento, tipo, id_usuario))
        conn.commit()
        return "Usuário atualizado com sucesso!"
    except Exception as e:
        return f"Erro ao atualizar usuário: {e}"
    finally:
        if conn:
            conn.close()