# HydroVision – AI Microplastic Detection System

An AI-powered web application that simulates detection of microplastics from uploaded microscope images of water samples.

## 🏗️ Architecture

```
User uploads image → React frontend → Flask API →
OpenCV image processing → Detection results returned →
React dashboard displays contamination report
```

## 📁 Project Structure

```
hydrovision/
├── frontend/          # React (Vite) application
├── backend/           # Flask API + OpenCV processing
│   ├── app.py
│   └── requirements.txt
├── tests/
│   ├── backend_tests/ # pytest test files
│   └── logs/          # Detection & test logs
├── frontend.bat       # Start frontend only
├── backend.bat        # Start backend only
├── hydrovision.bat    # Start both servers
└── README.md
```

## 🚀 Quick Start

### One-Click Launch

Double-click **`hydrovision.bat`** to start both servers simultaneously.

- Frontend: [http://localhost:5173](http://localhost:5173)
- Backend: [http://localhost:5000](http://localhost:5000)

### Manual Setup

#### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate      # Windows
pip install -r requirements.txt
python app.py
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

## 🔬 How It Works

1. Upload a microscope image of a water sample
2. Click **Analyze**
3. The backend processes the image using OpenCV:
   - Converts to grayscale
   - Applies Gaussian blur
   - Thresholds the image
   - Detects contours (simulated microplastic particles)
4. Results are displayed on a dashboard:
   - **Particles Detected** – count of contours found
   - **Contamination Level** – Low (0–10) / Moderate (11–25) / High (26+)
   - **Water Safety** – Safe / Needs Testing / Unsafe
5. Detected particles are circled on the image overlay

## 🧪 Running Tests

```bash
# From project root
pip install pytest opencv-python numpy flask flask-cors
python -m pytest tests/backend_tests/ -v
```

Test results are logged to `tests/logs/test_history.log`.

## 📝 Logging

Every analysis run is logged to `tests/logs/detection_log.txt`:

```
2026-03-05 22:10:15 | sample1.jpg | 18 | Moderate
```

## 🛠️ Tech Stack

| Layer            | Technology          |
|------------------|---------------------|
| Frontend         | React + Vite        |
| Backend          | Python Flask        |
| Image Processing | OpenCV + NumPy      |
| HTTP Client      | Axios               |
| Testing          | pytest              |
| Logging          | Python logging      |
