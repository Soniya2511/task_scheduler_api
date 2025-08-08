from flask import Flask, request, jsonify, render_template, redirect, url_for
from flask_mysqldb import MySQL
from flasgger import Swagger, swag_from
import heapq

app = Flask(__name__)
Swagger(app)

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'Soniya@123'
app.config['MYSQL_DB'] = 'task_scheduler'

mysql = MySQL(app)

# Priority queue (max heap)
task_queue = []

# ---------- UI ROUTES ----------

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/add', methods=['GET', 'POST'])
def add_task_form():
    if request.method == 'POST':
        task = request.form['task']
        priority = int(request.form['priority'])

        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO tasks (task, priority, status) VALUES (%s, %s, %s)", (task, priority, 'pending'))
        mysql.connection.commit()
        task_id = cur.lastrowid
        cur.close()

        heapq.heappush(task_queue, (-priority, task_id))
        return redirect(url_for('view_pending_tasks'))

    return render_template('add_task.html')


@app.route('/tasks')
def view_pending_tasks():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM tasks WHERE status = 'pending'")
    tasks = cur.fetchall()
    cur.close()
    return render_template('tasks.html', tasks=tasks)


@app.route('/next')
def view_next_task():
    global task_queue

    # If heap is empty, rebuild from DB
    if not task_queue:
        cur = mysql.connection.cursor()
        cur.execute("SELECT id, priority FROM tasks WHERE status = 'pending'")
        tasks = cur.fetchall()
        for task in tasks:
            heapq.heappush(task_queue, (-task[1], task[0]))
        cur.close()

    while task_queue:
        _, task_id = heapq.heappop(task_queue)

        cur = mysql.connection.cursor()
        cur.execute("SELECT task, priority FROM tasks WHERE id = %s AND status = 'pending'", (task_id,))
        result = cur.fetchone()

        if result:
            task, priority = result
            cur.execute("UPDATE tasks SET status = 'completed' WHERE id = %s", (task_id,))
            mysql.connection.commit()
            cur.close()
            return render_template('next_task.html', task={
                'task': task,
                'priority': priority,
                'status': 'completed'
            })

        cur.close()

    return render_template('next_task.html', task=None)

# ---------- API ROUTES ----------

@app.route('/api')
def api_info():
    return jsonify({"message": "🎯 Task Scheduler API is running!"})


@app.route('/create_task', methods=['POST'])
@swag_from({
    'tags': ['Tasks'],
    'parameters': [
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'properties': {
                    'task': {'type': 'string'},
                    'priority': {'type': 'integer'}
                },
                'required': ['task', 'priority']
            }
        }
    ],
    'responses': {
        200: {
            'description': 'Task created successfully'
        },
        400: {
            'description': 'Invalid input'
        }
    }
})
def create_task():
    data = request.get_json()
    if not data or 'task' not in data or 'priority' not in data:
        return jsonify({'error': 'Invalid input'}), 400

    task = data['task']
    priority = data['priority']

    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO tasks (task, priority, status) VALUES (%s, %s, %s)", (task, priority, 'pending'))
    mysql.connection.commit()
    task_id = cur.lastrowid
    cur.close()

    heapq.heappush(task_queue, (-priority, task_id))
    return jsonify({'message': 'Task created successfully', 'task_id': task_id})


@app.route('/get_next_task', methods=['GET'])
@swag_from({
    'tags': ['Tasks'],
    'responses': {
        200: {
            'description': 'Next task retrieved successfully'
        },
        404: {
            'description': 'No pending tasks'
        }
    }
})
def get_next_task():
    global task_queue

    if not task_queue:
        cur = mysql.connection.cursor()
        cur.execute("SELECT id, priority FROM tasks WHERE status = 'pending'")
        tasks = cur.fetchall()
        for task in tasks:
            heapq.heappush(task_queue, (-task[1], task[0]))
        cur.close()

    while task_queue:
        _, task_id = heapq.heappop(task_queue)

        cur = mysql.connection.cursor()
        cur.execute("SELECT task, priority FROM tasks WHERE id = %s AND status = 'pending'", (task_id,))
        result = cur.fetchone()

        if result:
            task, priority = result
            cur.execute("UPDATE tasks SET status = 'completed' WHERE id = %s", (task_id,))
            mysql.connection.commit()
            cur.close()
            return jsonify({'task_id': task_id, 'task': task, 'priority': priority})

        cur.close()

    return jsonify({'message': 'No pending tasks'}), 404


@app.route('/pending_tasks', methods=['GET'])
@swag_from({
    'tags': ['Tasks'],
    'responses': {
        200: {
            'description': 'List of pending tasks'
        }
    }
})
def get_pending_tasks():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM tasks WHERE status = 'pending'")
    tasks = cur.fetchall()
    cur.close()

    results = [{
        'id': task[0],
        'task': task[1],
        'priority': task[2],
        'status': task[3]
    } for task in tasks]

    return jsonify(results)

# ---------- MAIN ----------

if __name__ == '__main__':
    app.run(debug=True)
