# Server Monitoring Project

This project follows the internship requirements using only the allowed stack:
- Python
- Flask
- SQLite
- requests
- ping3
- schedule
- Chart.js

> The previous Node/React frontend and `node_modules` artifacts have been removed. The app is now a pure Flask dashboard project.

## Run the project
1. Activate the virtual environment (if you are using the included `.venv`):
   `\.venv\Scripts\Activate.ps1` or `\.venv\Scripts\activate.bat`
2. Install dependencies:
   `pip install -r requirements.txt`
3. Start the dashboard:
   `python app.py`
4. Open in your browser:
   `http://127.0.0.1:5001`

> Note: The local SQLite database file `server_monitor.db` and the Python virtual environment `.venv/` are not included in the GitHub repository. They are generated locally and should be excluded from source control.

## Dashboard controls
- The main dashboard page includes a server management form at the top.
- Use the **Server name** and **URL** fields to add a new server.
- Select a server from the dropdown and click **Simulate DOWN** to mark it offline for demo/testing.
- Click **Simulate UP** to restore the selected server and resolve the incident.

## What evaluators should look for
- The project runs as a Flask application from `app.py`.
- Data is stored in SQLite via `server_monitor.db`.
- The UI uses a Flask template in `templates/index.html` and Chart.js for charts.
- No React, no Vite, and no Node runtime are required to run the dashboard.

## Features
- Add and manage servers
- Monitor server status (online/offline)
- Manual simulation: **Simulate DOWN** and **Simulate UP**
- Automatic periodic health checks
- Uptime and downtime tracking
- Availability percentage calculation
- Incident logging and resolution
- Flip-flop detection and alert generation
- Dashboard charts for status and alert summaries
