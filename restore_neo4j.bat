echo Deteniendo Neo4j...
start /wait neo4j stop

echo Restaurando Neo4j desde neo4j_backup
start /wait neo4j-admin load --from="C:\Users\carro\OneDrive\Escritorio\FindMyBuddy\GITLAB-ULS-FindMyBuddy\neo4j_backup\neo4jbackup" --database=neo4j --overwrite-destination=true

echo Iniciando Neo4j...
start /wait neo4j start

echo Proceso finalizado.
pause