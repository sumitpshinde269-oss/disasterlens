# DisasterLens

DisasterLens is an intelligent disaster monitoring platform designed to simulate, analyze, and broadcast crisis-related social media reports in real time. The system combines event generation, automated NLP analysis, persistent storage, and live WebSocket notifications to create a responsive emergency monitoring dashboard.

## 🚀 Project Overview

DisasterLens brings together simulated citizen intelligence and incident classification to help teams monitor and react to developing emergencies. The backend generates random posts every 5 seconds, evaluates whether each entry represents a disaster event, writes results to a SQLite database, and pushes updates to connected dashboard clients instantly.

## ✨ Key Features

- Automatic disaster post simulation with timed generation cycles
- NLP-based disaster detection, severity scoring, and confidence estimation
- Persistent storage of posts, alerts, and notifications via SQLite
- WebSocket broadcasting for real-time frontend updates
- REST API for retrieving posts, alerts, notifications, and system metrics
- Dashboard entry points for general access and administration
- Simple local setup with Python, FastAPI, and Uvicorn

## 🧰 Tech Stack

- Python 3.x
- FastAPI
- Uvicorn
- SQLAlchemy
- SQLite
- WebSockets
- HTML, CSS, and JavaScript frontend

## 📥 Installation

Follow these steps to set up DisasterLens locally.

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/DisasterLens.git
cd DisasterLens
```

### 2. Create and activate the virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the backend server

```bash
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

### 5. Open the application

Visit:

```text
http://127.0.0.1:8000
```

## 📝 API Endpoints

### Posts

- `GET /api/posts`
  - Returns the most recent 50 posts.
  - Response includes disaster prediction, severity, confidence, summary, and keywords.

### Alerts

- `GET /api/alerts`
  - Returns the latest disaster alerts.
  - Includes alert metadata and related post details.

### Notifications

- `GET /api/notifications`
  - Retrieves recent notification entries for active alerts.

- `PUT /api/notifications/{n_id}/read`
  - Marks a single notification as read.
  - Path parameter: `n_id` = notification ID.

- `PUT /api/notifications/read_all`
  - Marks all notifications in the database as read.

### Alert Management

- `PUT /api/alerts/{alert_id}/acknowledge`
  - Marks an alert as acknowledged.
  - Path parameter: `alert_id` = alert ID.

- `PUT /api/alerts/{alert_id}/resolve`
  - Resolves an active alert and stores an optional note.
  - Path parameter: `alert_id` = alert ID.

### Statistics

- `GET /api/stats`
  - Returns aggregated system metrics such as total posts, total disasters, active alerts, response rate, and disaster type breakdown.

### Dashboard Routes

- `GET /`
- `GET /dashboard`
- `GET /admin`

All three routes serve the frontend dashboard entrypoint located in `frontend/index.html`.

### WebSocket

- `WebSocket /ws`
  - Allows frontend clients to connect and receive live event broadcasts for new posts, alerts, and notifications.

## 📸 Screenshots

Below are example screenshot placeholders. Replace these with real images after capturing your live dashboard.

![DisasterLens Overview](docs/screenshots/dashboard-overview.png)

![Alert List](docs/screenshots/alert-list.png)

![Live Feed](docs/screenshots/live-feed.png)

> Note: Add actual frontend screenshots in the `docs/screenshots/` folder and update the image paths accordingly.

## 🤝 Contributors

- **Project Maintainer** — Primary architect and backend developer
- **Frontend Contributor** — Dashboard and WebSocket integration
- **QA & Documentation** — Testing, validation, and documentation polish

## 📄 License

DisasterLens is released under the MIT License.

```text
MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
