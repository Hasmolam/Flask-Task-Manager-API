import os
from flask import Flask, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required, JWTManager
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from flask_cors import CORS

load_dotenv()

app = Flask(__name__)


app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv('SQLALCHEMY_DATABASE_URI')
db = SQLAlchemy(app)


app.config["JWT_SECRET_KEY"] = os.getenv('JWT_SECRET_KEY')
jwt = JWTManager(app)

CORS(app)

# --- VERİTABANLARI ---
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50))
    completion = db.Column(db.Boolean, default=False,nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'),nullable=False)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hashed = db.Column(db.String(128), nullable=False)

    tasks = db.relationship('Task', backref='owner', lazy=True)


# --- REGISTER ---
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'message': 'Kullanıcı adı ve şifre zorunludur!'}), 400
    
    if User.query.filter_by(username=username).first():
        return jsonify({'message': 'Bu kullanıcı adı zaten alınmış!'}), 409
    
    hashed_password = generate_password_hash(password, method='pbkdf2:sha256')

    new_user = User(username=username, password_hashed=hashed_password)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({'message': 'Kullanıcı başarıyla oluşturuldu!'}), 201

# --- LOGIN ---
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = User.query.filter_by(username=username).first()

    if not user or not check_password_hash(user.password_hashed, password):
        return jsonify({'message': 'Kullanıcı adı veya şifre hatalı!'}), 401
    
    access_token = create_access_token(identity=str(user.id))
    return jsonify(access_token=access_token)

# --- CREATE TASK ---
@app.route('/tasks', methods=['POST'])
@jwt_required()
def create_task():
    current_user_id = get_jwt_identity()
    data = request.get_json()

    title = data.get('title')
    content = data.get('content')

    if not title or not content:
        return jsonify({'message': 'Başlık (title) ve içerik (content) zorunludur!'}), 400

    category = data.get('category')
    
    new_task = Task(
        title = title,
        content = content,
        category = category,
        user_id=int(current_user_id)
    )

    db.session.add(new_task)
    db.session.commit()

    return jsonify({
        'message': 'Görev başarıyla oluşturuldu',
        'post': {
            'id': new_task.id,
            'title': new_task.title,
            'content': new_task.content,
            'category': new_task.category,
            'completion': new_task.completion,
            'user_id': new_task.user_id
        }
    }), 201

# --- GET TASK ALL ---
@app.route('/tasks', methods = ['GET'])
@jwt_required()
def get_tasks():
    current_user_id = get_jwt_identity()

    category_filter = request.args.get('category')  
    status_filter = request.args.get('status')

    task_query = Task.query.filter_by(user_id=current_user_id)

    if category_filter:
        task_query = task_query.filter_by(category=category_filter)
    
    if status_filter:
        if status_filter.lower() == 'completed':
            task_query = task_query.filter_by(completion=True)
        elif status_filter.lower() == 'pending':
            task_query = task_query.filter_by(completion=False)

    tasks = task_query.all()
    task_list = []
    for task in tasks:
        task_list.append({
            'id': task.id,
            'title': task.title,
            'content': task.content,
            'category': task.category,
            'completion': task.completion
        })
    return jsonify({'tasks': task_list})

# --- GET TASK ---
@app.route('/tasks/<int:task_id>')
@jwt_required()
def get_task(task_id):
    current_user_id = get_jwt_identity()

    task = Task.query.get_or_404(task_id)

    if int(current_user_id) != task.user_id:
        return jsonify({'message': 'Bu işlemi yapmaya yetkiniz yok!'}), 403
    
    return jsonify({
        'id': task.id,
        'title': task.title,
        'content': task.content,
        'category': task.category,
        'completion': task.completion
    })
# --- UPDATE TASK ---
@app.route('/tasks/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    current_user_id = get_jwt_identity()
    task = Task.query.get_or_404(task_id)

    if int(current_user_id) != task.user_id:
        return jsonify({'message': 'Bu işlemi yapmaya yetkiniz yok!'}), 403
    
    data = request.get_json()
    task.title = data.get('title', task.title)
    task.content = data.get('content', task.content)
    task.category = data.get('category', task.category)
    task.completion = data.get('completion', task.completion)

    db.session.commit()
    return jsonify({'message': 'Görev başarıyla güncellendi!'})
    

# --- DELETE TASK ---
@app.route('/tasks/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    current_user_id = get_jwt_identity()
    task = Task.query.get_or_404(task_id)

    if int(current_user_id) != task.user_id:
        return jsonify({'message': 'Bu işlemi yapmaya yetkiniz yok!'}), 403
    
    db.session.delete(task)
    db.session.commit()
    return jsonify({'message': 'Görev başarıyla silindi!'})

if __name__ == '__main__':
    app.run(debug=True)