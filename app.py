import os, time
from flask import Flask, jsonify, request
import psycopg2

app = Flask(__name__)

def get_conn():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        dbname=os.getenv("DB_NAME", "chaistall"),
        user=os.getenv("DB_USER", "chai"),
        password=os.getenv("DB_PASSWORD", "chaipass"),
    )

def init_db():
    for _ in range(15):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS menu (id SERIAL PRIMARY KEY, name TEXT NOT NULL, price NUMERIC(6,2) NOT NULL)")
            conn.commit()
            cur.close()
            conn.close()
            return
        except Exception:
            time.sleep(2)

@app.route("/")
def home():
    return jsonify(message="Welcome to Chai Stall")

@app.route("/menu", methods=["GET"])
def list_menu():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, name, price FROM menu ORDER BY id")
    rows = [{"id": r[0], "name": r[1], "price": float(r[2])} for r in cur.fetchall()]
    cur.close()
    conn.close()
    return jsonify(rows)

@app.route("/menu", methods=["POST"])
def add_menu_item():
    data = request.get_json()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO menu (name, price) VALUES (%s, %s) RETURNING id", (data["name"], data["price"]))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return jsonify(id=new_id, name=data["name"], price=data["price"]), 201

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
