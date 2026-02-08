# -*- coding: utf-8 -*-
"""
Created on Sun Feb 23 11:27:15 2025

@author: carro
"""
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from github_api import fetch_github_data
from config_loader import load_config
import sqlite3
config = load_config()

def get_commits(repo):
    '''Extrae commits de la base de datos SQLite'''
    conn = sqlite3.connect(config['github_analysis_db'])
    cursor = conn.cursor()

    # Optimización de lectura en SQLite
    cursor.execute("PRAGMA journal_mode = MEMORY;")
    cursor.execute("PRAGMA synchronous = OFF;")
    
    query = '''
    SELECT users.login, repositories.name, commits.sha
    FROM commits
    JOIN users ON commits.user_id = users.id
    JOIN repositories ON commits.repo_id = repositories.id
    WHERE repositories.name = ?
    '''
    print(f"🔎 Buscando commits en la BD de: {repo}...")
    cursor.execute(query, (repo,))
    commits = cursor.fetchall()
    
    conn.close()
    return commits

def download_code(owner, repo, sha):
    """ Descarga código de un commit específico desde GitHub """
    url = f"https://api.github.com/repos/{owner}/{repo}/tarball/{sha}"
    download_path = f'{sha}.tar.gz'
    
    file_path = fetch_github_data(url, download_path)
    print (f'Archivo guardado en: {file_path}')
    return file_path

def process_commits_from_file(filename):
    '''Función para obtener commits de una lista de repositorios en un archivo de texto'''
    all_commits=[]

    with open(filename, 'r', encoding='utf-8') as file:
        for line in file:
            parts = line.strip().split('/')
            if len(parts) ==2:
                repo = parts[1]
                commits = get_commits(repo)
                all_commits.extend(commits)
            else:
                print(f'⚠️ formato incorrecto en la línea: {line}')
    
    return all_commits
