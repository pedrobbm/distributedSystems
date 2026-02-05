"""
Aplicações Distribuídas - Projeto 3
Grupo: 18
Números de aluno: 60275(Pedro Monteiro)
"""

import sqlite3

def conectar_bd():
    conn = sqlite3.connect('kuko.db')
    cursor = conn.cursor()
    # Read the SQL file and execute the commands to create the tables
    with open('kuko.sql', 'r') as sql_file:
        sql_commands = sql_file.read().split(';')
        for command in sql_commands:
            cursor.execute(command)
    conn.commit()
    print("Tables have been created successfully.")
    
    return conn, cursor
 
