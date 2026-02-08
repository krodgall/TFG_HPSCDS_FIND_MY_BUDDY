from pyvis.network import Network
import os, glob, math, random
from collections import defaultdict

def source_to_language(source):
    mapping = {
        "python_import": "Python",
        "requirements_txt": "Python",
        "javascript": "JavaScript",
        "typescript_import": "TypeScript",
        "java_maven": "Java",
        "java_gradle": "Java",
        "java_import": "Java",
        "r_library": "R",
        "ruby_require": "Ruby",
        "ruby_gemfile": "Ruby",
        "c_cpp_include": "C/C++",
    }
    return mapping.get(source, source)

def get_languages_and_dependencies_from_neo4j(graph):
    # Obtener dependencias y su fuente
    query = """
    MATCH (:Commit)-[r:HAS_DEPENDENCY]->(d:Dependency)
    RETURN d.name AS dep, r.source AS source
    """

    result = graph.run(query)

    dependencies_by_language = defaultdict(list)
    for record in result:
        language = source_to_language(record["source"])  # convertir source a lenguaje
        dependencies_by_language[language].append(record["dep"])

    # Elimina duplicados
    dependencies_by_language = {
        lang: sorted(set(deps)) for lang, deps in dependencies_by_language.items()
    }

    languages = list(dependencies_by_language.keys())

    # Obtener resto de lenguajes
    query = "MATCH (l:Language) RETURN l.name AS lang"
    result = graph.run(query)

    for record in result:
        lang = record["lang"]
        if lang in ["C", "C++"]:
            lang = "C/C++"
        if lang not in languages:
            languages.append(lang)

    languages = sorted(languages)
    return languages, dependencies_by_language

def get_user_languages(graph, username):
    query = """
    MATCH (u:User {login: $username})<-[:CREATED_BY]-(c:Commit)<-[:HAS_COMMIT]-(r:Repository)-[:HAS_LANGUAGE]->(l:Language)
    RETURN DISTINCT l.name AS language
    """
    result = graph.run(query, username=username)
    return sorted({record["language"] for record in result if record["language"]})

def user_browser_by_dep(graph, dep):
    query = """
    MATCH (u:User)<-[:CREATED_BY]-(c:Commit)-[:HAS_DEPENDENCY]->(d:Dependency {name: $dep})
    RETURN u.login AS login
    """
    # Ejecutar la consulta con la conexión proporcionada
    result = graph.run(query, dep=dep)

    # Extraer y devolver los login de los usuarios
    return list({record['login'] for record in result if record['login'] is not None})

def language_to_sources(language):
    mapping = {
        "Python": ["python_import", "requirements_txt"],
        "JavaScript": ["javascript"],
        "TypeScript": ["typescript_import"],
        "Java": ["java_maven", "java_gradle", "java_import"],
        "R": ["r_library"],
        "Ruby": ["ruby_require", "ruby_gemfile"],
        "C/C++": ["c_cpp_include"]
    }

    return mapping.get(language, [])

def user_browser_by_language(graph, language):
    sources = language_to_sources(language)
    
    users = []

    if sources:
        # Consulta 1: Buscar usuarios por dependencias con source
        query_sources = """
        MATCH (u:User)<-[:CREATED_BY]-(:Commit)-[r:HAS_DEPENDENCY]->(:Dependency)
        WHERE r.source IN $sources
        RETURN DISTINCT u.login AS login
        """
        result = graph.run(query_sources, parameters={"sources": sources})
        users = [record['login'] for record in result if record['login']]
    
    # Si no se encontraron usuarios por dependencias, buscar por repositorios que usan el lenguaje
    if not users:
        query_fallback = """
        MATCH (u:User)<-[:CREATED_BY]-(r:Repository)-[:HAS_LANGUAGE]->(l:Language)
        WHERE l.name = $language OR (l.name IN ['C', 'C++'] AND $language = 'C/C++')
        RETURN DISTINCT u.login AS login
        """
        result = graph.run(query_fallback, parameters={"language": language})
        users = [record['login'] for record in result if record['login']]

    return users

