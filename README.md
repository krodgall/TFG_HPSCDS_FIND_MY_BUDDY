# 👥 FINDMYBUDDY 👥

Intelligent Search Tool for Knowledge Transfer in Corporate Environments

---

## 🚀 Description

**FINDMYBUDDY** accesses the GitHub API to extract relevant information from repositories that is stored in a database. From this information, processing is performed to identify non-trivial relationships between users. Finally, through a graphical interface, the user can perform specific queries on a graph database to identify relationships of interest that would otherwise go unnoticed.

---

## 🧩 Key Features

- 🕵️‍♂️ Search for connections between developers through commits, companies, repositories, dependencies, languages and themes.
- 🧠 Competency-based exploration (dependencies and languages).
- Interactive graph visualisation (PyVis and Neo4j).
- ⚙️ Modular backend integrating data extraction from GitHub and storage in SQLite + Neo4j.
- 📁 Profile management with custom language selection to filter skills.
- 🧼 Database cleaning and backup tools.

---

## 🛠️ System requirements

### 🗃️ SQLite

**SQLite** is used as a local relational database to store information extracted from GitHub (users, repositories, commits, etc.).

- Most modern operating systems already include sqlite3. You can check it with:

    '''bash

    sqlite3 --version

- If you need to install it on Ubuntu/Debian:

    '''bash

    sudo apt install sqlite3

- On macOS:

    '''bash

    brew install sqlite

- On Windows: 

    You can use the official binary from (sqlite.org/download.html)

### 🌐 Neo4j

**Neo4j** is used as a graph database to model complex relationships between users, repositories, dependencies and other elements.

- You can use:

    **Neo4j Desktop** (https://neo4j.com/download/) to explore and visualise data manually.

    **Neo4j Community Edition** (https://neo4j.com/download-center/#community) if you want to use backup scripts, command line or automation.

- Expected default credentials:

    Host: localhost

    Bolt port: 7688 (⚠️ this port is hardcoded in the project)

    User: neo4j

    Password: defined in .env as neo4j_password

---

## ⚙️ Installation and configuration

### 1. Clone the repository

'''bash

git clone https://github.com/tu-org/findmybuddy.git

cd findmybuddy

### 2. Install the dependencies

pip install -r requirements.txt

### 3. Environment variables

Create an .env file in the root of the project:

github_token=TU_TOKEN_GITHUB

neo4j_password=TU_PASSWORD_NEO4J

app_secret_key=A_SECRET_KEY

---

## 🧪 First run of the system

Once installed, the SQLite database already contains information about the repositories found in the repos_analysed.txt file, however this information is not found inside the Neo4J database. Therefore, for the first run, proceed as follows:

    1. Initialise neo4j and keep the console open:
        There is a .bat file to initialise neo4j. However, the name of the directory where Neo4j-community\bin is hosted must be changed.
    2. Execute the script repos_users_data_to_neo4j.py.
    3. Wait for the migration to complete.
    4. Run the main_analyze_commits.py script.
    5. Run the app_main.py script from the Terminal as ADMINISTRATOR and keep open:
    
        ''' bash
        cd app_web
        python app_main.py

    6. You can now access the website: (http://localhost:5000)
        
        Login: trivialfis
        Password: admin2

---

## 🏃 Running the System

    1. Initialise neo4j and keep the console open.
    2. Run the app_main.py script from the Terminal as ADMINISTRATOR and keep open:
    
        ''' bash
        cd app_web
        python app_main.py

    3. You will now be able to access the web page: (http://localhost:5000)

---

## 📖 System Usage

### To scan new repositories:

First of all, make sure that the repository to be analysed is not too heavy. 

    1. Enter the repository(s) you want to scan in a column in repos.txt as follows: owner/repository.
    2. Modify the BACKUP_DIR and NEO4J_HOME directories of analysis_main.bat and execute the file.
    4. After the process is finished, run migrate_user.py.
    5. Once finished, it is recommended to cut the information from repos.txt and include it in repos_analized.txt.

### User management:

The users registered in the web application are those that have been analysed. The system creates a random password for each user and stores it in migrated_users.csv. This password can be given to each user and then the user can change it.

### Database management:

The system offers the following possibilities to manage the SQLite database:

    1. Create a backup of the SQLite database:

        '''bash
        cd .../GITLAB-ULS-FindMyBuddy
        python -c "from database_utils import backup_sqlite; backup_sqlite ('github_analysis.db', 'github_analysis_backup.db')"
        

    2. Remove all information from the SQLite database:

        '''bash
        cd .../GITLAB-ULS-FindMyBuddy
        python -c "from database_utils import clear_sqlite; clear_sqlite('github_analysis.db')"

    3. Restore the SQLite database from the backup:

        '''bash
        cd .../GITLAB-ULS-FindMyBuddy
        python -c "from database_utils import restore_sqlite; restore_sqlite('github_analysis_backup.db', 'github_analysis.db')"

As for the Neo4j database, the system offers the following possibilities:

    1. Clean the Neo4j database:

        '''bash
        cd .../GITLAB-ULS-FindMyBuddy
        python -c "from database_utils import clear_neo4j; clear_neo4j()"

    2. Restore the Neo4j database from backup:
        
        1. Modify the backup address of the restore_neo4j.bat file.
        2. Execute restore_neo4j.bat.

    3. Create backups of the Neo4j database:

        1. Modify the address BACKUP_DIR and NEO4J_HOME of the backup_neo4j.bat file.
        2. Execute backup_neo4j.bat.

---

## ✍️ Author:

### Carlos Rodríguez Gallardo

---

## 🤝 Support:

### Walter Vinci

### Rafael Moran Bautista

### David Alejandro Villacís Proaño