# db_config.py
from flask_mysqldb import MySQL

def init_db(app):
    app.config['MYSQL_HOST'] = 'localhost'
    app.config['MYSQL_USER'] = 'root'  # replace if you have a different user
    app.config['MYSQL_PASSWORD'] = 'Soniya@123'  # your MySQL password
    app.config['MYSQL_DB'] = 'task_scheduler'
    mysql = MySQL(app)
    return mysql
