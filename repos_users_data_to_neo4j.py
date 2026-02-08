# -*- coding: utf-8 -*-
"""
Created on Mon Feb 10 12:24:56 2025
@author: carro
"""

import os
from dotenv import load_dotenv
import sqlite3
from py2neo import Graph, Node, Relationship, NodeMatcher

def repos_users_data_to_neo4j():
    # Conexión a SQlite
    conn = sqlite3.connect('github_analysis.db')
    cursor = conn.cursor()
    
    # Conexión a Neo4j
    load_dotenv()
    neo4j_password = os.getenv('neo4j_password')
    graph = Graph('bolt://localhost:7688', auth=('neo4j', neo4j_password))
    matcher = NodeMatcher(graph)
    
    print("✅ Conectado a SQLite y Neo4j")
    
    # Extraer USUARIOS desde SQLite
    cursor.execute('SELECT id, login, name, avatar_url, public_repos, location, bio FROM users')
    users = cursor.fetchall()
    
    # Insertar usuarios en Neo4j evitando duplicados
    for user in users:
        user_node = matcher.match('User', login=user[1]).first()

        if not user_node: 
            user_node = Node('User', id=user[0], login=user[1], name=user[2], avatar_url=user[3], public_repos=user[4], location=user[5], bio=user[6])
            graph.create(user_node)
    
    print(f"✅ Insertados {len(users)} usuarios en Neo4j")
    
    # Extraer REPOSITORIOS desde SQLite
    cursor.execute('SELECT id, name, size, description, principal_language FROM repositories')
    repositories = cursor.fetchall()
    
    # Extraer issues para calcular el porcentaje de los mismos abiertos
    cursor.execute('SELECT id, status FROM issues')
    issues = cursor.fetchall()
    open_issues = sum(1 for _, status in issues if status == 'open')
    total_issues = len(issues)
    percentage_issues_open = (open_issues / total_issues) * 100 if total_issues > 0 else 0
    
    # Insertar repositorios en Neo4j evitando duplicados
    for repository in repositories:
        repository_node = matcher.match('Repository', name=repository[1]).first()

        if not repository_node:
            repository_node = Node('Repository', id=repository[0], name=repository[1], size=repository[2], description=repository[3], principal_language=repository[4], percentage_issues_open=percentage_issues_open)
            graph.create(repository_node)
        
    print(f"✅ Insertados {len(repositories)} usuarios en Neo4j")
    
    # Extraer COMMITS desde SQLite
    cursor.execute('SELECT id, sha, message, date FROM commits')
    commits = cursor.fetchall()
    
    # Insertar commits en Neo4j evitando duplicados
    for commit in commits:
        commit_node = matcher.match('Commit', sha=commit[1]).first()

        if not commit_node:
            commit_node = Node('Commit', id=commit[0], sha=commit[1], message=commit[2], date=commit[3])
            graph.create(commit_node)
        
    print(f"✅ Insertados {len(commits)} commits en Neo4j")
    
    # Extraer TOPICS desde SQLite
    cursor.execute('SELECT id, title, repo_id FROM topics')
    topics = cursor.fetchall()
    
    # Insertar topics en Neo4j evitando duplicados
    for topic in topics:
        topic_id, topic_title, repo_id = topic
        topic_node = matcher.match('Topic', title=topic_title).first()

        if not topic_node:
            # Si no está creado, se crea el nodo
            topic_node = Node('Topic', id=topic_id, title=topic_title)
            graph.create(topic_node)
        
        # Se crea la relación
        repo_node = graph.evaluate('MATCH(r:Repository {id: $repo_id}) RETURN r', repo_id=repo_id)

        if repo_node:
            relation = Relationship(repo_node, 'HAS_TOPIC', topic_node)
            graph.merge(relation)
    
    print(f"✅ Insertados y relacionads {len(topics)} topics en Neo4j")
    
    # Extraer COMPANIES desde SQLite
    cursor.execute('SELECT login, company FROM users')
    companies = cursor.fetchall()
    companies_filtrada = [t for t in companies if t[1] and t[1].strip()]
    
    # Insertar companies en Neo4j evitando duplicados
    for login, company in companies_filtrada:
        company_node = matcher.match('Company', name=company).first()

        if not company_node:
            # Si no está creado, se crea el nodo
            company_node = Node('Company', name=company)
            graph.create(company_node)
        
        # Se crea la relación
        user_node = matcher.match('User', login=login).first()

        if user_node:
            relation = Relationship(user_node, 'WORKS_IN', company_node)
            graph.merge(relation)
    
    print(f"✅ Insertados y relacionados {len(companies_filtrada)} companies en Neo4j")
    
    # Extraer LANGUAGES desde SQLite
    cursor.execute('SELECT id, name, percentage, repo_id FROM languages')
    languages = cursor.fetchall()
    
    # Insertar languages en Neo4j evitando duplicados
    for language in languages:
        language_id, language_name, language_percentage, repo_id = language
        language_node = matcher.match('Language', name=language_name).first()

        if not language_node:
            # Si no esta creado, se crea el nodo
            language_node = Node('Language', id=language_id, name=language_name, percentage=language_percentage)
            graph.create(language_node)
        
        # Se crea la relación
        repo_node = graph.evaluate('MATCH(r:Repository {id: $repo_id}) RETURN r', repo_id=repo_id)

        if repo_node:
            relation = Relationship(repo_node, 'HAS_LANGUAGE', language_node)
            graph.merge(relation)

    print(f"✅ Insertados y relacionados {len(languages)} lenguages en Neo4j")
    
    # CREA RELACIONES PENDIENTES EN NEO4J
    
    # Extrae los ids de los REPOSITORIOS y sus DUEÑOS de SQLite
    cursor.execute('SELECT id, user_id FROM repositories')
    repos = cursor.fetchall()
    
    for repo_id, user_id in repos:
        # Buscar nodos en Neo4j
        user_node = graph.evaluate('MATCH(u:User {id: $user_id}) RETURN u', user_id=user_id)
        repo_node = graph.evaluate('MATCH (r:Repository {id: $repo_id}) RETURN r', repo_id=repo_id)
        
        # Si ambos nodos existen, crear la relación
        if user_node and repo_node:
            relation = Relationship(repo_node, 'CREATED_BY', user_node)
            graph.merge(relation)

    print("✅ Insertados relaciones entre repositorios y sus dueños en Neo4j")
    
    # Extraer los ids de los COMMITS y sus DUEÑOS de SQLite
    cursor.execute('SELECT id, user_id FROM commits')
    commits = cursor.fetchall()
    
    for commit_id, user_id in commits:
        # Buscar nodos en Neo4j
        user_node = graph.evaluate('MATCH(u:User {id: $user_id}) RETURN u', user_id=user_id)
        commit_node = graph.evaluate('MATCH (c:Commit {id: $commit_id}) RETURN c', commit_id=commit_id)
        
        # Si ambos nodos existen, crear la relación
        if user_node and commit_node:
            relation = Relationship(commit_node, 'CREATED_BY', user_node)
            graph.merge(relation)
    
    print("✅ Insertados relaciones entre commits y sus dueños en Neo4j")
    
    # Extraer los ids de los COMMITS y sus REPOSITORIOS de SQLite
    cursor.execute('SELECT id, repo_id FROM commits')
    commits = cursor.fetchall()
    
    for commit_id, repo_id in commits:
        # Buscar nodos en Neo4j
        repo_node = graph.evaluate('MATCH(r:Repository {id: $repo_id}) RETURN r', repo_id=repo_id)
        commit_node = graph.evaluate('MATCH (c:Commit {id: $commit_id}) RETURN c', commit_id=commit_id)
        
        # Si ambos nodos existen, crear la relación
        if repo_node and commit_node:
            relation = Relationship(repo_node, 'HAS_COMMIT', commit_node)
            graph.merge(relation)
    
    print("✅ Insertados relaciones entre commits y sus repositorios en Neo4j")
    
    # Extraer los ids de los FORKS de SQLite
    cursor.execute('SELECT user_id, repo_id FROM forks')
    forks = cursor.fetchall()
    
    for user_id, repo_id in forks:
        # Buscar nodos en Neo4j
        repo_node = graph.evaluate('MATCH(r:Repository {id: $repo_id}) RETURN r', repo_id=repo_id)
        user_node = graph.evaluate('MATCH (u:User {id: $user_id}) RETURN u', user_id=user_id)
        
        # Si ambos nodos existen, crear la relación
        if repo_node and user_node:
            relation = Relationship(repo_node, 'FORKED_BY', user_node)
            graph.merge(relation)

    print("✅ Insertados relaciones entre repositorios y los usuarios que han llevado a cabo un fork en Neo4j")
    
    # Extraer los ids de los STARGAZERS de SQLite
    cursor.execute('SELECT user_id, repo_id FROM stargazers')
    stargazers = cursor.fetchall()
    
    for user_id, repo_id in stargazers:
        # Buscar nodos en Neo4j
        repo_node = graph.evaluate('MATCH(r:Repository {id: $repo_id}) RETURN r', repo_id=repo_id)
        user_node = graph.evaluate('MATCH (u:User {id: $user_id}) RETURN u', user_id=user_id)
        
        # Si ambos nodos existen, crear la relación
        if repo_node and user_node:
            relation = Relationship(repo_node, 'STARGAZED_BY', user_node)
            graph.merge(relation)

    print("✅ Insertados relaciones entre repositorios y los usuarios que han dado star en Neo4j")
    
    # Extraer los ids de los ISSUES de SQLite
    cursor.execute('SELECT user_id, repo_id FROM issues')
    issues = cursor.fetchall()
    
    for user_id, repo_id in issues:
        # Buscar nodos en Neo4j
        repo_node = graph.evaluate('MATCH(r:Repository {id: $repo_id}) RETURN r', repo_id=repo_id)
        user_node = graph.evaluate('MATCH (u:User {id: $user_id}) RETURN u', user_id=user_id)
        
        # Si ambos nodos existen, crear la relación
        if repo_node and user_node:
            relation = Relationship(repo_node, 'ISSUED_BY', user_node)
            graph.merge(relation)
    
    print("✅ Insertados relaciones entre repositorios y los usuarios que han creado issues en Neo4j")

if __name__ == "__main__":
    repos_users_data_to_neo4j()