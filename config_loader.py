import yaml
import os

def load_config(path="config.yml"):
    # Obtener el directorio de este archivo (config_loader.py)
    base_dir = os.path.dirname(__file__)
    config_path = os.path.join(base_dir, path)
    config_path = os.path.abspath(config_path)

    with open(config_path, 'r', encoding='utf-8') as file:
        config = yaml.safe_load(file)

    # Hacer que rutas internas del YAML sean absolutas respecto al directorio base
    for key in ['github_analysis_db', 'repos_file', 'exclude_list', 'users_db', 'migrated_users_csv']:
        if key in config and not os.path.isabs(config[key]):
            config[key] = os.path.join(os.path.dirname(config_path), config[key])

    return config