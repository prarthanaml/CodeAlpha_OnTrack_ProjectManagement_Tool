# OnTrack – Project Management Dashboard

**Plan smarter. Achieve more.**

OnTrack is a Django-based project management dashboard designed to simplify project and task management through a centralized workspace. It helps users organize projects, monitor progress, manage deadlines, and stay productive.

## Features

- **Dashboard:** Overview of projects, tasks, and progress through interactive statistics.
- **Project Management:** Create, edit, view, and delete projects.
- **Task Management:** Organize tasks and track their status.
- **Calendar:** Monthly calendar view for managing schedules and deadlines.
- **Reports:** View project and task progress.
- **Notifications:** Receive updates through an integrated notification panel.
- **User Authentication:** Secure registration, login, and profile management.
- **Google Sign-In:** Simplified authentication using Google.
- **Password Recovery:** Email-based password reset functionality.

## Technologies Used

| Component | Technology |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| Authentication | Django Allauth, Google OAuth |
| Development Environment | Visual Studio Code |
| Version Control | Git and GitHub |

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/prarthanaml/OnTrack-Project.git
cd OnTrack-Project
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

For Windows:

```bash
.venv\Scripts\activate
```

### 4. Install project dependencies

Install the dependencies listed in your project's requirements file.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Create an administrator account

```bash
python manage.py createsuperuser
```

### 7. Start the development server

```bash
python manage.py runserver
```

Open the following address in your browser:

`http://127.0.0.1:8000/`

## Configuration

For Google Sign-In and email-based password recovery, configure the required credentials and environment variables locally.

**Security:** Never commit API credentials, Google client secrets, environment files, or production secret keys to GitHub.

## Project Objective

OnTrack aims to provide a simple, organized, and efficient platform for managing projects and tasks in one place.

## 🌐 Live Demo

**Try OnTrack here:** https://ontrack-project.onrender.com/

OnTrack is deployed using Render with a Neon PostgreSQL database.

*Note: The free Render service may take a little time to wake up after a period of inactivity.*

**Your goals. Your pace. Your progress.**

*One workspace. Every task. Always on track.*
