# 🚛 Smart Waste Management System# Smart Waste Management (Software-Only MVP)



A comprehensive smart waste collection system that uses **CVRP (Capacitated Vehicle Routing Problem)** optimization to efficiently route multiple waste collection vehicles. The system features real-time bin status monitoring, route optimization, and role-based access control for users and administrators.Simulates sensor-filled dustbins in Hyderabad, computes an optimized pickup route (TSP) for a GHMC van, and visualizes everything on a map.



![Smart Waste Management](https://img.shields.io/badge/Python-3.10+-blue.svg)## 1) Prereqs

![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)- Python 3.10 or 3.11 (recommended)

![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)- pip

![OR-Tools](https://img.shields.io/badge/OR--Tools-CVRP-orange.svg)

## 2) Setup

## 🌟 Features```bash

# clone or create the folder then:

### Core Functionalitycd smart-waste

- **Multi-Vehicle Route Optimization**: CVRP algorithm optimizes routes for multiple collection vehicles with capacity constraints

- **Real-time Bin Monitoring**: Track bin status (FULL/EMPTY) across the city# (optional) create venv

- **Interactive Map Visualization**: Folium-based maps showing bin locations, vehicle routes, and depotpython -m venv .venv

- **ETA Calculation**: Estimated time of arrival for waste collection per bin# Windows

- **Distance Optimization**: Minimizes total collection distance using Geopy and OR-Tools.venv\Scripts\activate

# macOS/Linux

### User Managementsource .venv/bin/activate

- **Role-Based Access Control**: Separate interfaces for regular users and administrators

- **Secure Authentication**: SHA-256 hashed passwords stored in SQLite database# install deps

- **User Dashboard**: Users can report full bins and check ETAs for their specific binpip install -r requirements.txt

- **Admin Dashboard**: Full system control with bin management and route allocation

### Technical Highlights
- **FastAPI Backend**: High-performance REST API with automatic documentation
- **Streamlit Frontend**: Modern, responsive UI with real-time updates
- **Database Integration**: SQLite for user credentials and session management
- **Modular Architecture**: Separate backend and frontend with clean API boundaries

## 📁 Project Structure

```
smart-waste/
├── backend/
│   └── main.py              # FastAPI server with CVRP optimization
├── dashboard/
│   └── dashboard.py         # Streamlit web interface
├── db_setup.py              # Database initialization script
├── run.py                   # Unified launcher for backend + frontend
├── requirements.txt         # Python dependencies
├── users.db                 # SQLite database (auto-generated)
└── README.md               # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.10 or 3.11 (recommended)
- pip package manager
- Git (for cloning the repository)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Manvita22/SmartWasteManagementSystem.git
cd SmartWasteManagementSystem
```

2. **Create a virtual environment (recommended)**
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Initialize the database**
```bash
python db_setup.py
```

This creates `users.db` with default credentials:
- **Admin**: Username `admin`, Password `admin123`
- **Users**: Bin IDs `1-10`, Password `user123`

### Running the Application

**Option 1: Run Everything at Once** (Recommended)
```bash
python run.py
```
This starts both the FastAPI backend (port 8000) and Streamlit dashboard (port 8502).

**Option 2: Run Separately**
```bash
# Terminal 1 - Backend
cd backend
python main.py

# Terminal 2 - Dashboard
cd dashboard
streamlit run dashboard.py
```

### Access the Application
- **Dashboard**: http://localhost:8502
- **API Documentation**: http://localhost:8000/docs
- **API Base**: http://localhost:8000

## 🔑 Default Credentials

### Admin Login
- **Username**: `admin`
- **Password**: `admin123`

### User Login
- **Bin ID**: `1` (or any number from 1-10)
- **Password**: `user123`

## 📖 Usage Guide

### For Users
1. Login with your Bin ID and password
2. Select "User" page from the dropdown
3. Report when your bin is full
4. Check ETA for collection
5. View your bin status on the Overview page

### For Administrators
1. Login with admin credentials
2. **Overview Page**: View all bins, monitor system status
3. **Admin Page**: 
   - See all full bins
   - Monitor van status (FREE/BUSY)
   - Allocate optimized routes to free vans
4. Mark bins as FULL or EMPTY manually
5. Simulate sensor updates with the "Randomize statuses" button

## 🛠️ Technology Stack

### Backend
- **FastAPI**: Modern, fast web framework for building APIs
- **OR-Tools**: Google's optimization toolkit for CVRP
- **Geopy**: Geographic distance calculations
- **Uvicorn**: ASGI server for FastAPI

### Frontend
- **Streamlit**: Interactive web app framework
- **Folium**: Interactive map visualization
- **Pandas**: Data manipulation

### Database
- **SQLite**: Lightweight database for user credentials

### Key Algorithms
- **CVRP (Capacitated Vehicle Routing Problem)**: Optimizes routes for multiple vehicles with capacity constraints
- **SHA-256 Hashing**: Secure password storage

## 🗺️ System Architecture

```
┌─────────────┐         HTTP          ┌──────────────┐
│  Streamlit  │ ◄──────────────────► │   FastAPI    │
│  Dashboard  │    REST API Calls     │   Backend    │
└─────────────┘                       └──────────────┘
       │                                      │
       │                                      │
       ▼                                      ▼
┌─────────────┐                       ┌──────────────┐
│   SQLite    │                       │  OR-Tools    │
│   Database  │                       │  CVRP Solver │
└─────────────┘                       └──────────────┘
```

## 📊 API Endpoints

- `GET /` - System information and depot location
- `GET /bins` - List all bins with status
- `GET /full-bins` - List only full bins
- `GET /vans` - List all vans with status and routes
- `GET /route` - Get optimized collection route
- `GET /eta/{bin_id}` - Get ETA for specific bin
- `POST /update-bin` - Update bin status
- `POST /allocate` - Allocate routes to free vans
- `POST /seed` - Randomize bin statuses (testing)

## 🔧 Configuration

### Backend Configuration (backend/main.py)
- Number of bins: 10 (configurable)
- Number of vans: 3 (configurable)
- Van capacity: 5 bins per van
- Depot location: Hyderabad (17.385044, 78.486671)

### Frontend Configuration (dashboard/dashboard.py)
- API URL: `http://127.0.0.1:8000` (hardcoded)
- Auto-refresh on data updates
- Map zoom level: 13

## 🧪 Testing

### Test the API
```bash
# Check system status
curl http://localhost:8000/

# Get all bins
curl http://localhost:8000/bins

# Get optimized route
curl http://localhost:8000/route
```

### Test the CVRP Optimizer
```bash
python cvrp_optimizer.py
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is open source and available under the MIT License.

## 👥 Authors

- **Manvita** - [GitHub Profile](https://github.com/Manvita22)

## 🙏 Acknowledgments

- Google OR-Tools for CVRP optimization
- Streamlit for the amazing web framework
- FastAPI for the high-performance backend
- OpenStreetMap for map tiles via Folium

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

**Made with ❤️ for smarter waste management**
