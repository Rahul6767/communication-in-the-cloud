from flask import Flask, jsonify, request, abort
import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash

app = Flask(__name__)

# Database configurations
mysql_config = {
    'user': 'root',
    'password': 'Hello@67',
    'host': 'localhost',
    'database': 'MyDB'
}

# Default route
@app.route('/')
def home():
    return "Hola, You are in!"

# PUT method/ Insert data route
@app.route('/add', methods=['PUT'])
def add_user():
    try:
        data = request.json
        name, email, password = data.get('username'), data.get('email'), data.get('password')
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor()
        
        # Check for missing arguments
        if not name or not email or not password:
            return jsonify('Missing arguments. Please provide username, email, and password.'), 400
            
        # Insert data into database
        hashed_password = generate_password_hash(password)
        cursor.execute("INSERT INTO MyDB_Users(username, email, password) VALUES (%s, %s, %s)", (name, email, hashed_password))
        conn.commit()
        return jsonify('User is added successfully!'), 200
    
    except Error as e:
        if conn:
            conn.rollback()  # Rollback the transaction on error
        return str(e), 400
    
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# GET method/ show data route
@app.route('/show', methods=['GET'])
def get_users():
    try:
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)
        
        # Select all data from the database
        cursor.execute("SELECT * FROM MyDB_Users")
        users = cursor.fetchall()
        if not users:
            return jsonify({'message': 'No users found'}), 404
        return jsonify(users), 200
    except Error as e:
        return str(e), 400
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# GET method/ show a specific row route
@app.route('/show/<id>', methods=['GET'])
def get_user(id):
    try:
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor(dictionary=True)

        # Select a specific row from the database
        cursor.execute("SELECT * FROM MyDB_Users WHERE id = %s", (id,))
        user = cursor.fetchone()
        if not user:
            return jsonify({'message': 'User not found'}), 404
        return jsonify(user), 200
    except Error as e:
        return str(e), 400
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# POST method/ update a row route
@app.route('/update', methods=['POST'])
def update_user():
    try:
        data = request.json
        id, name, email, password = data.get('id'), data.get('username'), data.get('email'), data.get('password')
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor()

        # Check for missing arguments
        if not id:
            return jsonify('Missing argument. Please provide id.'), 400

        # Check if the user exists
        cursor.execute("SELECT * FROM MyDB_Users WHERE id = %s", (id,))
        user = cursor.fetchone()
        if not user:
            return jsonify({'message': 'User not found with the given ID'}), 404
        
        # update the user
        update_fields = []
        update_values = []

        if name:
            update_fields.append("username = %s")
            update_values.append(name)
        if email:
            update_fields.append("email = %s")
            update_values.append(email)
        if password:
            hashed_password = generate_password_hash(password)
            update_fields.append("password = %s")
            update_values.append(hashed_password)

        if not update_fields:
            return jsonify({'message': 'No fields to update'}), 400

        update_values.append(id)
        update_query = f"UPDATE MyDB_Users SET {', '.join(update_fields)} WHERE id = %s"

        cursor.execute(update_query, tuple(update_values))
        conn.commit()
        return jsonify('User updated successfully!'), 200
    except Error as e:
        if conn:
            conn.rollback()  # Rollback the transaction on error
        return str(e), 400
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# DELETE method/ delete a row route
@app.route('/delete/<id>', methods=['DELETE'])
def delete_user(id):
    try:
        conn = mysql.connector.connect(**mysql_config)
        cursor = conn.cursor()

        # Check if the user exists
        cursor.execute("SELECT * FROM MyDB_Users WHERE id = %s", (id,))
        user = cursor.fetchone()
        if not user:
            return jsonify({'message': 'User not found with the given ID'}), 404
        
        # delete user
        cursor.execute("DELETE FROM MyDB_Users WHERE id = %s", (id,))
        conn.commit()
        return jsonify('User deleted successfully!'), 200
    except Error as e:
        return str(e), 400
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# main method
if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)
