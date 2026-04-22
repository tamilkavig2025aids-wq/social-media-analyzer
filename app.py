from flask import Flask, render_template, request, jsonify
import sqlite3
import pandas as pd

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            app_name TEXT,
            usage_time INTEGER,
            date TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/add_usage', methods=['POST'])
def add_usage():
    data = request.json
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("INSERT INTO usage (app_name, usage_time, date) VALUES (?, ?, ?)",
              (data['app_name'], data['usage_time'], data['date']))
    conn.commit()
    conn.close()
    return jsonify({"message": "Saved"})

@app.route('/get_data')
def get_data():
    conn = sqlite3.connect('database.db')
    df = pd.read_sql_query("SELECT * FROM usage", conn)
    return df.to_json(orient='records')

@app.route('/clear', methods=['POST'])
def clear():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("DELETE FROM usage")
    conn.commit()
    conn.close()
    return jsonify({"message": "Cleared"})

@app.route('/analyze')
def analyze():
    conn = sqlite3.connect('database.db')
    df = pd.read_sql_query("SELECT * FROM usage", conn)

    if df.empty:
        return jsonify({"message": "No data"})

    total = df['usage_time'].sum()
    apps = df.groupby('app_name')['usage_time'].sum().to_dict()

    level = "Normal"
    if total > 300:
        level = "High Addiction"
    elif total > 180:
        level = "Moderate"

    suggestions = []
    if total > 300:
        suggestions.append("Reduce screen time")
    if len(apps) > 5:
        suggestions.append("Limit apps")

    schedule = []
    for app, time in apps.items():
        if time > 120:
            schedule.append(f"{app}: reduce to 60 mins/day")
        elif time > 60:
            schedule.append(f"{app}: limit to 45 mins/day")
        elif time > 30:
            schedule.append(f"{app}: limit to 30 mins/day")
        else:
            schedule.append(f"{app}: usage is fine")

    return jsonify({
        "total": int(total),
        "level": level,
        "apps": apps,
        "suggestions": suggestions,
        "schedule": schedule
    })

if __name__ == '__main__':
    app.run(debug=True)