# Server Monitoring Dashboard

## Conceptual Overview

This project is a lightweight but practical server monitoring dashboard. Its purpose is to observe the health of web services continuously, report whether each target is reachable, and present the findings in a simple interface. In real-world monitoring systems, such applications sit between the monitored services and the operations team, collecting status updates, recording incidents, and helping detect outages early.

## How the System Works

The application follows a simple monitoring loop:

1. A set of target URLs is stored in a local database.
2. The monitoring process checks each target on a recurring interval.
3. Each check evaluates whether the service is reachable and records the result.
4. The result is saved together with timing information and any visible error message.
5. The dashboard displays the current status, availability, and recent alerts.

This structure is intentionally close to the behavior of real monitoring platforms, where the core idea is to convert raw service responses into a clear operational picture.

## Main Components

### 1. Monitoring Logic
The monitoring logic is implemented in the Flask application. It performs HTTP requests against configured URLs and uses the result to determine whether a service is online or offline. The system also records latency so the dashboard can show how quickly each service responds.

### 2. Data Storage
The project uses SQLite as a local data store. It keeps the following kinds of information:

- server details
- current status
- last check timestamp
- uptime and availability counters
- incidents and alerts
- response latency and last error message

### 3. Frontend Dashboard
The dashboard presents the monitoring data in a readable format. It includes:

- live service status badges
- a service health chart
- recent incidents
- latest alerts
- server-level details such as latency and last errors

## Configuration Theory

If you want to change the behavior of the application, the most important places to look are:

- the default monitored sites in the application configuration
- the monitoring interval used by the scheduler
- the status evaluation rules used to decide whether a target is online or offline
- the UI template used to display the results

In a production-style system, these are the areas that usually define the monitoring policy.

## How to Modify the Project

### Change the default monitored sites
Update the default targets in the application configuration section of the Flask file. The list currently contains Google, Microsoft, and Aithent as the starter services.

### Change the checking frequency
The scheduler currently runs checks every 30 seconds. If you want a different frequency, change the interval in the scheduler logic.

### Change the way online/offline is decided
The status evaluation logic can be adjusted in the status helper. A real monitoring system may later be expanded to use different rules, such as requiring a successful HTTP response code or a minimum response time.

### Change the UI behavior
The dashboard layout and chart presentation are defined in the HTML template. If you want a different visual style, the display logic is centered there.

## Running the Application

The application is designed to be started locally with Flask. Once running, it can be viewed in the browser at the local address exposed by the app.

## Practical Notes

- The system is currently suitable for local testing and lightweight monitoring.
- It stores data locally, which makes it simple to run and experiment with.
- The current design emphasizes clarity and simple monitoring behavior over enterprise-scale features.

## Future Direction

A more advanced version of this system could include:

- email or SMS alerting
- user authentication
- historical uptime graphs
- WebSocket-based live updates
- multiple monitoring regions
- API-based integrations with external monitoring tools

## Author

Madhur Manchanda
