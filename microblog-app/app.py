from flask import Flask, render_template, request, redirect, session
from models import db, User, Post, Follow
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///microblog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

@app.before_request
def create_tables():
    db.create_all()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        if User.query.filter_by(username=username).first():
            return "Username already exists!"
        user = User(username=username)
        db.session.add(user)
        db.session.commit()
        return redirect('/login')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        user = User.query.filter_by(username=username).first()
        if user:
            session['user_id'] = user.id
            return redirect('/feed')
        return "User not found!"
    return render_template('login.html')

@app.route('/feed')
def feed():
    user_id = session.get('user_id')
    if not user_id:
        return redirect('/login')
    follows = Follow.query.filter_by(follower_id=user_id).all()
    followed_ids = [f.followed_id for f in follows] + [user_id]
    posts = Post.query.filter(Post.user_id.in_(followed_ids)).order_by(Post.timestamp.desc()).all()
    users = User.query.all()
    return render_template('feed.html', posts=posts, users=users, current_user=user_id)

@app.route('/post', methods=['POST'])
def post():
    user_id = session.get('user_id')
    if user_id:
        content = request.form['content']
        post = Post(user_id=user_id, content=content, timestamp=datetime.now())
        db.session.add(post)
        db.session.commit()
    return redirect('/feed')

@app.route('/follow/<int:user_id>')
def follow(user_id):
    current_user = session.get('user_id')
    if current_user and current_user != user_id:
        if not Follow.query.filter_by(follower_id=current_user, followed_id=user_id).first():
            follow = Follow(follower_id=current_user, followed_id=user_id)
            db.session.add(follow)
            db.session.commit()
    return redirect('/feed')

if __name__ == '__main__':
    app.run(debug=True)