def browser(graph, user, mode):
    queries = {
            "users": """
                MATCH (u:User {login: $user})-[*1..4]-(other:User)
                WHERE other.login <> $user
                RETURN DISTINCT other.login AS result
            """,
            "dependency": """
                MATCH (u:User {login: $user})<-[:CREATED_BY]-(:Commit)-[:HAS_DEPENDENCY]->(:Dependency)<-[:HAS_DEPENDENCY]-(:Commit)-[:CREATED_BY]->(other:User)
                WHERE other.login <> $user
                RETURN DISTINCT other.login AS result
            """,
            "language": """
                MATCH (u:User {login: $user})<-[:CREATED_BY]-(:Commit)<-[:HAS_COMMIT]-(:Repository)-[:HAS_LANGUAGE]->(l:Language)<-[:HAS_LANGUAGE]-(:Repository)-[:HAS_COMMIT]->(:Commit)-[:CREATED_BY]->(other:User)
                WHERE other.login <> $user
                RETURN DISTINCT other.login AS result
            """,
            "repository": """
                MATCH (u:User {login: $user})<-[:CREATED_BY]-(:Commit)<-[:HAS_COMMIT]-(:Repository)-[:HAS_COMMIT]->(:Commit)-[:CREATED_BY]->(other:User)
                WHERE other.login <> $user
                RETURN DISTINCT other.login AS result
            """,
            "topic": """
                MATCH (u:User {login: $user})<-[:CREATED_BY]-(:Commit)<-[:HAS_COMMIT]-(:Repository)-[:HAS_TOPIC]->(:Topic)<-[:HAS_TOPIC]-(:Repository)-[:HAS_COMMIT]->(:Commit)-[:CREATED_BY]->(other:User)
                WHERE other.login <> $user
                RETURN DISTINCT other.login AS result
            """,
            "company": """
                MATCH (u:User {login: $user})-[:WORKS_AT]->(:Company)<-[:WORKS_AT]-(other:User)
                WHERE other.login <> $user
                RETURN DISTINCT other.login AS result
            """
    }

    if mode not in queries:
        raise ValueError(f"Unknown mode: {mode}")

    result = graph.run(queries[mode], user=user)
    return list({record['result'] for record in result if record['result'] is not None})

