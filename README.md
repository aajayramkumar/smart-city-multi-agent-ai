# 🏙️ Smart City Multi-Agent AI Assistant

An Agentic AI-powered Smart City application that helps citizens interact with city services through intelligent multi-agent workflows.

## 📌 Project Overview

The Smart City Multi-Agent AI Assistant is designed to simplify citizen services using Agentic AI.

The system uses a supervisor-based multi-agent architecture to understand user requests and route them to specialized agents for complaint management, complaint tracking, department information, and citizen assistance.

It provides separate interfaces for citizens, staff, and administrators, with authentication and role-based access control.

## 🎯 Key Features

### Citizen Services
- Citizen registration and login.
- Secure complaint registration.
- View personal complaints.
- Track complaint status and history.
- AI-powered assistance.

### Staff Services
- Secure staff login.
- View department-specific complaints.
- Update complaint status.
- Add status remarks.
- View complaint status history.
- Department-level dashboard statistics.

### Admin Services
- Admin authentication.
- City-wide complaint dashboard.
- Department management.
- Staff creation and management.
- Staff activation and deactivation.
- Department activation and deactivation.
- Complaint monitoring.

### AI Capabilities
- Supervisor-based request routing.
- Specialized agents for different services.
- Tool-based database operations.
- Conversation state management using LangGraph.
- Error handling and retry middleware.
- PII masking middleware.

## 🤖 Multi-Agent Architecture

The application uses LangGraph to coordinate specialized agents.

1. **Supervisor Agent:** Analyzes requests and routes them to the appropriate workflow.
2. **Complaint Agent:** Handles complaint-related workflows.
3. **Tracking Agent:** Handles complaint tracking requests.
4. **Department Agent:** Retrieves department information and supports authorized staff status updates.
5. **Information Agent:** Handles general smart city information requests.

The system uses controlled workflows and authenticated APIs for sensitive citizen and staff operations.



```mermaid
flowchart TD
    U["Citizens"] --> CD["Citizen Streamlit Dashboard"]
    S["Staff"] --> SD["Staff Streamlit Dashboard"]
    A["Admin"] --> AD["Admin Streamlit Dashboard"]

    CD --> API["FastAPI Backend"]
    SD --> API
    AD --> API

    API --> AUTH["Authentication & Authorization"]
    AUTH --> DB[("PostgreSQL Database")]

    API --> GRAPH["LangGraph Supervisor"]

    GRAPH --> CA["Complaint Agent"]
    GRAPH --> TA["Tracking Agent"]
    GRAPH --> DA["Department Agent"]
    GRAPH --> IA["Information Agent"]

    CA --> TOOLS["Application Tools"]
    TA --> TOOLS
    DA --> TOOLS
    IA --> TOOLS

    TOOLS --> DB

    GRAPH --> LLM["OpenRouter LLM"]
    LLM --> GRAPH

    API --> MW["Middleware: Logging, PII Protection & Error Handling"]
```


## 🛠️ Technologies Used

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Agentic AI | LangGraph |
| LLM Integration | OpenRouter, LangChain OpenAI |
| Backend | FastAPI |
| Frontend | Streamlit |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Authentication | JWT, Argon2 |
| Data Processing | Pandas |
| API Documentation | Swagger / OpenAPI |

## 🏗️ Project Structure

```text
smart_city_ai/
│
├── app/
│   ├── admin/
│   ├── agents/
│   │   └── middleware/
│   ├── api/
│   ├── auth/
│   ├── core/
│   ├── database/
│   ├── frontend/
│   ├── graphs/
│   └── tools/
│
├── create_admin.py
├── create_staff.py
├── create_tables.py
├── seed_data.py
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd smart_city_ai
```

### 2. Create a virtual environment

```bash
python -m venv myenv
```

### 3. Activate the virtual environment

Windows:

