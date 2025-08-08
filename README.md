📘 API Documentation — Scalable Task Scheduler API
🔗 Base URL
arduino
Copy
Edit
http://localhost:5000/
📌 Endpoints
1. Add a Task
URL: /add_task

Method: POST

Request JSON:

json
Copy
Edit
{
  "title": "Submit Resume",
  "description": "Send updated resume to recruiter",
  "priority": 2,
  "due_date": "2025-08-05 18:00:00"
}
Response:

json
Copy
Edit
{
  "message": "Task added successfully",
  "task_id": 1
}
2. Get All Tasks (by priority)
URL: /get_tasks

Method: GET

Response:

json
Copy
Edit
[
  {
    "id": 1,
    "title": "Submit Resume",
    "description": "Send updated resume to recruiter",
    "priority": 2,
    "due_date": "2025-08-05 18:00:00"
  },
  ...
]
3. Update Task
URL: /update_task/<int:task_id>

Method: PUT

Request JSON:

json
Copy
Edit
{
  "title": "Updated Task Title",
  "priority": 1
}
Response:

json
Copy
Edit
{
  "message": "Task updated successfully"
}
4. Delete Task
URL: /delete_task/<int:task_id>

Method: DELETE

Response:

json
Copy
Edit
{
  "message": "Task deleted successfully"
}
5. Get Highest Priority Task
URL: /highest_priority

Method: GET

Response:

json
Copy
Edit
{
  "id": 2,
  "title": "Urgent Interview",
  "priority": 1
}
💡 Notes:
Lower priority number = Higher importance (1 > 2)

All dates use YYYY-MM-DD HH:MM:SS format

Task ID is auto-generated

🛠 Tech Stack:
Flask (Backend)

MySQL (Database)

Postman (Testing)

HTML/CSS (UI)