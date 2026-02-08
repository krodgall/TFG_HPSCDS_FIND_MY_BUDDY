# -*- coding: utf-8 -*-
"""
Created on Mon Feb  3 16:37:48 2025

@author: carro
"""

import sqlite3

def database_creation():
    # Conectar a la base de datos (o crearla si no existe)
    conn = sqlite3.connect('github_analysis_backup.db')
    cursor = conn.cursor()
    
    # Crear tablas
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        login TEXT UNIQUE,
        name TEXT,
        type TEXT,
        company TEXT,
        bio TEXT,
        location TEXT,
        avatar_url TEXT,
        public_repos INTEGER
    );
    ''')
    print("✅ Tabla users creada correctamente")
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS repositories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        name TEXT UNIQUE,
        description TEXT,
        size INTEGER,
        principal_language TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );
    ''')
    print("✅ Tabla repositories creada correctamente")
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS commits (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        repo_id INTEGER,
        user_id INTEGER,
        sha TEXT UNIQUE,
        message TEXT,
        date TEXT,
        FOREIGN KEY(repo_id) REFERENCES repositories(id),
        FOREIGN KEY(user_id) REFERENCES users(id)
    );
    ''')
    print("✅ Tabla commits creada correctamente")
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS issues (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        repo_id INTEGER,
        user_id INTEGER,
        number INTEGER,
        title TEXT,
        status TEXT,
        creation_date TEXT,
        FOREIGN KEY(repo_id) REFERENCES repositories(id),
        FOREIGN KEY(user_id) REFERENCES users(id)
    );
    ''')
    print("✅ Tabla issues creada correctamente")
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS variables (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        commit_id INTEGER,
        list TEXT,
        FOREIGN KEY(commit_id) REFERENCES commits(id)
    );
    ''')
    print("✅ Tabla variables creada correctamente")
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS languages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        repo_id INTEGER,
        name TEXT,
        percentage FLOAT,
        FOREIGN KEY(repo_id) REFERENCES repositories(id)
    );
    ''')
    print("✅ Tabla languages creada correctamente")
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS stargazers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        repo_id INTEGER,
        user_id INTEGER,
        FOREIGN KEY(repo_id) REFERENCES repositories(id),
        FOREIGN KEY(user_id) REFERENCES users(id)
    );
    ''')
    print("✅ Tabla stargazers creada correctamente")
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS forks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        repo_id INTEGER,
        user_id INTEGER,
        FOREIGN KEY(repo_id) REFERENCES repositories(id),
        FOREIGN KEY(user_id) REFERENCES users(id)
    );
    ''')
    print("✅ Tabla forks creada correctamente")
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS topics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        repo_id INTEGER,
        title TEXT,
        FOREIGN KEY(repo_id) REFERENCES repositories(id)
    );
    ''')
    print("✅ Tabla forks creada correctamente")
    
    # Guardar cambios y cerrar conexión
    conn.commit()
    conn.close()

