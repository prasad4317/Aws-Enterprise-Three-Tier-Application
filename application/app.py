
import os
import socket
from flask import Flask, render_template_string
import mysql.connector

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>AWS Enterprise Three-Tier Application</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f4f5f9;
            padding: 40px;
        }
        .container {
            background: white;
            padding: 25px;
            border-radius: 10px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        th, td {
            padding: 12px;
            border: 1px solid #ddd;
            text-align: left;
        }
        th {
            background: #263d5d;
            color: white;
        }
    </style>
</head>
<body>
<div class="container">
    <h1>AWS Enterprise Three-Tier Application</h1>
    <h3>Application Server: {{ hostname }}</h3>
    <h3>Database Connection: {{ db_status }}</h3>

    {% if records %}
    <table>
        <tr>
            <th>ID</th>
            <th>Server Name</th>
            <th>Project Name</th>
            <th>Status</th>
        </tr>
        {% for record in records %}
        <tr>
            <td>{{ record.id }}</td>
            <td>{{ record.server_name }}</td>
            <td>{{ record.project_name }}</td>
            <td>{{ record.status }}</td>
        </tr>
        {% endfor %}
    </table>
    {% endif %}
</div>
</body>
</html>
"""

@app.route("/")
def home():
    hostname = socket.gethostname()
    records = []
    db_status = "Failed"

    try:
        connection = mysql.connector.connect(
            host=os.environ["DB_HOST"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            database=os.environ["DB_NAME"],
            port=int(os.environ.get("DB_PORT", "3306")),
            connection_timeout=5
        )

        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, server_name, project_name, status FROM project_info"
        )
        records = cursor.fetchall()
        db_status = "Successful"

        cursor.close()
        connection.close()

    except mysql.connector.Error:
        db_status = "Failed"

    except (KeyError, ValueError):
        db_status = "Configuration Error"

    return render_template_string(
        HTML_TEMPLATE,
        hostname=hostname,
        db_status=db_status,
        records=records
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
