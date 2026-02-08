# -*- coding: utf-8 -*-
"""
Created on Sun Feb 23 12:58:18 2025

@author: carro
"""
import tarfile
import os
import re
import shutil
import json
import xml.etree.ElementTree as ET
import sys
import os

# Añade la ruta al proyecto para poder importar config_loader
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config_loader import load_config

config = load_config()

# Cargar palabras a excluir desde un archivo externo
def load_exclusion_list(file_path):
    if not os.path.exists(file_path):
        return set()
    with open(file_path, encoding="utf-8") as f:
        return set(line.strip().lower() for line in f if line.strip())

# Filtro general de dependencias
def is_valid_dependency(dep, exclusion_list):
    dep = dep.strip().lower()
    if not dep:
        return False
    if dep in exclusion_list:
        return False
    if len(dep) == 1:
        return False
    if dep.isdigit():
        return False
    return True

def extract_python_dependencies(file_path, dependencies, exclusion_list):
    with open(file_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            match = re.match(r'^\s*(?:import|from)\s+([\w\.]+)', line)
            if match:
                dep = match.group(1).split('.')[0]
                if is_valid_dependency(dep, exclusion_list):
                    dependencies[dep] = "python_import"

def extract_requirements_txt(file_path, dependencies, exclusion_list):
    with open(file_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):  
                dep = re.split(r'[=<>]', line)[0]
                if is_valid_dependency(dep, exclusion_list):
                    dependencies[dep] = "requirements_txt"

def extract_javascript_dependencies(file_path, dependencies, exclusion_list):
    with open(file_path, encoding="utf-8", errors="replace") as f:
        try:
            data = json.load(f)
            for section in ("dependencies", "devDependencies"):
                if section in data:
                    for dep in data[section].keys():
                        if is_valid_dependency(dep, exclusion_list):
                            dependencies[dep] = "javascript"
        except json.JSONDecodeError:
            pass

def extract_typescript_imports(file_path, dependencies, exclusion_list):
    with open(file_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            match = re.match(r'^\s*import\s+.*\s+from\s+["\']([\w@/-]+)["\']', line)
            if match:
                dep = match.group(1)
                if is_valid_dependency(dep, exclusion_list):
                    dependencies[dep] = "typescript_import"

def extract_c_cpp_dependencies(file_path, dependencies, exclusion_list):
    with open(file_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            match = re.match(r'^\s*#include\s+[<"]([\w\.]+)[">]', line)
            if match:
                dep = match.group(1).split('.')[0]
                if is_valid_dependency(dep, exclusion_list):
                    dependencies[dep] = "c_cpp_include"

def extract_r_dependencies(file_path, dependencies, exclusion_list):
    with open(file_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            match = re.match(r'^\s*(?:library|require)\(["\']?([\w]+)["\']?\)', line)
            if match:
                dep = match.group(1)
                if is_valid_dependency(dep, exclusion_list):
                    dependencies[dep] = "r_library"

def extract_java_maven(file_path, dependencies, exclusion_list):
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        for dep in root.findall(".//dependency"):
            group_id = dep.find("groupId")
            artifact_id = dep.find("artifactId")
            if group_id is not None and artifact_id is not None:
                full_dep = f"{group_id.text}:{artifact_id.text}"
                if is_valid_dependency(full_dep, exclusion_list):
                    dependencies[full_dep] = "java_maven"
    except ET.ParseError:
        pass

def extract_java_gradle(file_path, dependencies, exclusion_list):
    with open(file_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            match = re.search(r'implementation\s+["\']([\w\-.]+):([\w\-.]+)["\']', line)
            if match:
                dep = f"{match.group(1)}:{match.group(2)}"
                if is_valid_dependency(dep, exclusion_list):
                    dependencies[dep] = "java_gradle"

def extract_java_imports(file_path, dependencies, exclusion_list):
    with open(file_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            match = re.match(r'^\s*import\s+([\w\.]+);', line)
            if match:
                dep = match.group(1).split('.')[0]
                if is_valid_dependency(dep, exclusion_list):
                    dependencies[dep] = "java_import"

def extract_ruby_gemfile(file_path, dependencies, exclusion_list):
    with open(file_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            match = re.match(r'^\s*gem\s+["\']([\w-]+)["\']', line)
            if match:
                dep = match.group(1)
                if is_valid_dependency(dep, exclusion_list):
                    dependencies[dep] = "ruby_gemfile"

def extract_ruby_requires(file_path, dependencies, exclusion_list):
    with open(file_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            match = re.match(r'^\s*require\s+["\']([\w-]+)["\']', line)
            if match:
                dep = match.group(1)
                if is_valid_dependency(dep, exclusion_list):
                    dependencies[dep] = "ruby_require"

def get_dependencies(tar_path, exclude_file=config['exclude_list']):
    dependencies = {}
    exclusion_list = load_exclusion_list(exclude_file)
    temp_dir = "temp_code"

    with tarfile.open(tar_path, "r:gz") as tar:
        for member in tar.getmembers():
            if ".jekyll-cache" not in member.name:
                tar.extract(member, temp_dir)

    for root, _, files in os.walk(temp_dir):
        for file in files:
            file_path = os.path.join(root, file)
            if file == "requirements.txt":
                extract_requirements_txt(file_path, dependencies, exclusion_list)
            elif file == "package.json":
                extract_javascript_dependencies(file_path, dependencies, exclusion_list)
            elif file.endswith(".py"):
                extract_python_dependencies(file_path, dependencies, exclusion_list)
            elif file.endswith((".c", ".cpp", ".h")):
                extract_c_cpp_dependencies(file_path, dependencies, exclusion_list)
            elif file.endswith((".r", ".R")):
                extract_r_dependencies(file_path, dependencies, exclusion_list)
            elif file == "pom.xml":
                extract_java_maven(file_path, dependencies, exclusion_list)
            elif file == "build.gradle":
                extract_java_gradle(file_path, dependencies, exclusion_list)
            elif file.endswith(".java"):
                extract_java_imports(file_path, dependencies, exclusion_list)
            elif file == "Gemfile":
                extract_ruby_gemfile(file_path, dependencies, exclusion_list)
            elif file.endswith(".rb"):
                extract_ruby_requires(file_path, dependencies, exclusion_list)
            elif file.endswith((".ts", ".tsx")):
                extract_typescript_imports(file_path, dependencies, exclusion_list)

    shutil.rmtree(temp_dir)
    return dependencies