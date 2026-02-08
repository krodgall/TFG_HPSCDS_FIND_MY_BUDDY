# -*- coding: utf-8 -*-
"""
Created on Sun Feb 23 13:14:54 2025

@author: carro
"""

import os
from dotenv import load_dotenv
from py2neo import Graph, Node, Relationship, NodeMatcher

def deps_data_to_neo4j(owner, repo, sha, dependencies_with_sources):
    """ Almacena relaciones en Neo4j """
    # Conexión a Neo4j
    load_dotenv()
    neo4j_password = os.getenv('neo4j_password')
    graph = Graph('bolt://localhost:7688', auth=('neo4j', neo4j_password))
    
    # Búsqueda del commit
    matcher = NodeMatcher(graph)
    commit_node = matcher.match("Commit", sha=sha).first()

    for dep, source in dependencies_with_sources.items():
        dep_node = matcher.match('Dependency', name=dep).first()
        if not dep_node:
            dep_node = Node("Dependency", name=dep)
            graph.create(dep_node)
        relation = Relationship(commit_node, "HAS_DEPENDENCY", dep_node, source=source)
        graph.merge(relation)
