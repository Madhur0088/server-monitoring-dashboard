# 🖥️ Server Monitoring Dashboard

A Flask-based web application that monitors the availability and health of multiple servers/websites in real time. It periodically checks server status, records uptime and downtime, logs incidents, measures response time, and displays the results on an interactive dashboard.

---

## Features

- ✅ Real-time server monitoring
- 📊 Uptime and availability tracking
- ⚡ Response time monitoring
- 🚨 Incident and alert logging
- 📈 Dashboard with health status
- 💾 SQLite database for storing monitoring data
- 🔄 Automatic monitoring at fixed intervals

---

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- APScheduler
- Requests

---

## Project Structure
 ## 📂 Project Structure


Server_monitoring/
│── app.py
│── requirements.txt
│── README.md
│── templates/
│ └── index.html
│── static/
│── instance/
│ └── monitoring.db


---

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/Madhur0088/server-monitoring-dashboard.git
2. Navigate to the project folder
cd server-monitoring-dashboard
3. Install the required packages
pip install -r requirements.txt
4. Run the application
python app.py
5. Open your browser
http://127.0.0.1:5000
⚙️ How It Works
The application stores a list of servers to monitor.
Every 30 seconds, it sends HTTP requests to each server.
The response status and latency are recorded.
Uptime, downtime, availability, and incidents are stored in the SQLite database.
The dashboard displays live server status, recent alerts, response time, and availability.

📊 Dashboard Includes
Live server status
Uptime percentage
Availability tracking
Response time monitoring
Recent incidents
Alert notifications
Last checked time

💾 Database
SQLite is used to store:

Server details
Server status
Last checked timestamp
Uptime records
Downtime records
Availability percentage
Response latency
Incident history
Alert logs

🔮 Future Enhancements
Email notifications
SMS alerts
User authentication
Historical graphs and analytics
WebSocket-based live updates
REST API integration
Multiple monitoring regions
Docker deployment
Cloud database support

📚 Learning Outcomes

This project helped in understanding:

Flask web development
SQLite database integration
HTTP request handling
Background scheduling using APScheduler
Real-time monitoring concepts
Dashboard development
Incident logging and reporting

👨‍💻 Author

Madhur Manchanda

B.E. Computer Science Engineering
Chandigarh University