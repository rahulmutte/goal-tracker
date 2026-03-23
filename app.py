from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from datetime import date, datetime, timedelta

app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey-dummy'

# Initialize Flask-Login
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

# ==========================================
# IN-MEMORY DUMMY STORE (NO SQL)
# ==========================================
GOALS_DB = []
NEXT_GOAL_ID = 1
USER_STATS = {} # user_id -> {'streak': 0, 'last_updated': None}

def update_streak(user_id):
    today = date.today()
    if user_id not in USER_STATS:
        USER_STATS[user_id] = {'streak': 1, 'last_updated': today}
    else:
        last = USER_STATS[user_id]['last_updated']
        if last == today - timedelta(days=1):
            USER_STATS[user_id]['streak'] += 1
            USER_STATS[user_id]['last_updated'] = today
        elif last < today - timedelta(days=1):
            USER_STATS[user_id]['streak'] = 1
            USER_STATS[user_id]['last_updated'] = today

# Dummy User class matching Flask-Login specification
class User(UserMixin):
    def __init__(self, id, username):
        self.id = id
        self.username = username

@login_manager.user_loader
def load_user(user_id):
    # Dummy mode: implicitly accept and reconstruct ANY active user
    return User(id=user_id, username=user_id)

# ==========================================
# AUTHENTICATION ROUTES
# ==========================================
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
        
    if request.method == 'POST':
        # Simulated registration behavior without SQL connection
        flash('Registration is disabled in this dummy system. Please log in using one of the dummy accounts: admin / admin123', 'warning')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Accept literally anything to allow universal dummy login
        if username and password:
            user = User(id=username, username=username)
            login_user(user, remember=True)
            update_streak(username)
            flash(f'Logged in securely as {username}!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Please enter both a username and password.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been securely logged out.', 'info')
    return redirect(url_for('login'))


# ==========================================
# APP ROUTES
# ==========================================
@app.route('/')
@login_required
def home():
    # Filter goals belonging to current simulated user
    user_goals = [g for g in GOALS_DB if g['user_id'] == current_user.id]
    today = date.today()
    
    # Update statuses locally
    for g in user_goals:
        if g['progress'] == 100:
            g['status'] = 'Completed'
        elif g['deadline'] < today and g['progress'] != 100:
            g['status'] = 'Overdue'
        else:
            g['status'] = 'Active'
    
    total_goals = len(user_goals)
    completed_goals = sum(1 for g in user_goals if g['status'] == 'Completed')
    active_goals = sum(1 for g in user_goals if g['status'] == 'Active')
    overdue_goals = sum(1 for g in user_goals if g['status'] == 'Overdue')
    
    streak_count = USER_STATS.get(current_user.id, {}).get('streak', 0)
    
    return render_template('index.html', goals=user_goals, 
                           total=total_goals, completed=completed_goals, 
                           active=active_goals, overdue=overdue_goals,
                           today=today, timedelta=timedelta, streak=streak_count)

@app.route('/submit', methods=['GET', 'POST'])
@login_required
def submit():
    global NEXT_GOAL_ID
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        category = request.form['category']
        start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date()
        deadline = datetime.strptime(request.form['deadline'], '%Y-%m-%d').date()
        
        subtasks_raw = request.form.get('subtasks', '')
        subtasks = [{'id': i, 'name': task.strip(), 'completed': False} for i, task in enumerate(subtasks_raw.split('\n')) if task.strip()]
        
        # Save goal locally into RAM
        new_goal = {
            'id': NEXT_GOAL_ID,
            'title': title,
            'description': description,
            'category': category,
            'start_date': start_date,
            'deadline': deadline,
            'progress': 0,
            'subtasks': subtasks,
            'status': 'Active',
            'user_id': current_user.id
        }
        NEXT_GOAL_ID += 1
        GOALS_DB.append(new_goal)
        
        flash('New goal successfully launched! 🚀', 'success')
        return redirect(url_for('home'))
    return render_template('submit.html')

@app.route('/success')
@login_required
def success():
    return render_template('success.html')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    # Retrieve goal from local RAM
    goal = next((g for g in GOALS_DB if g['id'] == id), None)
    if not goal:
        flash('Goal not found!', 'danger')
        return redirect(url_for('home'))
        
    if goal['user_id'] != current_user.id:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('home'))
        
    if request.method == 'POST':
        goal['title'] = request.form['title']
        goal['description'] = request.form['description']
        goal['category'] = request.form['category']
        goal['deadline'] = datetime.strptime(request.form['deadline'], '%Y-%m-%d').date()
        flash('Goal successfully updated!', 'success')
        return redirect(url_for('home'))
        
    return render_template('edit.html', goal=goal)

@app.route('/update_progress/<int:id>', methods=['POST'])
@login_required
def update_progress(id):
    goal = next((g for g in GOALS_DB if g['id'] == id), None)
    if not goal:
        flash('Goal not found!', 'danger')
        return redirect(url_for('home'))
        
    if goal['user_id'] != current_user.id:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('home'))
        
    new_progress = int(request.form['progress'])
    if 0 <= new_progress <= 100:
        goal['progress'] = new_progress
        update_streak(current_user.id)
        if new_progress == 100:
            flash('Goal reached 100% completion! Amazing work!', 'success')
        else:
            flash('Goal progress seamlessly updated!', 'success')
        
    return redirect(url_for('home'))

@app.route('/toggle_subtask/<int:goal_id>/<int:subtask_id>', methods=['POST'])
@login_required
def toggle_subtask(goal_id, subtask_id):
    goal = next((g for g in GOALS_DB if g['id'] == goal_id), None)
    if goal and goal['user_id'] == current_user.id:
        for st in goal.get('subtasks', []):
            if st['id'] == subtask_id:
                st['completed'] = not st['completed']
                break
        # Auto-update progress based on subtasks if there are any
        total_st = len(goal.get('subtasks', []))
        if total_st > 0:
            completed_st = sum(1 for st in goal['subtasks'] if st['completed'])
            new_progress = int((completed_st / total_st) * 100)
            goal['progress'] = new_progress
            if new_progress == 100:
                flash('All milestones finished! Goal reached 100% completion!', 'success')
            else:
                flash('Milestone updated and progress automatically recalculated!', 'success')
        update_streak(current_user.id)
    return redirect(url_for('home'))

@app.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    goal = next((g for g in GOALS_DB if g['id'] == id), None)
    if not goal:
        flash('Goal not found!', 'danger')
        return redirect(url_for('home'))
        
    if goal['user_id'] != current_user.id:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('home'))
        
    GOALS_DB.remove(goal)
    flash('Goal permanently deleted!', 'success')
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True, port=5100)
