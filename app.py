from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import date, datetime, timedelta

app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///goals.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Goal(db.Model):
    __tablename__ = 'goals'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(50), nullable=False)
    start_date = db.Column(db.Date, nullable=False, default=date.today)
    deadline = db.Column(db.Date, nullable=False)
    progress = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='Active')

with app.app_context():
    db.create_all()

@app.route('/')
def home():
    goals = Goal.query.all()
    # Update status logic
    today = date.today()
    for g in goals:
        if g.progress == 100:
            g.status = 'Completed'
        elif g.deadline < today:
            g.status = 'Overdue'
        else:
            g.status = 'Active'
    db.session.commit()
    
    total_goals = len(goals)
    completed_goals = sum(1 for g in goals if g.status == 'Completed')
    active_goals = sum(1 for g in goals if g.status == 'Active')
    overdue_goals = sum(1 for g in goals if g.status == 'Overdue')
    
    return render_template('index.html', goals=goals, 
                           total=total_goals, completed=completed_goals, 
                           active=active_goals, overdue=overdue_goals,
                           today=today, timedelta=timedelta)

@app.route('/submit', methods=['GET', 'POST'])
def submit():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        category = request.form['category']
        start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date()
        deadline = datetime.strptime(request.form['deadline'], '%Y-%m-%d').date()
        
        new_goal = Goal(title=title, description=description, category=category, 
                        start_date=start_date, deadline=deadline, progress=0, status='Active')
        db.session.add(new_goal)
        db.session.commit()
        return redirect(url_for('success'))
    return render_template('submit.html')

@app.route('/success')
def success():
    return render_template('success.html')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    goal = Goal.query.get_or_404(id)
    if request.method == 'POST':
        goal.title = request.form['title']
        goal.description = request.form['description']
        goal.category = request.form['category']
        goal.deadline = datetime.strptime(request.form['deadline'], '%Y-%m-%d').date()
        db.session.commit()
        flash('Goal updated successfully!', 'success')
        return redirect(url_for('home'))
    return render_template('edit.html', goal=goal)

@app.route('/update_progress/<int:id>', methods=['POST'])
def update_progress(id):
    goal = Goal.query.get_or_404(id)
    new_progress = int(request.form['progress'])
    if 0 <= new_progress <= 100:
        goal.progress = new_progress
        db.session.commit()
        flash('Progress updated!', 'success')
    return redirect(url_for('home'))

@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    goal = Goal.query.get_or_404(id)
    db.session.delete(goal)
    db.session.commit()
    flash('Goal deleted!', 'success')
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
