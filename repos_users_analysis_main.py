# -*- coding: utf-8 -*-
"""
Created on Sun Feb 23 13:35:16 2025

@author: carro
"""
from data_processing__storage import process_repositories_from_file
from repos_users_data_to_neo4j import repos_users_data_to_neo4j
from database_utils import backup_sqlite

backup_sqlite("github_analysis.db", "github_analysis_backup.db")

print('\n🔄 Procesando datos de repositorios y archivando...')
process_repositories_from_file('repos.txt')

print('\n🔄 Traspasando datos a Neo4j...')
repos_users_data_to_neo4j()


print('\nProceso finalizado.')

