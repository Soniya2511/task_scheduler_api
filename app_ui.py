from flask import Flask, render_template, request, redirect, url_for, flash
import requests

app = Flask(__name__)
app.secret_key = 'task-ui-key'  # Needed for flash messages

API_BASE = 'http://localhost:5000'  # Change this if your API is hosted elsewhere

# Home Page
@app.route('/')
def index():
    return render_template('index.html')


# Add Task Page
@app.route('/add_task', methods=['GET', 'POST'])
def add_task():
    if request.method == 'POST':
        task = request.form['task']
        priority = request.form['priority']

        if not task or not priority:
            flash("All fields are required.", "danger")
            return redirect(url_for('add_task'))

        payload = {"task": task, "priority": int(priority)}
        response = requests.post(f"{API_BASE}/create_task", json=payload)

        if response.status_code == 200:
            flash("Task added successfully!", "success")
            return redirect(url_for('add_task'))
        else:
            flash("Error adding task. Try again.", "danger")
    return render_template('add_task.html')


# View All Pending Tasks
@app.route('/tasks')
def view_tasks():
    response = requests.get(f"{API_BASE}/pending_tasks")
    if response.status_code == 200:
        tasks = response.json()
    else:
        tasks = []
    return render_template('tasks.html', tasks=tasks)


# Get Next Highest Priority Task
@app.route('/next_task')
def next_task():
    response = requests.get(f"{API_BASE}/get_next_task")
    if response.status_code == 200:
        task = response.json()
    else:
        task = None
    return render_template('next_task.html', task=task)


if __name__ == '__main__':
    app.run(port=5500, debug=True)  # Port 5500 to avoid clash with main API
