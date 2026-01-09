from pymongo import MongoClient
from flask import Flask, render_template_string, request, redirect, url_for, session, flash
import os


# ================= FLASK CONFIG =================
app = Flask(__name__)
app.secret_key = "secret_key_123"

print("🚀 Application started")

# ================= LOGIN =================
USERNAME = "admin"
PASSWORD = "1234"

# ================= MONGODB CONNECTION =================
mongo_uri = os.environ.get("MONGO_URI")


mongo_client = MongoClient(
    mongo_uri,
    serverSelectionTimeoutMS=10000,
    connectTimeoutMS=10000,
    socketTimeoutMS=10000,
    readPreference="secondaryPreferred"
)

mongo_db = mongo_client["cloud_db"]
mongo_collection = mongo_db["BACK_COVER_ASSY"]
print("✅ MongoDB Atlas Connected")

# ================= FLASK ROUTES =================
@app.route("/")
def root():
    return redirect(url_for("login"))

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == USERNAME and request.form["password"] == PASSWORD:
            session["logged_in"] = True
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid Username or Password")
    return render_template_string("""
        <h2>Login</h2>
        <form method="post">
            <input name="username" placeholder="Username" required><br>
            <input name="password" type="password" placeholder="Password" required><br>
            <button type="submit">Login</button>
        </form>
        {% with messages = get_flashed_messages() %}
          {% if messages %}
            <ul>
            {% for msg in messages %}
              <li>{{ msg }}</li>
            {% endfor %}
            </ul>
          {% endif %}
        {% endwith %}
    """)

@app.route("/dashboard")
def dashboard():
    if not session.get("logged_in"):
        return redirect(url_for("login"))

    try:
        docs = list(
            mongo_collection.find({}, {"_id":0})
            .sort("datetime",-1)
            .limit(200)
        )
    except Exception as e:
        print("❌ Mongo read error:", e)
        docs = []

    return render_template_string("""
        <h2>Dashboard</h2>
        <a href="{{ url_for('logout') }}">Logout</a>
        <table border="1">
            <tr>
                {% if docs %}
                    {% for key in docs[0].keys() %}
                        <th>{{ key }}</th>
                    {% endfor %}
                {% endif %}
            </tr>
            {% for doc in docs %}
                <tr>
                    {% for value in doc.values() %}
                        <td>{{ value }}</td>
                    {% endfor %}
                </tr>
            {% endfor %}
        </table>
    """, docs=docs)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ================= RUN =================
if __name__ == "__main__":
    print("🌐 Server running → http://127.0.0.1:5000")
    app.run(debug=False, use_reloader=False)
