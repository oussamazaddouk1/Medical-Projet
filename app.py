from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)
# Secret key used to sign session cookies for security
app.secret_key = 'u67jgjhfhghf£$@'
# Name of the SQLite database file
DB_NAME = 'Clinque'


# --- 1. HOME & AUTHENTICATION ROUTES ---

@app.route('/')
def index():
    """ Renders the landing/welcome page of the application """
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login_page():
    """ Handles both the display of the login/signup page and authentication logic """
    # Get the role from URL parameters (defaults to 'patient' if not specified)
    role_type = request.args.get('role', 'patient')

    if request.method == 'POST':
        action = request.form.get('action')
        username = request.form.get('username')
        password = request.form.get('password')

        with sqlite3.connect(DB_NAME) as conn:
            # Configure database rows to be accessed like dictionaries
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # Handle user login
            if action == 'Login':
                cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
                user = cursor.fetchone()

                # Verify if user exists and password matches
                if user and user['password'] == password:
                    session.permanent = True
                    session['user_id'] = user['id']
                    session['username'] = user['username']
                    session['role'] = user['role']
                    return redirect(url_for('dashboard'))
                else:
                    flash("Erreur: Login ou mot de passe incorrect.", "danger")

            # Handle user registration
            elif action == 'Signup':
                # Signup is strictly restricted to patients only
                if role_type == 'patient':
                    try:
                        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                                       (username, password, 'patient'))
                        conn.commit()
                        flash("Compte créé ! Connectez-vous.", "success")
                    except:
                        # Triggers if the username violates a UNIQUE constraint in the database
                        flash("Ce nom existe déjà.", "danger")

    return render_template('login.html', role_type=role_type)


@app.route('/logout')
def logout():
    """ Clears the user's session cookies and redirects to the home page """
    session.clear()
    return redirect(url_for('index'))


# --- 2. DASHBOARD ROUTER ---

@app.route('/dashboard')
def dashboard():
    """ Redirects users to their specific dashboard based on their access role """
    if 'user_id' not in session:
        return redirect('/')

    role = session['role']
    user_id = session['user_id']
    username = session['username']

    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # CASE A: SUPER ADMIN Dashboard
        # Fetches all data regarding doctors, patients, and global statistics
        if role == 'super_admin':
            cursor.execute("SELECT * FROM users WHERE role = 'admin'")
            doctors = cursor.fetchall()
            cursor.execute("SELECT * FROM users WHERE role = 'patient'")
            patients = cursor.fetchall()
            cursor.execute("SELECT COUNT(*) FROM events")
            total_rdv = cursor.fetchone()[0]
            return render_template('dashboard_super.html', username=username, doctors=doctors, patients=patients,
                                   total_rdv=total_rdv)

        # CASE B: DOCTOR / ADMIN Dashboard
        # Fetches the specific doctor's custom professional contacts list
        elif role == 'admin':
            cursor.execute("SELECT * FROM contacts WHERE doctor_id = ?", (user_id,))
            my_contacts = cursor.fetchall()
            return render_template('dashboard_admin.html', username=username, contacts=my_contacts)

        # CASE C: PATIENT Dashboard
        # Fetches available doctors list so the patient can choose one to book appointments
        else:
            cursor.execute("SELECT id, username FROM users WHERE role = 'admin'")
            doctors_list = cursor.fetchall()
            return render_template('dashboard_patient.html', username=username, doctors=doctors_list)


# --- 3. APPOINTMENT / CALENDAR EVENTS MANAGEMENT ---

