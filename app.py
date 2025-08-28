# 1. Imports
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

# 2. App Configuration
app = Flask(__name__)
app.secret_key = 'your-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ctf.db'

# 3. Extensions Initialization
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)

# 4. Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True)
    email = db.Column(db.String(150), unique=True)
    password = db.Column(db.String(150))

class Challenge(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150))
    flag = db.Column(db.String(150))
    points = db.Column(db.Integer)

class Submission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    challenge_id = db.Column(db.Integer)
    correct = db.Column(db.Boolean)



@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# 5. Routes
@app.route('/')
def welcome():
    return render_template('welcome.html')

# ... other routes like /signup, /login, /logout, /about, /contact
# signup route
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        hashed_pw = generate_password_hash(request.form['password'], method='sha256')
        new_user = User(username=request.form['username'], email=request.form['email'], password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for('welcome'))
    return render_template('signup.html')

# Route challenges
@app.route('/submit/<int:challenge_id>', methods=['POST'])
@login_required
def submit(challenge_id):
    challenge = Challenge.query.get(challenge_id)
    flag = request.form['flag']
    correct = (flag == challenge.flag)
    submission = Submission(user_id=current_user.id, challenge_id=challenge.id, correct=correct)
    db.session.add(submission)
    db.session.commit()
    return redirect(url_for('welcome'))



# login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password, request.form['password']):
            login_user(user)
            return redirect(url_for('welcome'))
        flash('Invalid credentials')
    return render_template('login.html')

# Logout route
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('welcome'))


# 6. Run the App
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
