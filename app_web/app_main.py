from flask import Flask, render_template, request, redirect, url_for, session, flash
import os, sqlite3, sys
from dotenv import load_dotenv
from py2neo import Graph
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from config_loader import load_config
from user_neo4j_browser import *
from models import db, User, UserLanguage

config =load_config()
app = Flask(__name__)
load_dotenv()

# Configuración Falsk
app.secret_key = os.getenv ('app_secret_key')
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{config['users_db']}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Conexión a Neo4j
neo4j_password = os.getenv('neo4j_password')
graph = Graph('bolt://localhost:7688', auth=('neo4j', neo4j_password))

with app.app_context():
    db.create_all()

# Ruta principal
@app.route('/', methods=['GET'])
def root():
    return redirect(url_for('welcome'))

# Ruta de login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login = request.form['login']
        password = request.form['password']
        user = User.query.filter_by(login=login).first()
        if user and user.check_password(password):
            session['user'] = user.login
            flash('Succes log in.', 'success')
            return redirect(url_for('profile'))
        else:
            flash('Login or password incorrect.', 'danger')
    return render_template('login.html')

# Ruta de logout
@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Session closed successfully.', 'info')
    return redirect(url_for('login'))

# Ruta para cambiar la contraseña
@app.route('/change_password', methods=['GET', 'POST'])
def change_password():
    if 'user' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        current = request.form['current_password']
        new = request.form['new_password']
        confirm = request.form['confirm_password']

        if new != confirm:
            flash('New password and confirmation do not match.', 'danger')
            return render_template('change_password.html')

        user = User.query.filter_by(login=session['user']).first()
        if user and user.check_password(current):
            user.set_password(new)
            db.session.commit()
            flash('Password successfully updated.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Incorrect current password.', 'danger')

    return render_template('change_password.html')

# Ruta del dashboard
@app.route('/dashboard', methods=['GET'])
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))

    # Obtener vista actual
    view = request.args.get('view', 'search') 

    # Cuando es GET (recarga), recuperamos y limpiamos los datos en la sesión
    users = session.pop('users', [])
    graph_file = session.pop('graph_file', None)
    relation_summary = session.pop('relation_summary', None)
    search_performed = session.pop('search_performed', False)
    no_connections_found = session.pop('no_connections_found', False)

    languages = []
    dependencies_by_language = {}
    if view == 'competences':
        if 'user' in session:
            user_login = session['user']
            user_languages = get_combined_user_languages(graph, user_login)
            all_langs, deps_by_lang = get_languages_and_dependencies_from_neo4j(graph)
            languages = user_languages
            dependencies_by_language = {lang: deps_by_lang.get(lang, []) for lang in user_languages}
        else:
            languages, dependencies_by_language = get_languages_and_dependencies_from_neo4j(graph)

    return render_template('dashboard.html', users=users, graph_file=graph_file, relation_summary=relation_summary, view=view, languages=languages, dependencies_by_language=dependencies_by_language, search_performed=search_performed, no_connections_found=no_connections_found)

# Ruta de bienvenida
@app.route('/welcome')
def welcome():
    return render_template('welcome.html')

# Ruta para el buscador entre usuarios
@app.route('/search_between_users', methods=['POST'])
def search_between_users():
    user1 = request.form['user1']
    user2 = request.form['user2']

    # Generar grafo visual
    graph_file = connections_graph_by_users(graph, user1, user2)

    # Obtener estadísticas y agrupación de nodos
    relation_data = connections_browser_by_users(graph, user1, user2)
    no_connections = not relation_data or relation_data.get('path_count', 0) == 0

    session['users'] = [] # Limpiar listado anterior
    session['graph_file'] = graph_file
    session['relation_summary'] = relation_data # Guardamos info detallada
    session['no_connections_found'] = no_connections

    view = request.form.get('current_view', 'search')
    return redirect(url_for('dashboard', view=view))

# Ruta para las conexiones de un usuario específico
@app.route('/user_connections', methods=['POST'])
def user_connections():
    user = request.form.get('user')
    view = request.form.get('current_view', 'search')
    mode = request.form.get('search_mode', 'users')  # default: general user connections
    cluster_by = request.form.get('cluster_by', 'repository')

    users = browser(graph, user, mode)
    graph_file = user_connections_graph(graph, user, mode, cluster_by)

    session['users'] = users
    session['graph_file'] = graph_file
    session['relation_summary'] = None
    session['search_performed'] = True

    return redirect(url_for('dashboard', view=view))

# Ruta para buscar usuarios por competencias
@app.route('/browser_by_competences', methods=['POST'])
def browser_by_competences():
    keyword = request.form['keyword']
    view = request.form.get('current_view', 'competences')

    users = user_browser_by_language(graph, keyword)
    graph_file = None

    if users:
        graph_file = user_graph_by_language(graph, keyword)
        print(f"[INFO] Usuarios encontrados por dependencia {keyword}: {users}")
    else:
        users = user_browser_by_dep(graph, keyword)
        if users:
            graph_file = user_graph_by_dep(graph, keyword)
            print(f"[INFO] Usuarios encontrados por lenguaje {keyword}: {users}")
        else:
            print(f"[INFO] No se encontraron usuarios para {keyword}")
    
    session['users'] = users
    session['graph_file'] = graph_file
    session['relation_summary'] = None
    session['search_performed'] = True

    return redirect(url_for('dashboard', view=view))

# Ruta para el perfil del usuario
@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user' not in session:
        return redirect(url_for('login'))

    user = session['user']
    users = []
    graph_file = None
    relation_summary = None

    all_languages, _ = get_languages_and_dependencies_from_neo4j(graph)

    if request.method == 'POST':
        action = request.form.get('action')
        language = request.form.get('language')

        if action == 'add' and language:
            exists = UserLanguage.query.filter_by(user_login=user, language=language).first()
            if not exists:
                db.session.add(UserLanguage(user_login=user, language=language))
                db.session.commit()

        elif action == 'remove' and language:
            UserLanguage.query.filter_by(user_login=user, language=language).delete()
            db.session.commit()

        else:
            mode = request.form.get('search_mode') or 'users'
            cluster_by = request.form.get('cluster_by', 'repository')
            users = browser(graph, user, mode)
            graph_file = user_connections_graph(graph, user, mode, cluster_by)

    neo4j_languages = get_user_languages(graph, user)
    user_languages = get_combined_user_languages(graph, user)
    manual_languages = sorted(set(user_languages) - set(neo4j_languages))
    used_languages = sorted(set(neo4j_languages + manual_languages))

    return render_template(
        'profile.html',
        user=user,
        users=users,
        graph_file=graph_file,
        relation_summary=relation_summary,
        user_languages=manual_languages,
        neo4j_languages=neo4j_languages,
        all_languages=all_languages,
        used_languages=used_languages
    )

# Combinar los lenguajes
def get_combined_user_languages(graph, user_login):
    detected = get_user_languages(graph, user_login)
    manual = [r.language for r in UserLanguage.query.filter_by(user_login=user_login).all()]
    return sorted(set(detected + manual))

# Cargar avatar de usuario
@app.context_processor
def inject_avatar():
    def get_avatar_url():
        if 'user' not in session:
            return None
        
        conn = sqlite3.connect(config['github_analysis_db'])
        cursor = conn.cursor()
        cursor.execute("SELECT avatar_url FROM users WHERE login = ?", (session['user'],))
        result = cursor.fetchone()
        conn.close()

        return result[0] if result and result[0] else url_for('static', filename='images/default_avatar.png')
    
    return dict(get_avatar=get_avatar_url)

if __name__ == '__main__':
    app.run(debug=True)

