import sqlite3
import db
from flask import Flask, jsonify, render_template, request, redirect, flash
from utils.jinja_filters import get_date_diff, get_natural_date, format_hour


app = Flask(__name__)
app.secret_key = "dev-key"

app.jinja_env.filters["get_date_diff"] = get_date_diff
app.jinja_env.filters["get_natural_date"] = get_natural_date
app.jinja_env.filters["format_hour"] = format_hour

db.create_table()


@app.route("/", endpoint="home")
def render_index():
    return render_template("index.html")

@app.route("/history", endpoint="history", methods=["GET"])
def render_history():
    sessions_per_page = 8
    number_of_pages = (db.get_number_of_sessions() + (sessions_per_page - 1)) // sessions_per_page

    page_query = request.values.get("page")
    try:
        page = int(page_query)
        if page <= 0:
            page = 1
        elif page > number_of_pages:
            page = number_of_pages
    except:
        page = 1

    offset = (page - 1) * sessions_per_page

    sessions = db.get_latest_sessions(offset, sessions_per_page)
    searched_date = request.values.get("date")
    print("passing" + str(sessions))
    return render_template("history.html", sessions=sessions, current_page=page, number_of_pages=number_of_pages)

@app.route("/settings", endpoint="settings", methods=["GET"])
def render_settings():
    return render_template("settings.html")

@app.route("/sessions", methods=["GET"])
def get_sessions():
    sessions = db.get_sessions()
    return jsonify(sessions)

@app.route("/sessions/search", methods=["GET"])
def search_sessions():
    date = request.args.get("search-date-input")
    sessions = db.get_sessions(date)
    return jsonify(sessions)

@app.route("/sessions", methods=["POST"])
def create_session():
    session = request.get_json()
    db.add_session(session)
    return "Success", 204

@app.route("/sessions", methods=["DELETE"])
def delete_all_sessions():
    db.delete_sessions()
    return "Success", 204

@app.route("/settings", methods=["POST"])
def on_settings_updated():
    return redirect("/")    

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