def connections_browser_by_users(graph, user1, user2):
    query="""
    MATCH path = (u1:User {login: $user1})-[*1..4]-(u2:User {login: $user2})
    RETURN path
    """

    # Ejecutar la consulta con la conexión proporcionada
    result = graph.run(query, user1=user1, user2=user2)
    paths = list(result)

    path_count = len(paths)
    
    # Recolectamos únicamente nodos intermedios representativos (el nodo central)
    unique_node_ids = set()
    node_by_label = defaultdict(set)

    for record in paths:
        path = record["path"]
        nodes = list(path.nodes)

        # Solo considerar caminos con al menos 3 nodos
        if len(nodes) >= 3:
            center_node = nodes[len(nodes) // 2]
            center_id = center_node.identity

            if center_id not in unique_node_ids:
                unique_node_ids.add(center_id)
                for label in center_node.labels:
                    node_by_label[label].add(center_node)

    # Convertir los sets a listas
    nodes_by_type = {label: list(nodes) for label, nodes in node_by_label.items()}
    total_unique_nodes = len(unique_node_ids)

    return {
        "path_count": path_count,
        "total_unique_nodes": total_unique_nodes,
        "nodes_by_type": nodes_by_type
    }

def get_node_image_url(node):
    label = next(iter(getattr(node, 'labels', node.get('labels', {"Unknown"}))), "Unknown")
    base_url = "https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72"

    emoji_map = {
        'User':       f"{base_url}/1f464.png",  # 👤
        'Topic':      f"{base_url}/1f3f7.png",  # 🏷️
        'Company':    f"{base_url}/1f4bc.png",  # 💼
        'Repository': f"{base_url}/1f4e6.png",  # 📦
        'Language':   f"{base_url}/1f4bb.png",  # 💻
        'Commit':     f"{base_url}/1f4dd.png",  # 📝
    }

    return emoji_map.get(label, f"{base_url}/1f517.png")  # 🔗 default:

def user_graph_by_dep(graph, dep):
    query = """
    MATCH p=(u:User)<-[:CREATED_BY]-(c:Commit)-[:HAS_DEPENDENCY]->(d:Dependency {name: $dep})
    RETURN u, d
    """
    result = graph.run(query, dep=dep)
    net = Network(height="490px", width="100%", directed=False)

    added_edges = set()

    for record in result:
        user = record["u"]
        dependency = record["d"]

        user_id = f"user_{user.identity}"
        dep_id = f"dep_{dependency.identity}"

        # Agregar nodo User
        net.add_node(
            user_id,
            label=user.get("login", f"User {user_id}"),
            title="User",
            shape="image",
            image=get_node_image_url({'labels': {'User'}}),
            size=15
        )

        # Agregar nodo Dependency
        net.add_node(
            dep_id,
            label=dependency.get("name", f"Dep {dep_id}"),
            title="Dependency",
            shape="image",
            image=get_node_image_url({'labels': {'Dependency'}}),
            size=15
        )

        # Agregar arista directa de User -> Dependency (si no existe ya)
        edge_key = (user_id, dep_id)
        if edge_key not in added_edges:
            net.add_edge(user_id, dep_id)
            added_edges.add(edge_key)

    # Asegurar que la carpeta static/ existe
    if not os.path.exists("static"):
        os.makedirs("static")

    graph_path = "static/graph.html"
    net.save_graph(graph_path)

    print(f"[INFO] Grafo guardado en: {graph_path}")

    return "graph.html"

def user_graph_by_language(graph, language):
    sources = language_to_sources(language)
    users = []
    mode = None

    # Primer intento: por dependencias
    if sources:
        query_sources = """
        MATCH (u:User)<-[:CREATED_BY]-(:Commit)-[r:HAS_DEPENDENCY]->(:Dependency)
        WHERE r.source IN $sources
        RETURN DISTINCT u
        """
        result = graph.run(query_sources, parameters={"sources": sources})
        users = [record["u"] for record in result]
        if users:
            mode = "dependencies"

    # Segundo intento: por repos y lenguajes directamente
    if not users:
        query_fallback = """
        MATCH (u:User)<-[:CREATED_BY]-(r:Repository)-[:HAS_LANGUAGE]->(l:Language)
        WHERE l.name = $language OR (l.name IN ['C', 'C++'] AND $language = 'C/C++')
        RETURN DISTINCT u
        """
        result = graph.run(query_fallback, parameters={"language": language})
        users = [record["u"] for record in result]
        mode = "repos" if users else None

    # Inicializa grafo
    net = Network(height="490px", width="100%", directed=False)
    added_edges = set()

    # Crear nodo del lenguaje
    language_node_id = f"lang_{language.lower()}"
    net.add_node(
        language_node_id,
        label=language,
        title="Language",
        shape="image",
        image=get_node_image_url({'labels': {'Language'}}),
        size=20
    )

    for user in users:
        user_id = f"user_{user.identity}"
        net.add_node(
            user_id,
            label=user.get("login", f"User {user_id}"),
            title="User",
            shape="image",
            image=get_node_image_url({'labels': {'User'}}),
            size=15
        )

        edge_key = (language_node_id, user_id)
        if edge_key not in added_edges:
            net.add_edge(language_node_id, user_id)
            added_edges.add(edge_key)

    # Guardar grafo
    if not os.path.exists("static"):
        os.makedirs("static")

    graph_path = "static/graph.html"
    net.save_graph(graph_path)

    print(f"[INFO] Grafo guardado en: {graph_path} (fuente: {mode})")

    return "graph.html"

def connections_graph_by_users(graph, user1, user2):
    for filepath in glob.glob("static/graph_path_*.html"):
        os.remove(filepath)

    query = """
    MATCH path = (u1:User {login: $user1})-[*1..4]-(u2:User {login: $user2})
    RETURN path
    """
    result = graph.run(query, user1=user1, user2=user2)
    paths = list(result)

    if not paths:
        print("[INFO] No paths were found among the users.")
        return None

    if not os.path.exists("static"):
        os.makedirs("static")

    # GRAFO INICIAL
    net_init = Network(height="490px", width="100%", directed=False)
    for user in [user1, user2]:
        net_init.add_node(
            user,
            shape="image",
            image=get_node_image_url({'labels': {'User'}}),
            title=user,
            size=25
        )
    net_init.add_edge(user1, user2, label=f"{len(paths)} paths", title="Click to see paths", color="#A0C4FF")
    net_init.save_graph("static/graph_initial.html")

    # GRAFO DE CAMINOS
    net_paths = Network(height="490px", width="100%", directed=False)
    net_paths.set_options("""{
        "physics": {
            "enabled": true,
            "stabilization": {
                "enabled": true,
                "iterations": 1000,
                "updateInterval": 25
            },
            "barnesHut": {
                "gravitationalConstant": -20000,
                "springLength": 150
            },
            "minVelocity": 0.75
        }
    }""")

    # Usuarios principales
    for user in [user1, user2]:
        net_paths.add_node(
            user,
            shape="image",
            image=get_node_image_url({'labels': {'User'}}),
            title=user,
            size= 25
        )

    for i, record in enumerate(paths):
        path = record["path"]
        all_nodes = list(path.nodes)
        if len(all_nodes) < 3:
            continue

        center = all_nodes[len(all_nodes) // 2]
        node_id = f"path_{i}"
        name = center.get("login") or center.get("name") or center.get("title") or f"Commit {center.identity}"
        image_url = get_node_image_url(center)

        net_paths.add_node(
            node_id,
            shape="image",
            image=image_url,
            title=name,
            label=f"Path {i+1} with {len(path.relationships)} jumps",
            size = 15
        )
        net_paths.add_edge(user1, node_id, color="#A0C4FF")
        net_paths.add_edge(node_id, user2, color="#A0C4FF")

    net_paths.save_graph("static/graph_paths.html")

    # GRAFOS DETALLADOS POR CAMINO
    for i, record in enumerate(paths):
        path = record["path"]
        net = Network(height="490px", width="100%", directed=False)

        all_nodes = list(path.nodes)
        if len(all_nodes) < 3:
            continue

        n1 = all_nodes[0]
        center = all_nodes[len(all_nodes) // 2]
        n2 = all_nodes[-1]

        for node in [n1, center, n2]:
            node_id = str(node.identity)
            name = node.get("login") or node.get("name") or node.get("title") or f"Commit {node_id}"
            image_url = get_node_image_url(node)
            is_main_user = name in [user1, user2]
            size = 25 if is_main_user else 15

            net.add_node(
                node_id,
                shape="image",
                image=image_url,
                title=name,
                label=name,
                size=size
            )

        net.add_edge(str(n1.identity), str(center.identity), color="#A0C4FF")
        net.add_edge(str(center.identity), str(n2.identity), color="#A0C4FF")
        net.save_graph(f"static/graph_path_{i}.html")

    return "graph_initial.html"

def user_connections_graph(graph, user, mode='users', cluster_by='repository'):
    users = browser(graph, user, mode)
    all_users = list(set(users + [user]))

    net = Network(height="490px", width="100%", directed=False)

    # Configurar física estilo nube
    net.set_options("""
    {
      "physics": {
        "enabled": true,
        "barnesHut": {
          "gravitationalConstant": -30000,
          "springLength": 150,
          "springConstant": 0.04,
          "damping": 0.09
        },
        "minVelocity": 0.75,
        "stabilization": {
          "enabled": true,
          "iterations": 1000,
          "updateInterval": 25
        }
      },
      "nodes": {
        "font": {
          "size": 14
        }
      }
    }
    """)

    added_users = set()

    if cluster_by == 'repository':
        query = """
        MATCH (u:User)-[rel]-(r:Repository)
        WHERE u.login IN $users AND r.name IS NOT NULL AND type(rel) IN ['CREATED_BY', 'FORKED_BY', 'ISSUED_BY', 'STARGAZED_BY']
        RETURN DISTINCT u.login AS user, r.name AS repo, type(rel) AS relation
        UNION ALL
        MATCH (u:User)-[:CREATED_BY]->(:Commit)<-[:HAS_COMMIT]-(r:Repository)
        WHERE u.login IN $users AND r.name IS NOT NULL
        RETURN DISTINCT u.login AS user, r.name AS repo, 'COMMITTED' AS relation
        """
        result = graph.run(query, users=all_users)

        relation_priority = {'COMMITTED': 0, 'CREATED_BY': 1, 'FORKED_BY': 2, 'ISSUED_BY': 3, 'STARGAZED_BY': 4}
        user_repo = {}

        for record in result:
            u, repo, rel = record['user'], record['repo'], record['relation']
            if (u, repo) not in user_repo or relation_priority[rel] < relation_priority[user_repo[(u, repo)][0]]:
                user_repo[(u, repo)] = (rel, relation_priority[rel])

        repo_users = defaultdict(set)
        for (u, r), _ in user_repo.items():
            if u != user:
                repo_users[r].add(u)

        # Agregar nodos de repos y sus usuarios
        for repo, user_set in repo_users.items():
            net.add_node(
                repo,
                label=f"📦 {repo}",
                shape="ellipse",
                color="#cccccc",
                size=20
            )
            for other_user in user_set:
                if other_user not in added_users:
                    net.add_node(
                        other_user,
                        label=other_user,
                        shape="image",
                        image=get_node_image_url({'labels': {'User'}}),
                        size=15
                    )
                    added_users.add(other_user)
                net.add_edge(repo, other_user, color="#A0C4FF")

    elif cluster_by == 'topic':
        query = """
        MATCH (u:User)-[rel]-(:Repository)-[:HAS_TOPIC]->(t:Topic)
        WHERE u.login IN $users AND t.title IS NOT NULL AND type(rel) IN ['CREATED_BY', 'FORKED_BY', 'ISSUED_BY', 'STARGAZED_BY']
        RETURN DISTINCT u.login AS user, t.title AS topic, type(rel) AS relation
        UNION ALL
        MATCH (u:User)-[:CREATED_BY]->(:Commit)<-[:HAS_COMMIT]-(:Repository)-[:HAS_TOPIC]->(t:Topic)
        WHERE u.login IN $users AND t.title IS NOT NULL
        RETURN DISTINCT u.login AS user, t.title AS topic, 'COMMITTED' AS relation
        """
        result = graph.run(query, users=all_users)
        relation_priority = {'COMMITTED': 0, 'CREATED_BY': 1, 'FORKED_BY': 2, 'ISSUED_BY': 3, 'STARGAZED_BY': 4}
        user_topic = {}

        for record in result:
            u, topic, rel = record['user'], record['topic'], record['relation']
            key = (u, topic)
            if key not in user_topic or relation_priority[rel] < relation_priority[user_topic[key][0]]:
                user_topic[key] = (rel, relation_priority[rel])

        topic_users = defaultdict(set)
        for (u, t), _ in user_topic.items():
            if u != user:
                topic_users[t].add(u)

        for topic, user_set in topic_users.items():
            net.add_node(topic, label=f"🏷️ {topic}", shape="ellipse", color="#cccccc", size=20)
            for other_user in user_set:
                if other_user not in added_users:
                    net.add_node(other_user, label=other_user, shape="image",
                                 image=get_node_image_url({'labels': {'User'}}), size=15)
                    added_users.add(other_user)
                net.add_edge(topic, other_user, color="#A0C4FF")

    elif cluster_by == 'dependency':
        query = """
        MATCH (u:User)<-[:CREATED_BY]-(:Commit)-[:HAS_DEPENDENCY]->(d:Dependency)
        WHERE u.login IN $users AND d.name IS NOT NULL
        RETURN DISTINCT u.login AS user, d.name AS dep
        """
        result = graph.run(query, users=all_users)
        dep_users = defaultdict(set)
        for record in result:
            dep_users[record["dep"]].add(record["user"])

        for dep, user_set in dep_users.items():
            net.add_node(dep, label=f"🔗 {dep}", shape="ellipse", color="#cccccc", size=20)
            for other_user in user_set:
                if other_user not in added_users:
                    net.add_node(other_user, label=other_user, shape="image",
                                image=get_node_image_url({'labels': {'User'}}), size=15)
                    added_users.add(other_user)
                net.add_edge(dep, other_user, color="#A0C4FF")

    # Nodo central del usuario principal
    net.add_node(
        user,
        label=user,
        title=f"👤 {user}",
        shape="image",
        image=get_node_image_url({'labels': {'User'}}),
        size=25
    )

    # Conectar a los usuarios aislados
    for other_user in users:
        if other_user != user and other_user not in added_users:
            net.add_node(
                other_user,
                label=other_user,
                shape="image",
                image=get_node_image_url({'labels': {'User'}}),
                size=15
            )
        net.add_edge(user, other_user, color="#999999")

    if not os.path.exists("static"):
        os.makedirs("static")

    path = "static/graph_user_connections.html"
    net.save_graph(path)
    print(f"[INFO] Grafo guardado en: {path}")
    return "graph_user_connections.html"