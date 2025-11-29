import pyodbc

# CONEXÃO COM O BANCO DE DADOS
def conectar():
    server = 'DESKTOP-5SEDGPH'        
    database = 'SistemaFaculdade'     
    username = 'sa'                   
    password = 'ma10389080'           

    conn = pyodbc.connect(
        f'DRIVER={{ODBC Driver 17 for SQL Server}};'
        f'SERVER={server};DATABASE={database};UID={username};PWD={password};'
        'TrustServerCertificate=yes;'
    )
    return conn
