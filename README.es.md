# 👥 FINDMYBUDDY 👥

Herramienta de Búsqueda Inteligente para la Transferencia de Conocimientos en Entornos Corporativos

---

## 🚀 Descripción

**FINDMYBUDDY** accede a la API de GitHub para extraer información relevante de repositorios que se almacena en una base de datos. A partir de esta información, se realiza un procesamiento orientado a identificar relaciones no triviales entre usuarios. Finalmente, a través de una interfaz gráfica, el usuario puede realizar consultas específicas sobre una base de datos gráfica para identificar relaciones de interés que, de otro modo, pasarían desapercibidas.

---

## 🧩 Funcionalidades Clave

- 🕵️‍♂️ Búsqueda de conexiones entre desarrolladores mediante commits, empresas, repositorios, dependencias, lenguajes y temas.
- 🧠 Exploración por competencias (dependencias y lenguajes).
- 📊 Visualización en grafo interactivo (PyVis y Neo4j).
- ⚙️ Backend modular que integra extracción de datos desde GitHub y almacenamiento en SQLite + Neo4j.
- 📁 Gestión de perfil con selección personalizada de lenguajes para filtrar competencias.
- 🧼 Herramientas de limpieza y backup de bases de datos.

---

## 🛠️ Requisitos del sistema

### 🗃️ SQLite

**SQLite** se utiliza como base de datos relacional local para almacenar información extraída desde GitHub (usuarios, repositorios, commits, etc.).

- La mayoría de sistemas operativos modernos ya incluyen sqlite3. Puedes verificarlo con:

    '''bash

    sqlite3 --version

- Si necesitas instalarlo en Ubuntu/Debian:

    '''bash

    sudo apt install sqlite3

- En macOS:

    '''bash

    brew install sqlite

- En Windows: 

    Puedes usar el binario oficial desde (sqlite.org/download.html)

### 🌐 Neo4j

**Neo4j** se usa como base de datos de grafos para modelar relaciones complejas entre usuarios, repositorios, dependencias y otros elementos.

- Puedes usar:

    **Neo4j Desktop** (https://neo4j.com/download/) para explorar y visualizar datos manualmente.

    **Neo4j Community Edition** (https://neo4j.com/download-center/#community)  si se desea usar scripts de respaldo, línea de comandos o automatización.

- Credenciales esperadas por defecto:

    Host: localhost

    Bolt port: 7688 (⚠️ este puerto está hardcodeado en el proyecto)

    Usuario: neo4j

    Contraseña: definida en .env como neo4j_password

---

## ⚙️ Instalación y configuración

### 1. Clona el repositorio

'''bash

git clone https://github.com/tu-org/findmybuddy.git

cd findmybuddy

### 2. Instala las dependencias

pip install -r requirements.txt

### 3. Variables de entorno

Crea un archivo .env en la raíz del proyecto:

github_token=TU_TOKEN_GITHUB

neo4j_password=TU_PASSWORD_NEO4J

app_secret_key=UNA_LLAVE_SECRETA

---

## 🧪 Primera ejecución del sistema

Una vez instalado, la base de datos SQLite ya contiene información sobre los repositorios que se encuentran en el archivo repos_analysed.txt, no obstante esta información no se encuentra dentro de la base de datos de Neo4J. Por lo tanto, para la primera ejecución, se deberá proceder de la siguiente forma:

    1. Inicializar neo4j y mantener la consola abierta:
        Existe un archivo .bat para inicializar neo4j. No obstante, se deberá modificar el nombre del directorio a donde se encuentre alojado Neo4j-community\bin.
    2. Ejecutar el script repos_users_data_to_neo4j.py.
    3. Esperar a que se realice la migración por completo.
    4. Ejecutar el script main_analyze_commits.py.
    5. Ejecutar el script app_main.py desde la Terminal como ADMINISTRADOR y mantener abierta:
    
        ''' bash
        cd app_web
        python app_main.py

    6. Ya se podrá acceder a la página web: (http://localhost:5000)
        
        Login: trivialfis
        Password: admin2

---

## 	🏃 Ejecución del sistema

    1. Inicializar neo4j y mantener la consola abierta.
    2. Ejecutar el script app_main.py desde la Terminal como ADMINISTRADOR y mantener abierta:
    
        ''' bash
        cd app_web
        python app_main.py

    3. Ya se podrá acceder a la página web: (http://localhost:5000)

---

## 📖 Uso del sistema

### Para analizar nuevos repositorios:

Antes que nada, tener en cuenta que el repositorio a analizar no sea demasiado pesado.

    1. Ingresar el/los repositorio/s que se desea analizar en una columna en repos.txt como sigue: dueño/repositorio.
    2. Modificar los directorios BACKUP_DIR y NEO4J_HOME de analysis_main.bat y ejecutar el archivo.
    4. Finalizado el proceso, ejecutar migrate_user.py.
    5. Una vez finalizado, se recomienda cortar la información de repos.txt e incluirlo en repos_analized.txt.

### Gestión de usuarios:

Los usuarios registrados en la aplicación web son aquellos que han sido analizados. El sistema crea una contraseña aleatoria para cada usuario y se almacena en migrated_users.csv. Esa contraseña puede ser otorgada a cada usuario y luego este podrá cambiarla.

### Gestión de bases de datos:

El sistema ofrece las siguientes posibilidades para gestionar la base de datos SQLite:

    1. Crear un respaldo de la base de datos SQLite:

        '''bash
        cd .../GITLAB-ULS-FindMyBuddy
        python -c "from database_utils import backup_sqlite; backup_sqlite('github_analysis.db', 'github_analysis_backup.db')"
        

    2. Eliminar toda la información de la base de datos SQLite:

        '''bash
        cd .../GITLAB-ULS-FindMyBuddy
        python -c "from database_utils import clear_sqlite; clear_sqlite('github_analysis.db')"

    3. Restaurar la base de datos SQLite desde el respaldo:

        '''bash
        cd .../GITLAB-ULS-FindMyBuddy
        python -c "from database_utils import restore_sqlite; restore_sqlite('github_analysis_backup.db', 'github_analysis.db')"

En cuanto a la base de datos Neo4j, el sistema ofrece las siguiente posibilidades:

    1. Limpiar la base de datos Neo4j:

        '''bash
        cd .../GITLAB-ULS-FindMyBuddy
        python -c "from database_utils import clear_neo4j; clear_neo4j()"

    2. Restaurar la base de datos Neo4j desde el respaldo:
        
        1. Modificar la dirección del respaldo del archivo restore_neo4j.bat.
        2. Ejecutar restore_neo4j.bat.

    3. Crear respaldos de la base de datos Neo4j:

        1. Modificar las direcciones BACKUP_DIR y NEO4J_HOME del archivo backup_neo4j.bat.
        2. Ejecutar backup_neo4j.bat.

---

## ✍️ Autor:

### Carlos Rodríguez Gallardo

---

## 🤝 Apoyo:

### Walter Vinci

### Rafael Moran Bautista

### David Alejandro Villacís Proaño