```cmd
myenv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root.

Add your own configuration values for:

- PostgreSQL database connection.
- OpenRouter API key.
- OpenRouter base URL.
- Primary and fallback LLM models.
- JWT secret key.

Never commit your `.env` file or expose API keys and passwords.

### 6. Configure PostgreSQL

Create a PostgreSQL database named:

```sql
CREATE DATABASE smart_city_db;
```

Configure the database connection in `.env`.

### 7. Initialize database tables

```bash
python create_tables.py
```

### 8. Start the FastAPI backend

```bash
uvicorn app.api.main:app --reload
```

Backend:

http://127.0.0.1:8000

Swagger API documentation:

http://127.0.0.1:8000/docs

## 🖥️ Run the Frontend Applications

Open separate terminals for each dashboard.

### Citizen Dashboard

```bash
streamlit run app/frontend/streamlit_app.py
```

### Staff Dashboard

```bash
streamlit run app/frontend/staff_dashboard.py
```

### Admin Dashboard

```bash
streamlit run app/frontend/admin_dashboard.py
```

## 🔐 Security Features

- JWT-based authentication.
- Role-based access control.
- Password hashing using Argon2.
- Citizen-specific complaint access.
- Department-level staff data isolation.
- Active account validation.
- Complaint ownership validation.
- Input validation.
- PII masking middleware.
- Idempotency protection for complaint registration.

## 🧪 Testing

The project includes individual test scripts covering:

- Database connectivity.
- AI service integration.
- Agent workflows.
- Supervisor routing.
- Complaint registration.
- Complaint validation.
- Complaint tracking.
- Conversation memory.
- Idempotency.
- Middleware behavior.
- Department information.
- Status updates.

End-to-end testing was also performed across citizen, staff, and admin dashboards.

## 📊 Example Workflow

1. A citizen logs into the application.
2. The citizen registers a complaint.
3. The complaint is stored in PostgreSQL.
4. Authorized staff from the relevant department view the complaint.
5. Staff update its status and add remarks.
6. The citizen tracks the complaint and views its status history.
7. Administrators monitor complaints through the city-wide dashboard.

## 🚀 Future Enhancements

- Email and SMS notifications.
- Multilingual citizen support.
- Map-based complaint visualization.
- Advanced analytics and reporting.
- Deployment to a cloud platform.

## 👨‍💻 Author

**Ajay Ramkumar**

B.Tech – Electronics and Communication Engineering

Interested in Data Science, Generative AI, and Agentic AI.

## 📄 License

This project is developed for educational and portfolio purposes.


## Application Screenshots

### Citizen Dashboard
![Citizen Dashboard](docs/screenshots/citizen_dashboard.png)

### Staff Dashboard
![Staff Dashboard](docs/screenshots/staff_dashboard.png)

### Admin Dashboard
![Admin Dashboard](docs/screenshots/admin_dashboard.png)


## Project Highlights

- **Multi-Agent Architecture:** Uses LangGraph Supervisor to coordinate specialized agents.
- **Citizen Services:** Supports citizen registration, login, complaint submission and complaint tracking.
- **Staff Management:** Allows authorized staff to view department complaints and update complaint statuses.
- **Admin Management:** Supports staff and department management with city-wide monitoring.
- **Database Integration:** Uses PostgreSQL and SQLAlchemy for persistent data storage.
- **Authentication:** Implements JWT-based authentication and role-based access control.
- **AI Integration:** Uses OpenRouter to connect with language models.
- **Middleware:** Includes logging, PII protection, error handling and tool retry mechanisms.
- **Interactive Dashboards:** Provides separate Streamlit interfaces for citizens, staff and administrators.



## API Documentation

The backend provides REST APIs through FastAPI.

Interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

### General APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/health` | Check API health |
| POST | `/chat` | Interact with the AI assistant |

### Citizen APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/citizen/register` | Register a citizen |
| POST | `/citizen/login` | Citizen login |
| GET | `/citizen/me` | Get logged-in citizen details |
| POST | `/citizen/complaints` | Register a complaint |
| GET | `/citizen/complaints` | View personal complaints |
| GET | `/citizen/complaints/{complaint_number}` | Track a complaint |

### Staff APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/staff/login` | Staff login |
| GET | `/staff/me` | Get staff profile |
| GET | `/staff/complaints` | View department complaints |
| GET | `/staff/complaints/{complaint_number}/history` | View complaint history |
| PUT | `/staff/complaints/status` | Update complaint status |
| GET | `/staff/dashboard/stats` | View department statistics |

### Admin APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/admin/login` | Admin login |
| GET | `/admin/me` | Get admin profile |
| GET | `/admin/dashboard/stats` | View city-wide statistics |
| GET | `/admin/departments` | View departments |
| POST | `/admin/departments` | Create department |
| PUT | `/admin/departments/{department_id}` | Update department |
| PATCH | `/admin/departments/{department_id}/status` | Activate or deactivate department |
| GET | `/admin/staff` | View staff |
| POST | `/admin/staff` | Create staff account |
| PUT | `/admin/staff/{staff_id}` | Update staff details |
| PATCH | `/admin/staff/{staff_id}/status` | Activate or deactivate staff |
| GET | `/admin/complaints` | View city-wide complaints |
