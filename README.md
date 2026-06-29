# Server Monitoring Dashboard

## Overview

The Server Monitoring Dashboard is a web-based application developed using Flask that allows users to monitor server health, track incidents, and manage alerts in real time.

## Features

* Add and monitor multiple servers.
* View server status (Online/Offline).
* Simulate server failures and recoveries.
* Track incidents and alerts.
* Display server statistics using interactive charts.
* Calculate server availability percentage.

## Technologies Used

* Python
* Flask
* SQLite
* Requests
* ping3
* Schedule
* Chart.js
* HTML
* CSS
* JavaScript

## Project Structure

Server_monitoring/
│
├── app.py
├── requirements.txt
├── server_monitor.db
├── README.md
└── templates/
    └── index.html


## Installation

1. Clone the repository:

git clone https://github.com/Madhur0088/server-monitoring-dashboard.git

2. Navigate to the project directory:

cd server-monitoring-dashboard

3. Create and activate a virtual environment:

python -m venv .venv
.venv\Scripts\activate

4. Install dependencies:

pip install -r requirements.txt

## Running the Project

Start the Flask application:

python app.py

Open the following URL in your browser:

http://127.0.0.1:5001

## Future Enhancements

* Email notifications for server failures.
* User authentication and authorization.
* Real-time monitoring using WebSockets.
* Cloud deployment support.

## Author

**Madhur Manchanda**
B.E. Computer Science Engineering
Chandigarh University
