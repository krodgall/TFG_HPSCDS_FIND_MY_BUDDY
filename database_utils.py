# -*- coding: utf-8 -*-
"""
Created on Thu Feb 20 13:44:55 2025

@author: carro
"""
import os
from dotenv import load_dotenv
from py2neo import Graph
import sqlite3
import shutil

def clear_sqlite(db_name):
    '''Elimina todos los datos de una base de datos SQLite.'''
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    # Obtener todas las tablas de la base de datos
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()

    # Desactivar claves foráneas temporalmente para evitar restricciones
    cursor.execute("PRAGMA foreign_keys = OFF;")

    # Borrar los datos de cada tabla
    for table in tables:
        cursor.execute(f"DELETE FROM {table[0]};")  # Borra todos los registros

    # Reactivar claves foráneas
    cursor.execute("PRAGMA foreign_keys = ON;")

    conn.commit()
    conn.close()
    print("✅ Base de datos limpiada correctamente")

def clear_neo4j():
    '''Elimina todos los nodos y relaciones en Neo4j.'''
    # Conexión a Neo4j
    load_dotenv()
    neo4j_password = os.getenv('neo4j_password')
    graph = Graph('bolt://localhost:7688', auth=('neo4j', neo4j_password))

    #Borrar datos
    graph.run("MATCH (n) DETACH DELETE n")

    print("✅ Base de datos de Neo4j limpiada con éxito")

def backup_sqlite(db_path, backup_path):
    '''Crea un respaldo de la base de datos SQLite.'''
    conn = sqlite3.connect(db_path)
    backup_conn = sqlite3.connect(backup_path)

    with backup_conn:
        conn.backup(backup_conn)
    
    conn.close()
    backup_conn.close()
    print(f"\n✅ Respaldo de SQLite creado en: {backup_path}")

def restore_sqlite(backup_path, db_path):
    """Restaura la base de datos SQLite desde un respaldo."""
    shutil.copy(backup_path, db_path)
    print(f"✅ Base de SQLite restaurada desde {backup_path}")