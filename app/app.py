"""ShopVuln : la boutique en ligne de la formation.

Cette application est volontairement vulnérable.
Elle ne doit jamais être installée sur un serveur accessible depuis Internet.
"""
import traceback
import uuid

from flask import Flask, abort, g, jsonify, make_response, redirect, render_template, request
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash

import db

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.json.ensure_ascii = False
db.create_if_missing()


def get_db():
    """Ouvre la base de données, une seule fois par requête."""
    if "conn" not in g:
        g.conn = db.connect()
    return g.conn


@app.teardown_appcontext
def close_db(_error):
    conn = g.pop("conn", None)
    if conn is not None:
        conn.close()


def current_user():
    """Retrouve l'utilisateur connecté grâce au cookie « sid »."""
    return get_db().execute(
        "SELECT users.* FROM users JOIN sessions ON sessions.user_id = users.id WHERE sessions.id = ?",
        (request.cookies.get("sid"),),
    ).fetchone()


@app.context_processor
def menu():
    """Données utilisées par le menu, sur toutes les pages."""
    user = current_user()
    return {"user": user, "role": user["role"] if user else None}


@app.errorhandler(Exception)
def show_error(error):
    if isinstance(error, HTTPException):
        return render_template("message.html", title=f"Erreur {error.code}", text=error.description), error.code
    reference = uuid.uuid4().hex[:8]
    app.logger.error("erreur %s\n%s", reference, traceback.format_exc())
    text = f"Une erreur est survenue. Référence : {reference}"
    return render_template("message.html", title="Erreur 500", text=text), 500


@app.after_request
def security_headers(response):
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; object-src 'none'; base-uri 'none'; "
        "form-action 'self'; frame-ancestors 'none'")
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"
    return response


# --- La boutique ---------------------------------------------------------

@app.get("/")
def home():
    products = get_db().execute("SELECT * FROM products").fetchall()
    return render_template("accueil.html", products=products)


@app.get("/search")
def search():
    q = request.args.get("q", "")
    sql = "SELECT * FROM products WHERE name LIKE ?"
    products = get_db().execute(sql, (f"%{q}%",)).fetchall()
    return render_template("recherche.html", q=q, products=products)


@app.get("/product/<int:product_id>")
def product(product_id):
    row = get_db().execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if row is None:
        abort(404, "Ce produit n'existe pas.")
    reviews = get_db().execute("SELECT * FROM reviews WHERE product_id = ?", (product_id,)).fetchall()
    return render_template("produit.html", product=row, reviews=reviews)


@app.post("/product/<int:product_id>/review")
def add_review(product_id):
    get_db().execute(
        "INSERT INTO reviews(product_id, author, comment) VALUES (?, ?, ?)",
        (product_id, request.form["author"], request.form["comment"]),
    )
    get_db().commit()
    return redirect(f"/product/{product_id}")


# --- La connexion --------------------------------------------------------

@app.get("/login")
def login_page():
    return render_template("connexion.html")


@app.post("/login")
def login():
    username = request.form["username"]
    password = request.form["password"]
    sql = "SELECT * FROM users WHERE username = ?"
    user = get_db().execute(sql, (username,)).fetchone()
    if user is None or not check_password_hash(user["password_hash"], password):
        return render_template("connexion.html", error="Identifiant ou mot de passe incorrect."), 401

    cursor = get_db().execute("INSERT INTO sessions(user_id) VALUES (?)", (user["id"],))
    get_db().commit()
    response = make_response(redirect("/profile"))
    response.set_cookie("sid", str(cursor.lastrowid), httponly=True, samesite="Lax")
    return response


@app.get("/logout")
def logout():
    response = make_response(redirect("/"))
    response.delete_cookie("sid")
    response.delete_cookie("role")
    return response


# --- L'espace client -----------------------------------------------------

@app.get("/profile")
def profile():
    user = current_user()
    if user is None:
        return redirect("/login")
    orders = get_db().execute(
        "SELECT orders.*, products.name FROM orders JOIN products ON products.id = orders.product_id "
        "WHERE user_id = ?", (user["id"],)
    ).fetchall()
    return render_template("compte.html", orders=orders)


@app.post("/profile/email")
def change_email():
    user = current_user()
    if user is None:
        return redirect("/login")
    get_db().execute("UPDATE users SET email = ? WHERE id = ?", (request.form["email"], user["id"]))
    get_db().commit()
    return redirect("/profile")


@app.get("/orders/<int:order_id>")
def order(order_id):
    user = current_user()
    if user is None:
        return redirect("/login")
    row = get_db().execute(
        "SELECT orders.*, products.name, products.price, users.username FROM orders "
        "JOIN products ON products.id = orders.product_id JOIN users ON users.id = orders.user_id "
        "WHERE orders.id = ? AND orders.user_id = ?", (order_id, user["id"])
    ).fetchone()
    if row is None:
        abort(404, "Cette commande n'existe pas.")
    return render_template("commande.html", order=row)


@app.get("/admin")
def admin():
    user = current_user()
    if user is None or user["role"] != "admin":
        abort(403, "Cette page est réservée à l'administrateur.")
    users = get_db().execute("SELECT * FROM users").fetchall()
    return render_template("admin.html", users=users)


# --- L'API ---------------------------------------------------------------

@app.get("/api/products")
def api_products():
    rows = get_db().execute("SELECT * FROM products").fetchall()
    return jsonify([dict(row) for row in rows])


@app.get("/api/orders/<int:order_id>")
def api_order(order_id):
    user = current_user()
    if user is None:
        return jsonify(error="Vous devez être connecté."), 401
    row = get_db().execute(
        "SELECT * FROM orders WHERE id = ? AND user_id = ?", (order_id, user["id"])
    ).fetchone()
    if row is None:
        return jsonify(error="Cette commande n'existe pas."), 404
    return jsonify(dict(row))


@app.get("/api/users/<int:user_id>")
def api_user(user_id):
    user = current_user()
    if user is None:
        return jsonify(error="Vous devez être connecté."), 401
    if user_id != user["id"]:
        return jsonify(error="Cet utilisateur n'existe pas."), 404
    return jsonify(id=user["id"], username=user["username"], email=user["email"])