@app.route('/get_events')
def get_events():
    """ Feeds appointment data to the calendar for Doctors and Patients in JSON format """
    doctor_filter = request.args.get('doctor_id')  # Selected doctor's ID passed by the patient filtering

    user_role = session.get('role')
    current_user_id = session.get('user_id')

    events_data = []

    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # SITUATION 1: Logged-in user is a DOCTOR
        # They can view all their personal appointments alongside the names of patients who booked them
        if user_role == 'admin':
            query = """
                    SELECT events.id, events.start_time, events.descripition, users.username as patient_name
                    FROM events
                             LEFT JOIN users ON events.user_id = users.id
                    WHERE events.doctor_id = ? \
                    """
            cursor.execute(query, (current_user_id,))
            rows = cursor.fetchall()

            for row in rows:
                events_data.append({
                    'id': row['id'],
                    'title': row['patient_name'] if row['patient_name'] else "Patient",
                    'start': row['start_time'],
                    'description': row['descripition'] if row['descripition'] else '',
                    'color': '#6366f1'  # Visual Color: Indigo
                })

        # SITUATION 2: Logged-in user is a PATIENT
        # They view the schedule of a selected doctor with filtered privacy rules
        else:
            if doctor_filter:
                cursor.execute("SELECT id, start_time, user_id, descripition FROM events WHERE doctor_id = ?",
                               (doctor_filter,))
                rows = cursor.fetchall()

                for row in rows:
                    # Privacy rule: If it's MY appointment, show full descriptive details
                    if row['user_id'] == current_user_id:
                        events_data.append({
                            'id': row['id'],
                            'title': 'Mon RDV',
                            'start': row['start_time'],
                            'description': row['descripition'] if row['descripition'] else "",
                            'color': '#2563eb'  # Visual Color: Blue
                        })
                    # Privacy rule: If it's someone else's appointment, mask details and show as "Occupied"
                    else:
                        events_data.append({
                            'id': row['id'],
                            'title': 'Occupé',
                            'start': row['start_time'],
                            'display': 'background',  # Renders as a background color block on calendar
                            'color': '#e2e8f0'  # Visual Color: Grey
                        })
            else:
                # Return empty list if no doctor filter has been selected yet
                pass

    return jsonify(events_data)


@app.route('/get_admin_events')
def get_admin_events():
    """ Global API route for SUPER ADMIN to view all system appointments across all doctors """
    doctor_filter = request.args.get('doctor_id')
    events_data = []

    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        sql = """
              SELECT events.id, events.start_time, events.doctor_id, u1.username as doc_name, u2.username as pat_name
              FROM events
                       LEFT JOIN users u1 ON events.doctor_id = u1.id
                       LEFT JOIN users u2 ON events.user_id = u2.id \
              """

        # Apply specific doctor filter if requested, otherwise fetch everything
        if doctor_filter and doctor_filter != 'all':
            sql += " WHERE events.doctor_id = ?"
            cursor.execute(sql, (doctor_filter,))
        else:
            cursor.execute(sql)

        rows = cursor.fetchall()

        for row in rows:
            title = f"Dr. {row['doc_name']} : {row['pat_name']}"
            events_data.append({
                'id': row['id'],
                'title': title,
                'start': row['start_time']
            })

    return jsonify(events_data)


@app.route('/add_event', methods=['POST'])
def add_event():
    """ Handles the booking / creation of new appointments """
    if 'user_id' not in session:
        return jsonify({'status': 'error', 'message': 'Non connecté'})

    start_time = request.form['start']
    doctor_id = request.form.get('doctor_id')
    user_id = session['user_id']
    description = request.form.get('description', '')

    # Standardize incoming string datetime format safely
    try:
        rdv_date = datetime.fromisoformat(start_time)
    except ValueError:
        rdv_date = datetime.strptime(start_time, '%Y-%m-%d %H:%M:%S')

    # Strip timezone details for simple comparison
    rdv_date = rdv_date.replace(tzinfo=None)
    now = datetime.now()

    # Rule validation: Prevent bookings in past dates
    if rdv_date < now:
        return jsonify({
            'status': 'error',
            'message': 'Impossible de réserver une date passée!'
        })

    if not doctor_id:
        return jsonify({'status': 'error', 'message': 'Médecin non identifié'})

    try:
        with sqlite3.connect(DB_NAME) as conn:
            # Rule validation: Ensure double booking does not happen for the exact same timeslot per doctor
            cursor = conn.execute("SELECT id FROM events WHERE start_time = ? AND doctor_id = ?",
                                  (start_time, doctor_id))
            if cursor.fetchone():
                return jsonify({'status': 'error', 'message': 'Créneau déjà pris chez ce médecin !'})

            # Commit the authorized booking slot to DB
            conn.execute(
                "INSERT INTO events (title, start_time, user_id, doctor_id, descripition) VALUES (?, ?, ?, ?, ?)",
                ('RDV', start_time, user_id, doctor_id, description))
            conn.commit()
        return jsonify({'status': 'success'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})


