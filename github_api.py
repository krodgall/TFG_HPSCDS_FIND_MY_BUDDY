# -*- coding: utf-8 -*-
"""
Created on Thu Feb 20 13:40:30 2025

@author: carro
"""

import requests
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()
github_token = os.getenv('github_token')
HEADERS = {'Authorization': f'Bearer {github_token}'}

def fetch_github_data(url, download_path=None):
    '''Accede a la API de Github o descarga un archivo.'''
    response = requests.get(url, headers=HEADERS, stream=True)
    
    if response.status_code == 200:
        # Si es una solicitud normal, devolver JSON
        if download_path is None:
            return response.json()
        else:
            # Si se proporciona una ruta de descarga, guarda el archivo
            with open(download_path,'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            return download_path #Devolver la ruta del archivo guardado
    else:
        print(f'Error {response.status_code}: {response.text}')
        return None
