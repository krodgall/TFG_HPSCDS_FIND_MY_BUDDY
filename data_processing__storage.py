# -*- coding: utf-8 -*-
"""
Created on Thu Feb 20 13:35:36 2025

@author: carro
"""

import sqlite3
from github_api import fetch_github_data

# Base de datos SQLite
DB_NAME = 'github_analysis.db'

def process_repository(owner_repo, repo):
    """ Procesa un repositorio de GitHub y almacena los datos en la base de datos. """
    print(f"\n🔄 Procesando {owner_repo}/{repo}...\n")
    
    # Conectar a la base de datos
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Obtener información del dueño del repositorio
    url_owner_repo = f'https://api.github.com/users/{owner_repo}'
    owner_repo_data = fetch_github_data(url_owner_repo)
    
    if owner_repo_data:
        
        #Insertar dueño del repositorio en USERS
        cursor.execute('''
        INSERT OR IGNORE INTO users(
            login,
            name,
            type,
            company,
            bio,
            location,
            avatar_url,
            public_repos
        ) VALUES (?,?,?,?,?,?,?,?)
        ''',
                (owner_repo_data['login'],
                 owner_repo_data.get('name'),
                 owner_repo_data.get('type'),
                 owner_repo_data.get('company'),
                 owner_repo_data.get('bio'),
                 owner_repo_data.get('location'),
                 owner_repo_data.get('avatar_url'),
                 owner_repo_data.get('public_repos')
                 )
        )
        
        # Obtener el ID del usuario insertado
        cursor.execute('''
        SELECT id FROM users WHERE login =?
        ''',
                (owner_repo_data['login'],)
        )
        owner_repo_id = cursor.fetchone()[0]
        print("✅ Tabla users completada")
        
    # Obtener información del REPOSITORIO
    url_repo = f'https://api.github.com/repos/{owner_repo}/{repo}'
    repo_data = fetch_github_data(url_repo)
    
    if repo_data:
        
        # Insertar repositorio en REPOSITORIES
        cursor.execute('''
        INSERT OR IGNORE INTO repositories(
            user_id,
            name,
            description,
            size,
            principal_language
        ) VALUES (?,?,?,?,?)
        ''',
                (owner_repo_id,
                 repo_data['name'],
                 repo_data.get('description'),
                 repo_data['size'],
                 repo_data['language']
                 )
        )
        
        # Obtener el ID del repositorio insertado
        cursor.execute('''
        SELECT id FROM repositories WHERE name =?
        ''',
                (repo_data['name'],)
        )
        repo_id = cursor.fetchone()[0]
        print("✅ Tabla repositories completada")
    
    # Obtener COMMITS
    url_commits = f'https://api.github.com/repos/{owner_repo}/{repo}/commits'
    commits_data =  fetch_github_data(url_commits)
    
    if commits_data:
        
        # Seleccionr 20 ÚLTIMOS COMMITS para evitar excesos
        for commit in commits_data[:20]:
            author = None
            if commit.get('author'):
                author = commit['author'].get('login', None)
            sha = commit['sha']
            message = commit['commit']['message']
            date = commit ['commit']['author']['date']
        
            # Obtener información del DUEÑO DEL COMMIT
            url_commit_owner = f'https://api.github.com/users/{author}'
            owner_commit_data = fetch_github_data(url_commit_owner)
            
            if owner_commit_data:
                
                #Insertar dueño del commit en USERS
                cursor.execute('''
                INSERT OR IGNORE INTO users(
                    login,
                    name,
                    type,
                    company,
                    bio,
                    location,
                    avatar_url,
                    public_repos
                ) VALUES (?,?,?,?,?,?,?,?)
                ''',
                        (owner_commit_data['login'],
                         owner_commit_data.get('name'),
                         owner_commit_data.get('type'),
                         owner_commit_data.get('company'),
                         owner_commit_data.get('bio'),
                         owner_commit_data.get('location'),
                         owner_commit_data.get('avatar_url'),
                         owner_commit_data.get('public_repos')
                         )
                )
                
                # Obtener el ID del usuario insertado
                cursor.execute('''
                SELECT id FROM users WHERE login =?
                ''',
                        (owner_commit_data['login'],)
                )
                owner_commit_id = cursor.fetchone()[0]
            
            # Insertar commit en COMMITS
            cursor.execute('''
            INSERT OR IGNORE INTO commits(
                repo_id,
                user_id,
                sha,
                message,
                date
            ) VALUES (?,?,?,?,?)       
            ''',
                    (repo_id,
                     owner_commit_id,
                     sha,
                     message,
                     date
                    )
            )
        print("✅ Tabla commits completada")

    # Obtener TOPICS
    url_topics = f'https://api.github.com/repos/{owner_repo}/{repo}/topics'
    topics_data = fetch_github_data(url_topics)
    topics_data = topics_data.get('names',[])
    
    if topics_data:
         
        # Insertar topics en TOPICS
        for topic in topics_data:
            cursor.execute('''
                           INSERT OR IGNORE INTO topics(
                               repo_id,
                               title
                               ) VALUES (?,?)
                           ''',
                           (repo_id,
                            topic
                            )
                           )
        print("✅ Tabla topics completada")
    
    # Obtener FORKS
    url_forks = f'https://api.github.com/repos/{owner_repo}/{repo}/forks'
    forks_data =  fetch_github_data(url_forks)
    
    if forks_data:
        
        # Seleccionr los FORKS
        for fork in forks_data:
            author = fork['owner']['login']
        
            # Obtener información del DUEÑO DEL FORK
            url_fork_owner = f'https://api.github.com/users/{author}'
            owner_fork_data = fetch_github_data(url_fork_owner)
            
            if owner_fork_data:
                
                #Insertar dueño del fork en USERS
                cursor.execute('''
                INSERT OR IGNORE INTO users(
                    login,
                    name,
                    type,
                    company,
                    bio,
                    location,
                    avatar_url,
                    public_repos
                ) VALUES (?,?,?,?,?,?,?,?)
                ''',
                        (owner_fork_data['login'],
                         owner_fork_data.get('name'),
                         owner_fork_data.get('type'),
                         owner_fork_data.get('company'),
                         owner_fork_data.get('bio'),
                         owner_fork_data.get('location'),
                         owner_fork_data.get('avatar_url'),
                         owner_fork_data.get('public_repos')
                         )
                )
                
                # Obtener el ID del usuario insertado
                cursor.execute('''
                SELECT id FROM users WHERE login =?
                ''',
                        (owner_fork_data['login'],)
                )
                owner_fork_id = cursor.fetchone()[0]
            
            # Insertar fork en FORKS
            cursor.execute('''
            INSERT OR IGNORE INTO forks(
                repo_id,
                user_id
            ) VALUES (?,?)       
            ''',
                    (repo_id,
                     owner_fork_id
                    )
            )
        print("✅ Tabla forks completada")
        
    # Obtener STARGAZERS
    url_stargazers = f'https://api.github.com/repos/{owner_repo}/{repo}/stargazers'
    stargazers_data =  fetch_github_data(url_stargazers)
    
    if stargazers_data:
        
        # Seleccionr STARGAZERS
        for stargazer in stargazers_data:
            author = stargazer['login']
        
            # Obtener información del DUEÑO DEL STARGAZER
            url_stargazer_owner = f'https://api.github.com/users/{author}'
            owner_stargazer_data = fetch_github_data(url_stargazer_owner)
            
            if owner_stargazer_data:
                
                #Insertar dueño del stargazer en USERS
                cursor.execute('''
                INSERT OR IGNORE INTO users(
                    login,
                    name,
                    type,
                    company,
                    bio,
                    location,
                    avatar_url,
                    public_repos
                ) VALUES (?,?,?,?,?,?,?,?)
                ''',
                        (owner_stargazer_data['login'],
                         owner_stargazer_data.get('name'),
                         owner_stargazer_data.get('type'),
                         owner_stargazer_data.get('company'),
                         owner_stargazer_data.get('bio'),
                         owner_stargazer_data.get('location'),
                         owner_stargazer_data.get('avatar_url'),
                         owner_stargazer_data.get('public_repos')
                         )
                )
                
                # Obtener el ID del usuario insertado
                cursor.execute('''
                SELECT id FROM users WHERE login =?
                ''',
                        (owner_stargazer_data['login'],)
                )
                owner_stargazer_id = cursor.fetchone()[0]
            
            # Insertar stargazer en STARGAZERS
            cursor.execute('''
            INSERT OR IGNORE INTO stargazers(
                repo_id,
                user_id
            ) VALUES (?,?)       
            ''',
                    (repo_id,
                     owner_stargazer_id
                    )
            )
        print("✅ Tabla stargazers completada")
        
    # Obtener ISSUES
    url_issues = f'https://api.github.com/repos/{owner_repo}/{repo}/issues'
    issues_data =  fetch_github_data(url_issues)
    
    if issues_data:
        
        # Seleccionr 50 ÚLTIMOS ISSUES para evitar excesos
        for issue in issues_data:
            author = issue['user']['login']
            number = issue['number']
            title = issue['title']
            status = issue['state']
            creation_date = issue['created_at']
        
            # Obtener información del DUEÑO DEL ISSUE
            url_issue_owner = f'https://api.github.com/users/{author}'
            owner_issue_data = fetch_github_data(url_issue_owner)
            
            if owner_issue_data:
                
                #Insertar dueño del issue en USERS
                cursor.execute('''
                INSERT OR IGNORE INTO users(
                    login,
                    name,
                    type,
                    company,
                    bio,
                    location,
                    avatar_url,
                    public_repos
                ) VALUES (?,?,?,?,?,?,?,?)
                ''',
                        (owner_issue_data['login'],
                         owner_issue_data.get('name'),
                         owner_issue_data.get('type'),
                         owner_issue_data.get('company'),
                         owner_issue_data.get('bio'),
                         owner_issue_data.get('location'),
                         owner_issue_data.get('avatar_url'),
                         owner_issue_data.get('public_repos')
                         )
                )
                
                # Obtener el ID del usuario insertado
                cursor.execute('''
                SELECT id FROM users WHERE login =?
                ''',
                        (owner_issue_data['login'],)
                )
                owner_issue_id = cursor.fetchone()[0]
            
            # Insertar issue en ISSUES
            cursor.execute('''
            INSERT OR IGNORE INTO issues(
                repo_id,
                user_id,
                number,
                title,
                status,
                creation_date
            ) VALUES (?,?,?,?,?,?)       
            ''',
                    (repo_id,
                     owner_issue_id,
                     number,
                     title,
                     status,
                     creation_date
                    )
            )
        print("✅ Tabla issues completada")
        
    # Obtener LANGUAGES
    url_languages = f'https://api.github.com/repos/{owner_repo}/{repo}/languages'
    languages_data = fetch_github_data(url_languages)
    total_bytes = sum(languages_data.values())
    
    if languages_data:
            
        # Insertar cada lenguaje con su porcentaje de uso en LANGUAGES
        for lang, bytes_count in languages_data.items():
            
            percentage = (bytes_count / total_bytes) * 100
         
            cursor.execute('''
                           INSERT OR IGNORE INTO languages(
                               repo_id,
                               name,
                               percentage
                               ) VALUES (?,?,?)
                           ''',
                           (repo_id,
                            lang,
                            percentage
                            )
                           )
        print("✅ Tabla languages completada")
        
    conn.commit()
    conn.close()

def process_repositories_from_file(filename):
    '''Función para leer una lista de repositorios desde un archivo de texto'''
    with open(filename, 'r', encoding='utf-8') as file:
        for line in file:
            parts = line.strip().split('/')
            if len(parts) ==2:
                owner, repo = parts
                process_repository(owner, repo)
            else:
                print(f'⚠️ formato incorrecto en la línea: {line}')
