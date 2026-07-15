# RequestLog

RequestLog is a simple Flask web application for managing client requests.

The application allows users to create, view, edit, update, search, filter and delete client requests. It uses SQLite as a database and Flask-SQLAlchemy for working with data.

---

## Features

- Create client requests
- View all requests
- Open request detail page
- Edit request information
- Update request status
- Delete requests
- Search by client name, email or subject
- Filter requests by status
- View request statistics
- Server-side email validation
- Flash messages for user actions

---

## Technologies

- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- Jinja2
- HTML
- CSS

---

## Project Structure

```text
requestlog/
│
├── app.py
├── requirements.txt
├── README.md
│
├── static/
│   └── css/
│       └── style.css
│
└── templates/
    ├── base.html
    ├── index.html
    ├── create_request.html
    ├── edit_request.html
    └── request_detail.html
```

---

## Installation

Create and activate a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

If `requirements.txt` has not been created yet:

```bash
pip install flask flask-sqlalchemy
pip freeze > requirements.txt
```

---

## Usage

Run the application:

```bash
python app.py
```

Open in browser:

```text
http://127.0.0.1:5000/
```

The SQLite database will be created automatically on the first run.

---

## Routes

| Route | Method | Description |
|---|---:|---|
| `/` | GET | Shows all client requests |
| `/requests/create` | GET, POST | Shows form and creates a new request |
| `/requests/<request_id>` | GET | Shows request details |
| `/requests/<request_id>/edit` | GET, POST | Shows form and updates request information |
| `/requests/<request_id>/status` | POST | Updates request status |
| `/requests/<request_id>/delete` | POST | Deletes a request |

---

## Request Statuses

- New
- In Progress
- Completed
- Cancelled

---

## What This Project Demonstrates

- Flask web application development
- Working with routes and templates
- Handling forms and POST requests
- Using SQLAlchemy ORM
- Creating, reading, updating and deleting database records
- Search and filtering logic
- Server-side validation
- Basic business application logic

---

## Next Steps

Planned improvements for future versions:

- Add user authentication and login/logout functionality
- Add user roles, for example admin and manager
- Add request priority: low, medium, high
- Add request categories
- Add comments or internal notes for each request
- Add pagination for large request lists
- Add sorting by date, status and client name
- Add export to CSV
- Add better form validation with Flask-WTF
- Move configuration values to environment variables
- Split the project into a larger Flask structure with separate files for models, routes and configuration
- Add automated tests
- Add Docker support
- Deploy the application online