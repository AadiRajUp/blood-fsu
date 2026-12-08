import csv
import hmac
import io
import os
import sqlite3
from functools import wraps

from flask import Blueprint, Response, jsonify, render_template, request, session, redirect, url_for


def connectDB():
    conn = sqlite3.connect('app.db')
    if conn:
        return conn
    else:
        return -1


tables_bp = Blueprint('tables', __name__)


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if session.get("admin_authenticated") is not True:
            if request.endpoint == "tables.execute_sql":
                return jsonify({"error": "Authentication required"}), 401
            return redirect(url_for("tables.admin_login"))
        return view(*args, **kwargs)

    return wrapped


@tables_bp.route('/tables/login', methods=['GET', 'POST'])
def admin_login():
    username = os.getenv("ADMIN_USERNAME")
    password = os.getenv("ADMIN_PASSWORD")
    if not username or not password:
        return (
            render_template(
                "admin-login.html",
                error="Admin login is unavailable. Configure ADMIN_USERNAME and ADMIN_PASSWORD.",
            ),
            503,
        )

    if request.method == 'POST':
        submitted_username = request.form.get("username", "")
        submitted_password = request.form.get("password", "")
        if hmac.compare_digest(submitted_username, username) and hmac.compare_digest(
            submitted_password, password
        ):
            session["admin_authenticated"] = True
            return redirect(url_for("tables.show_tables"))
        return render_template("admin-login.html", error="Invalid name or password."), 401

    return render_template("admin-login.html")


@tables_bp.route('/tables/logout', methods=['POST'])
def admin_logout():
    session.pop("admin_authenticated", None)
    return redirect(url_for("tables.admin_login"))


@tables_bp.route('/tables')
@admin_required
def show_tables():
    conn = connectDB()
    cur = conn.cursor()
    
    # Get all table names
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    table_names = [row[0] for row in cur.fetchall()]
    
    # Get data from each table
    tables_data = {}
    for table_name in table_names:
        cur.execute(f"SELECT * FROM {table_name}")
        columns = [description[0] for description in cur.description]
        rows = cur.fetchall()
        tables_data[table_name] = {
            'columns': columns,
            'rows': rows
        }
    
    conn.close()
    
    return render_template('tables.html', tables_data=tables_data)


@tables_bp.route('/tables/export/donors.csv')
@admin_required
def export_donors_csv():
    conn = connectDB()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM donors")
        columns = [description[0] for description in cur.description]
        rows = cur.fetchall()
    finally:
        conn.close()

    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(columns)
    for row in rows:
        csv_row = []
        for value in row:
            if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
                value = "'" + value
            csv_row.append(value)
        writer.writerow(csv_row)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=donors.csv"},
    )


@tables_bp.route('/setu/execute_sql', methods=['POST'])
@admin_required
def execute_sql():

    sql_query = request.json.get('query', '').strip()
    
    if not sql_query:
        return jsonify({'error': 'No query provided'})
    
    conn = connectDB()
    cur = conn.cursor()
    
    try:
        cur.execute(sql_query)
        
        # Check if it's a SELECT query
        if sql_query.upper().startswith('SELECT'):
            columns = [description[0] for description in cur.description] if cur.description else []
            rows = cur.fetchall()
            conn.close()
            return jsonify({
                'success': True,
                'columns': columns,
                'rows': rows,
                'row_count': len(rows)
            })
        else:
            # For INSERT, UPDATE, DELETE, etc.
            conn.commit()
            affected = cur.rowcount
            conn.close()
            return jsonify({
                'success': True,
                'message': f'Query executed successfully. {affected} row(s) affected.',
                'affected_rows': affected
            })
    except Exception as e:
        conn.close()
        return jsonify({
            'success': False,
            'error': str(e)
        })
