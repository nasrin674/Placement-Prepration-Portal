from flask import Flask, render_template, request,redirect, url_for,session
from flask_mysqldb import MySQL

app = Flask(__name__)
app.secret_key = 'placementportal1123'

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'FT24@kmkh'
app.config['MYSQL_DB'] = 'placement_portal'

mysql = MySQL(app)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        cur = mysql.connection.cursor()

        cur.execute(
            "INSERT INTO users(name,email,password) VALUES(%s,%s,%s)",
            (name, email, password)
        )

        mysql.connection.commit()
        cur.close()

        return "Registration Successful!"

    return render_template('register.html')
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        cur = mysql.connection.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password)
        )

        user = cur.fetchone()

        cur.close()

        if user:

            session['user'] = user[1]
            session['user_id'] = user[0]

            return redirect('/dashboard')

        else:
            return "Invalid Email or Password"

    return render_template('login.html')
@app.route('/dashboard')
def dashboard():

    if 'user' not in session:
        return redirect('/login')

    user_id = session['user_id']

    cur = mysql.connection.cursor()

    # Total quizzes attempted
    cur.execute(
        "SELECT COUNT(*) FROM results WHERE user_id=%s",
        (user_id,)
    )
    quizzes_attempted = cur.fetchone()[0]

    # Highest score
    cur.execute(
        "SELECT MAX(score) FROM results WHERE user_id=%s",
        (user_id,)
    )
    highest_score = cur.fetchone()[0]

    if highest_score is None:
        highest_score = 0

    # Latest score
    cur.execute(
        """
        SELECT score
        FROM results
        WHERE user_id=%s
        ORDER BY id DESC
        LIMIT 1
        """,
        (user_id,)
    )

    latest = cur.fetchone()

    latest_score = latest[0] if latest else 0

    cur.close()

    return render_template(
        'dashboard.html',
        user=session['user'],
        quizzes_attempted=quizzes_attempted,
        highest_score=highest_score,
        latest_score=latest_score
    )
@app.route('/quiz', methods=['GET', 'POST'])
def quiz():

    cur = mysql.connection.cursor()

    cur.execute("SELECT * FROM questions")
    questions = cur.fetchall()

    if request.method == 'POST':

        score = 0

        for q in questions:

            question_id = str(q[0])

            user_answer = request.form.get("q" + question_id)

            correct_answer = q[5]

            if user_answer == correct_answer:
                score += 1

        total_questions = len(questions)

        cur.close()
        user_id = session['user_id']

        cur = mysql.connection.cursor()

        cur.execute(
            """
            INSERT INTO results(user_id, score, total_questions)
            VALUES(%s,%s,%s)
            """,
            (user_id, score, total_questions)
        )

        mysql.connection.commit()
        cur.close()
        return render_template('result.html', score=score, total_questions=total_questions)

    cur.close()

    return render_template('quiz.html', questions=questions)
@app.route('/scores')
def scores():

    if 'user_id' not in session:
        return redirect('/login')

    cur = mysql.connection.cursor()

    cur.execute(
        """
        SELECT score, total_questions, date_taken
        FROM results
        WHERE user_id=%s
        ORDER BY date_taken DESC
        """,
        (session['user_id'],)
    )

    results = cur.fetchall()

    cur.close()

    return render_template('scores.html', results=results)
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

if __name__ == '__main__':
    app.run(debug=True)