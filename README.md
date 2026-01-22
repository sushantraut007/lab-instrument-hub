# Lab Instrument Integration Hub

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-blue.svg)](https://react.dev)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A production-ready platform for integrating, monitoring, and managing laboratory instruments with real-time data streaming, alerting, and visualization.

![Dashboard Preview](docs/images/dashboard.png)

## Features

### 🔬 Instrument Integration
- **Multi-instrument support**: Freezers, PCR, Balances, pH Meters, Spectrophotometers
- **Multiple connection types**: Serial, TCP/IP, File-based, API, Simulator
- **Real-time data collection**: Continuous monitoring with configurable intervals
- **Data parsing**: Support for various instrument data formats

### 📊 Real-time Monitoring
- **Live dashboard**: WebSocket-powered real-time updates
- **Interactive charts**: Historical data visualization with Recharts
- **Status overview**: At-a-glance instrument health monitoring
- **Reading history**: Query and export historical data

### 🚨 Alerting System
- **Threshold-based alerts**: Configure min/max limits per instrument
- **Severity levels**: Info, Warning, Error, Critical
- **Alert lifecycle**: Active → Acknowledged → Resolved
- **Real-time notifications**: Instant WebSocket alerts

### 🔐 Security
- **JWT authentication**: Secure token-based auth
- **Role-based access**: Admin, Operator, Viewer roles
- **API documentation**: Interactive Swagger/OpenAPI docs

## Tech Stack

### Backend
- **FastAPI** - Modern async Python web framework
- **SQLAlchemy** - ORM with PostgreSQL
- **WebSockets** - Real-time data streaming
- **Pydantic** - Data validation
- **pytest** - Testing framework

### Frontend
- **React 18** - UI library with TypeScript
- **TailwindCSS** - Utility-first styling
- **React Query** - Server state management
- **Recharts** - Data visualization
- **React Router** - Client-side routing

### Infrastructure
- **PostgreSQL** - Primary database
- **Docker** - Containerization
- **Nginx** - Reverse proxy

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+ (for local development)
- Node.js 20+ (for local development)

### Using Docker (Recommended)

```bash
# Clone the repository
git clone https://github.com/sushantraut007/lab-instrument-hub.git
cd lab-instrument-hub

# Start all services
docker-compose up -d

# Access the application
# Frontend: http://localhost
# API Docs: http://localhost:8000/docs
```

### Local Development

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/instrument_hub"
export SECRET_KEY="your-secret-key"

# Run the server
uvicorn app.main:app --reload
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

## API Documentation

Once running, access the interactive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/login | User authentication |
| GET | /api/instruments | List all instruments |
| POST | /api/instruments | Create new instrument |
| GET | /api/instruments/{id} | Get instrument details |
| POST | /api/instruments/{id}/start | Start data collection |
| GET | /api/readings | List readings |
| GET | /api/alerts | List alerts |
| WS | /api/ws/live | Real-time data stream |

## Project Structure

```
lab-instrument-hub/
├── backend/
│   ├── app/
│   │   ├── api/           # API routes
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   ├── simulators/    # Instrument simulators
│   │   └── utils/         # Utilities
│   ├── tests/             # Backend tests
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/    # Reusable components
│   │   ├── contexts/      # React contexts
│   │   ├── pages/         # Page components
│   │   └── services/      # API services
│   ├── package.json
│   └── Dockerfile
├── docs/                  # Documentation
├── docker-compose.yml
└── README.md
```

## Instrument Simulators

For testing and demonstration, the application includes realistic simulators:

| Simulator | Description |
|-----------|-------------|
| **Freezer** | Ultra-low temperature (-80°C) with door events |
| **PCR** | Thermal cycler with cycle progression |
| **Balance** | Analytical balance with stability |
| **pH Meter** | pH readings with temperature compensation |
| **Spectrophotometer** | UV-Vis absorbance and spectra |

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| DATABASE_URL | postgresql://... | Database connection string |
| SECRET_KEY | (required) | JWT signing key |
| CORS_ORIGINS | localhost | Allowed CORS origins |
| POLLING_INTERVAL_SECONDS | 5 | Data collection interval |
| DATA_RETENTION_DAYS | 90 | Historical data retention |

### Instrument Thresholds

Configure alert thresholds per instrument:

```json
{
  "temperature": {
    "min": -85,
    "max": -75
  }
}
```

## Testing

```bash
# Backend tests
cd backend
pytest -v

# With coverage
pytest --cov=app tests/
```

## Roadmap

- [ ] Email/SMS notifications
- [ ] Data export (CSV, Excel)
- [ ] Scheduled reports
- [ ] Instrument calibration tracking
- [ ] Multi-tenant support
- [ ] Mobile app

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

**Sushant Raut**
- GitHub: [@sushantraut007](https://github.com/sushantraut007)

---

Built with ❤️ for the LIMS community
