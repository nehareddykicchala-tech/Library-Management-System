Library Management System

A simple web application to manage a library's books, members, and book issue/return records.

Built with Python (Flask), HTML, CSS, JavaScript, and MySQL.

Features
Add, search, and delete books (with number of copies)
Add and view members
Issue a book to a member (14-day loan period)
Return a book, with the late fine calculated automatically (₹2 per day)
Dashboard showing total titles, members, issued books, and overdue books
Overdue books are highlighted in red
Technologies Used
Technology	File(s)	Role
MySQL	database.sql	Stores books, members, and issue records
Python (Flask)	app.py	Web server and REST API; connects to MySQL
HTML	templates/index.html	Page structure
CSS	static/style.css	Layout and styling
JavaScript	static/script.js	Sends requests to the API and updates the page
Project Structure
library_management/
├── app.py                 # Flask backend + API routes
├── database.sql           # Database schema and sample data
├── requirements.txt       # Python dependencies
├── README.md
├── templates/
│   └── index.html         # Main page
└── static/
    ├── style.css          # Styles
    └── script.js          # Frontend logic
How It Works
Browser (HTML + CSS + JS)  <--fetch()/JSON-->  Flask (app.py)  <--SQL-->  MySQL
The browser opens /, and Flask serves index.html.
index.html loads style.css and script.js.
script.js calls the API (for example GET /api/books) using fetch().
app.py runs SQL queries on MySQL and returns JSON.
script.js shows the data in the tables on the page.
Requirements
Python 3.8 or higher
MySQL Server 8.0 or higher
A web browser
Setup and Installation
1. Get the project

Unzip library_management.zip and open a terminal in the project folder.

bash
cd library_management
2. (Optional) Create a virtual environment
bash
python -m venv venv
# Windows
venv\Scripts\activate
# Mac / Linux
source venv/bin/activate
3. Install dependencies
bash
pip install -r requirements.txt
4. Create the database
bash
mysql -u root -p < database.sql

This creates the library_db database, the three tables, and a few sample books and members.

5. Set your MySQL password

Open app.py and edit DB_CONFIG:

python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "your_password",   # <-- change this
    "database": "library_db",
}

You can also use environment variables instead: DB_HOST, DB_USER, DB_PASSWORD, DB_NAME.

6. Run the app
bash
python app.py
7. Open in the browser

Go to http://127.0.0.1:5000

Using the Application
Tab	What you can do
Books	Add a book, search by title or author, delete a book
Members	Add a member and view all members
Issue & return	Issue an available book to a member, and return books

Library rules (change them at the top of app.py):

LOAN_DAYS = 14: days a book can be kept
FINE_PER_DAY = 2: fine in rupees for each late day
Database Tables

books: id, title, author, isbn, total_copies, available_copies

members: id, name, email, phone, joined_on

issues: id, book_id, member_id, issue_date, due_date, return_date, fine

API Endpoints
Method	URL	Description
GET	/api/books?q=text	List or search books
POST	/api/books	Add a book
DELETE	/api/books/<id>	Delete a book
GET	/api/members	List members
POST	/api/members	Add a member
GET	/api/issues	List issue records
POST	/api/issue	Issue a book (book_id, member_id)
POST	/api/return/<id>	Return a book and calculate the fine
GET	/api/stats	Dashboard numbers
Troubleshooting
Problem	Solution
Access denied for user 'root'	Check the password in DB_CONFIG in app.py
Unknown database 'library_db'	Run mysql -u root -p < database.sql
ModuleNotFoundError: flask	Run pip install -r requirements.txt
Can't connect to MySQL server	Make sure the MySQL service is running
Port 5000 already in use	Change the port: app.run(debug=True, port=5001)
Future Improvements
Librarian login and password protection
Edit book and member details
Member-wise borrowing history
Export reports to PDF or Excel
Email reminders for overdue books
