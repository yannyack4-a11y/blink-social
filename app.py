import os
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
from flask_sqlalchemy import SQLAlchemy

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-secret-before-deploying")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "blink_social.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = UPLOAD_DIR
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024
db = SQLAlchemy(app)

ALLOWED = {"mp4", "webm", "mov", "jpg", "jpeg", "png", "webp"}

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(30), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    bio = db.Column(db.String(180), default="")
    joined = db.Column(db.DateTime, default=datetime.utcnow)

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    caption = db.Column(db.String(300), default="")
    created = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship("User", backref="posts")
    likes = db.relationship("Like", backref="post", cascade="all, delete-orphan")
    comments = db.relationship("Comment", backref="post", cascade="all, delete-orphan")
    @property
    def is_video(self):
        return self.filename.rsplit(".", 1)[-1].lower() in {"mp4", "webm", "mov"}

class Like(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey("post.id"), nullable=False)
    __table_args__ = (db.UniqueConstraint("user_id", "post_id"),)

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey("post.id"), nullable=False)
    body = db.Column(db.String(300), nullable=False)
    created = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship("User")

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Inicia sessão para continuar.", "info")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapped

@app.context_processor
def inject_user():
    user = db.session.get(User, session.get("user_id")) if session.get("user_id") else None
    return {"current_user": user}

@app.route("/")
def index():
    posts = Post.query.order_by(Post.created.desc()).all()
    liked_ids = set()
    if session.get("user_id"):
        liked_ids = {x.post_id for x in Like.query.filter_by(user_id=session["user_id"]).all()}
    return render_template("index.html", posts=posts, liked_ids=liked_ids)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        if len(username) < 3 or len(username) > 30 or not username.replace("_", "").isalnum():
            flash("O utilizador deve ter 3–30 caracteres: letras, números ou _.", "error")
        elif len(password) < 8:
            flash("A palavra-passe deve ter pelo menos 8 caracteres.", "error")
        elif User.query.filter_by(username=username).first():
            flash("Esse nome de utilizador já existe.", "error")
        else:
            user = User(username=username, password_hash=generate_password_hash(password))
            db.session.add(user); db.session.commit()
            session["user_id"] = user.id
            return redirect(url_for("index"))
    return render_template("auth.html", mode="register")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=request.form.get("username", "").strip().lower()).first()
        if user and check_password_hash(user.password_hash, request.form.get("password", "")):
            session.clear(); session["user_id"] = user.id
            return redirect(url_for("index"))
        flash("Dados de acesso incorretos.", "error")
    return render_template("auth.html", mode="login")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    if request.method == "POST":
        file = request.files.get("media")
        caption = request.form.get("caption", "").strip()[:300]
        if not file or not file.filename:
            flash("Escolhe um vídeo ou imagem.", "error")
        else:
            safe = secure_filename(file.filename)
            ext = safe.rsplit(".", 1)[-1].lower() if "." in safe else ""
            if ext not in ALLOWED:
                flash("Formato não permitido. Usa MP4, WEBM, MOV, JPG, PNG ou WEBP.", "error")
            else:
                name = f"{session['user_id']}_{int(datetime.utcnow().timestamp())}_{safe}"
                file.save(os.path.join(UPLOAD_DIR, name))
                db.session.add(Post(user_id=session["user_id"], filename=name, caption=caption))
                db.session.commit()
                flash("Publicação adicionada!", "success")
                return redirect(url_for("index"))
    return render_template("upload.html")

@app.route("/media/<path:filename>")
def media(filename):
    return send_from_directory(UPLOAD_DIR, filename)

@app.route("/like/<int:post_id>", methods=["POST"])
@login_required
def like(post_id):
    post = db.session.get(Post, post_id)
    if not post: return ("Not found", 404)
    existing = Like.query.filter_by(user_id=session["user_id"], post_id=post_id).first()
    if existing: db.session.delete(existing)
    else: db.session.add(Like(user_id=session["user_id"], post_id=post_id))
    db.session.commit()
    return redirect(request.referrer or url_for("index"))

@app.route("/comment/<int:post_id>", methods=["POST"])
@login_required
def comment(post_id):
    body = request.form.get("body", "").strip()
    if not db.session.get(Post, post_id): return ("Not found", 404)
    if body:
        db.session.add(Comment(user_id=session["user_id"], post_id=post_id, body=body[:300]))
        db.session.commit()
    return redirect(request.referrer or url_for("index"))

@app.route("/profile/<username>")
def profile(username):
    user = User.query.filter_by(username=username.lower()).first_or_404()
    posts = Post.query.filter_by(user_id=user.id).order_by(Post.created.desc()).all()
    return render_template("profile.html", profile_user=user, posts=posts)

@app.errorhandler(RequestEntityTooLarge)
def too_large(_):
    flash("O ficheiro ultrapassa o limite de 100 MB.", "error")
    return redirect(url_for("upload"))

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