@app.route('/delete_event', methods=['POST'])
def delete_event():
    """ Handles appointment cancellations securely based on role parameters """
    if 'user_id' not in session:
        return jsonify({'status': 'error'})

    event_id = request.form['id']
    user_id = session['user_id']
    role = session['role']

    with sqlite3.connect(DB_NAME) as conn:
        # Doctor (admin) can delete any appointment booked under their personal ID
        if role == 'admin':
            conn.execute("DELETE FROM events WHERE id = ? AND doctor_id = ?", (event_id, user_id))
        # Patient can only delete appointments they initiated themselves
        else:
            conn.execute("DELETE FROM events WHERE id = ? AND user_id = ?", (event_id, user_id))
        conn.commit()

    return jsonify({'status': 'success'})


#  --- 4. SUPER ADMIN OPERATIONS & CONTACT MANAGEMENTS ---

@app.route('/add_doctor', methods=['POST'])
def add_doctor():
    """ Super admin exclusive feature: Registers new medical practitioners into the system """
    if session.get('role') != 'super_admin':
        return redirect('/')
    try:
        with sqlite3.connect(DB_NAME) as conn:
            conn.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                         (request.form['new_username'], request.form['new_password'], 'admin'))
            conn.commit()
        flash("Médecin ajouté !", "success")
    except:
        flash("Erreur: Nom déjà pris.", "danger")
    return redirect(url_for('dashboard'))


@app.route('/delete_user/<int:id>')
def delete_user(id):
    """ Super admin exclusive feature: Removes users and sweeps away associated operational calendar logs """
    if session.get('role') != 'super_admin':
        return redirect('/')
    # Security Rule: Prevent Super Admin from accidentally self-deleting
    if id == session['user_id']:
        return redirect('/')

    with sqlite3.connect(DB_NAME) as conn:
        # Delete user record
        conn.execute("DELETE FROM users WHERE id = ?", (id,))
        # Cascading Data Clean-Up: Remove associated medical appointments to prevent broken database relations
        conn.execute("DELETE FROM events WHERE doctor_id = ? OR user_id = ?", (id, id))
        conn.commit()
    flash("Utilisateur supprimé.", "warning")
    return redirect(url_for('dashboard'))


@app.route('/add_contact', methods=['POST'])
def add_contact():
    """ Doctor exclusive feature: Adds a private reference contact info directory """
    if session.get('role') != 'admin':
        return redirect('/')
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("INSERT INTO contacts (nom, telephone, email, doctor_id) VALUES (?, ?, ?, ?)",
                     (request.form['nom'], request.form['tele'], request.form['email'], session['user_id']))
        conn.commit()
    return redirect(url_for('dashboard'))


@app.route('/delete_contact/<int:id>')
def delete_contact(id):
    """ Doctor exclusive feature: Drops a chosen record from their contact directory """
    if session.get('role') != 'admin':
        return redirect('/')
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("DELETE FROM contacts WHERE id = ?", (id,))
        conn.commit()
    return redirect(url_for('dashboard'))


if __name__ == '__main__':
    # Launches the local Flask server infrastructure in development hot-reload mode
    app.run(debug=True)