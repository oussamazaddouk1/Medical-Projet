Clinic Management System (Clinque)

A lightweight, role-based Clinic and Appointment Management web application built with Flask and SQLite3. This system provides distinct dashboards and functionalities for three user roles: Patients, Doctors (Admins), and Super Admins.
Features
1.  Authentication & Role Routing

    Multi-Role Login: Securely authenticates users and redirects them to their specialized dashboards based on their role (patient, admin, super_admin).

    Patient Registration: Allows public visitors to sign up as patients. Doctor and Admin accounts are securely managed by the Super Admin.

2.  Specialized Dashboards

    Super Admin: * Oversees the entire platform.

        Creates and deletes Doctor (admin) accounts.

        Monitors total system-wide appointments.

    Doctor (Admin):

        Manages a private professional contacts directory (Add/Delete contacts).

        Views an indigo-coded calendar showing all appointments booked with them, including patient names.

    Patient:

        Selects a preferred doctor from a dynamic drop-down list.

        Views the chosen doctor's real-time availability on a calendar.

3. Smart Calendar & Privacy Controls

    Privacy-First Architecture (/get_events): * Patients can see full details (Description, "Mon RDV") for slots they booked themselves.

        Slots booked by other patients are automatically masked and displayed simply as "Occupé" (Occupied) in grey blocks.

    Anti-Double Booking: The system prevents users from booking a slot that is already taken by another patient for that specific doctor.

    Past Date Protection: Users cannot book appointments for dates or times that have already passed.

    Cascading Deletions: If a user or doctor account is deleted by the Super Admin, all associated appointment logs are automatically wiped to prevent database corruption.

🛠️ Tech Stack

    Backend: Python 3, Flask

    Database: SQLite3 (Using native sqlite3.Row dictionaries)

    Frontend Compatibility: Designed to serve JSON streams to calendar libraries like FullCalendar.js.

Project Structure
Plaintext

├── app.py                 # Main Flask application logic, routing, and DB operations
├── Clinque                # SQLite Database file (Generated automatically)
└── templates/             # HTML Frontend views
    ├── index.html         # Portal Landing page
    ├── login.html         # Unified Login/Signup page
    ├── dashboard_super.html   # Super Admin command center
    ├── dashboard_admin.html   # Doctor panel & contact manager
    └── dashboard_patient.html # Patient booking panel & calendar view

 Setup & Installation

Follow these steps to get your development environment running locally:
1. Clone the Repository
Bash

git clone <your-repository-url>
cd <repository-folder-name>

2. Set Up a Virtual Environment (Recommended)
Bash

# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate

3. Install Dependencies

Make sure you have Flask installed:
Bash

pip install Flask

(Note: sqlite3 and datetime are part of Python's standard built-in library and do not require separate installation).
4. Database Initialization

Ensure your SQLite database file (Clinque) contains the following tables before running the app for the first time:

    users (id, username, password, role)

    events (id, title, start_time, user_id, doctor_id, descripition)

    contacts (id, nom, telephone, email, doctor_id)

5. Run the Application
Bash

python app.py

The app will spin up a local development server with hot-reloading active at http://127.0.0.1:5000/.
