import sqlite3, csv, secrets, string, sys, os
from models import db, User
from flask import Flask

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config_loader import load_config

config = load_config()

# Configuración de la app Flask
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{config['users_db']}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Conectar a base de datos original
origin_conn = sqlite3.connect(config['github_analysis_db'])
cursor = origin_conn.cursor()
cursor.execute("SELECT DISTINCT login FROM users")
logins = cursor.fetchall()

# Función para generar contraseñas aleatorias
def generate_password(length=10):
    characters = string.ascii_letters + string.digits
    return ''.join(secrets.choice(characters) for _ in range(length))

# Migrar usuarios
generated_passwords = []

with app.app_context():
    db.create_all()
    new_users = 0
    skipped_users = 0

    for login_tuple in logins:
        login = login_tuple[0]

        # Verificar si ya existe el usuario
        if User.query.filter_by(login=login).first():
            skipped_users += 1
            continue

        password = generate_password()
        user = User(login=login)
        user.set_password(password)
        db.session.add(user)

        generated_passwords.append({'login': login, 'password': password})
        new_users += 1

    db.session.commit()

# Guardar CSV con contraseñas generadas
with open(config['migrated_users_csv'], 'w', newline='', encoding='utf-8') as archivo_csv:
    fieldnames = ['login', 'password']
    writer = csv.DictWriter(archivo_csv, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(generated_passwords)

print(f"[✔] Migración completada. Se añadieron {new_users} usuarios.")
print(f"[⏩] {skipped_users} usuarios ya existían y no fueron migrados.")
print("[🗂] Archivo 'migrated_users.csv' generado con logins y contraseñas.")