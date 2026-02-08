# -*- coding: utf-8 -*-
"""
Created on Sun Feb 23 13:15:14 2025

@author: carro
"""

import os, sys
from get_commits__download_code import process_commits_from_file, download_code
from get_dependencies import get_dependencies
from deps_data_to_neo4j import deps_data_to_neo4j
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config_loader import load_config

config = load_config()

# Obtener commits
commits = process_commits_from_file(config['repos_file'])

for owner, repo, sha in commits:
    print(f"\n🔄 Procesando {repo}@{sha}...")
    
    # Descargar código del commit
    tar_path = download_code(owner, repo, sha)
    
    if tar_path:
        # Extraer dependencias
        print("Extrayendo dependencias...")
        exclude_path = config['exclude_list']
        dependencies_with_sources = get_dependencies(tar_path, exclude_path)
        
        # Guardar en Neo4j
        print("Enviando datos a Neo4j...")
        deps_data_to_neo4j(owner, repo, sha, dependencies_with_sources)

        # Borra el archivo descargado
        try:
            os.remove(tar_path)
            print(f'Archivo {tar_path} eliminado.')
        except Exception as e:
            print(f'⚠️ Error al eliminar {tar_path}: {e}')
            
print("\n✅ Proceso finalizado")