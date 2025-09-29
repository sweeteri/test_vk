from flask import Flask, jsonify, render_template
import psycopg2
import os
import logging

app = Flask(__name__)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_db_connection():
    conn = psycopg2.connect(os.getenv('DATABASE_URL'))
    return conn


@app.route('/')
def index():
    return """
    <h1>Top Users by Posts Dashboard</h1>
    <p>Available endpoints:</p>
    <ul>
        <li><a href="/top">/top</a> - HTML table view</li>
        <li><a href="/top/json">/top/json</a> - JSON API</li>
    </ul>
    """


@app.route('/top')
def top_users_html():
    """HTML table view of top users"""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
            SELECT user_id, posts_cnt, calculated_at 
            FROM top_users_by_posts 
            ORDER BY posts_cnt DESC
            """)
            users = cursor.fetchall()

        html = """
        <html>
            <head>
                <title>Top Users by Posts</title>
                <style>
                    table { border-collapse: collapse; width: 100%; }
                    th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                    th { background-color: #f2f2f2; }
                    tr:nth-child(even) { background-color: #f9f9f9; }
                </style>
            </head>
            <body>
                <h1>Top Users by Number of Posts</h1>
                <table>
                    <tr>
                        <th>User ID</th>
                        <th>Posts Count</th>
                        <th>Calculated At</th>
                    </tr>
        """

        for user in users:
            html += f"""
                    <tr>
                        <td>{user[0]}</td>
                        <td>{user[1]}</td>
                        <td>{user[2]}</td>
                    </tr>
            """

        html += """
                </table>
            </body>
        </html>
        """

        return html

    except Exception as e:
        logger.error(f"Error fetching top users: {e}")
        return f"<h1>Error</h1><p>{str(e)}</p>", 500
    finally:
        conn.close()


@app.route('/top/json')
def top_users_json():
    """JSON API endpoint for top users"""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
            SELECT user_id, posts_cnt, calculated_at 
            FROM top_users_by_posts 
            ORDER BY posts_cnt DESC
            """)
            users = cursor.fetchall()

        result = [
            {
                'user_id': user[0],
                'posts_cnt': user[1],
                'calculated_at': user[2].isoformat()
            }
            for user in users
        ]

        return jsonify(result)

    except Exception as e:
        logger.error(f"Error fetching top users: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
