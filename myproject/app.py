import sqlite3
from flask import (Flask, render_template, url_for,
                   g, redirect, request, flash)
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user

DATABASE =('databases/users.db')
app = Flask(__name__)
app.secret_key = 'my_secret_key'

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
    return db

class User(UserMixin):
    def __init__(self, id_, username, email, password):
        self.id = id_
        self.username = username
        self.email = email
        self.password = password

@login_manager.user_loader
def load_user(user_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id=?", (user_id))
    user = cur.fetchone()
    conn.close()
    if user:
        return User(user[0], user[1], user[2], user[3])
    return None

@app.route("/")
def index():
    return render_template('index.html')

@app.route("/registration", methods=['GET','POST'])
def registration():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm = request.form['confirm-password']

        if not username or not email or not password:
            flash('Please fill in all the fields', 'error')
            return redirect('/registration')

        conn = get_db()

        cur = conn.execute('SELECT id FROM users WHERE email = ?', (email,))
        if cur.fetchone():
            flash('A user with this email already exists.', 'error')
            return redirect('/registration')

        if password != confirm:
            flash('Passwords are not the same!', 'error')
            return redirect('/registration')

        hashed_password = generate_password_hash(password)

        conn.execute('INSERT INTO users (username, email, password) VALUES (?,?,?)',
    (username, email, hashed_password))
        conn.commit()
        conn.close()
        flash('Registration was succesful!', 'succes')
        return redirect('/registration')
    return render_template('registration.html')

@app.route("/login", methods=["POST", "GET"])
def login():
    if request.method == 'POST':
        email = request.form.get("email")
        password = request.form.get("password")

        conn = get_db()
        cur = conn.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = cur.fetchone()
        conn.close()
        if user and check_password_hash(user[3], password):
            user_obj = User(user[0], user[1], user[2], user[3])
            login_user(user_obj)
            return redirect(url_for("index"))
        else:
            flash("Wrong password or Email!", "danger")

    return render_template("login.html")

if __name__ == "__main__":
    app.run(debug=True)