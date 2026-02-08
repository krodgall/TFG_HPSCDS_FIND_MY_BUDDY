@echo off
set BACKUP_DIR=C:\Users\carro\OneDrive\Escritorio\FindMyBuddy\GITLAB-ULS-FindMyBuddy\neo4j_backup
set NEO4J_HOME=C:\Users\carro\.Neo4j-community

echo Cerrando cualquier instancia de Neo4j...
taskkill /f /im java.exe >nul 2>&1

echo Creando respaldo...
cd /d "%BACKUP_DIR%"

:: Si existe un respaldo antiguo, lo elimina
if exist neo4j.dump del /q neo4j.dump

:: Ejecuta el respaldo
"%NEO4J_HOME%\bin\neo4j-admin.bat" database dump neo4j --to-path="%BACKUP_DIR%"

echo Iniciando Neo4j en nueva ventana...
start "Neo4j Console" cmd /k "%NEO4J_HOME%\bin\neo4j.bat console"

echo Esperando 10 segundos para asegurar que Neo4j se inicie correctamente...
timeout /t 10 /nobreak >nul

cd /d "C:\Users\carro\OneDrive\Escritorio\FindMyBuddy\GITLAB-ULS-FindMyBuddy"
call python "%CD%\repos_users_analysis_main.py"

cd /d "C:\Users\carro\OneDrive\Escritorio\FindMyBuddy\GITLAB-ULS-FindMyBuddy\commits_analyze"
call python "%CD%\main_analyze_commits.py"

start "" "http://localhost:7474"

echo Proceso completado.
pause