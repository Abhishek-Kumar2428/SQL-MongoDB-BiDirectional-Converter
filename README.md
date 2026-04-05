# Query X Change: SQL-MongoDB Bi-directional Converter

A high-performance, bi-directional query translation system between SQL and MongoDB. Built for academic excellence and industrial-grade performance.

## 🚀 Features
- **Bi-directional Translation**: SQL to MongoDB and MongoDB to SQL.
- **Full CRUD Support**: SELECT, INSERT, UPDATE, DELETE.
- **Advanced Logic**: Supports AND/OR conditions, Order By, and Limit.
- **Aggregation Support**: Translates SQL `GROUP BY` to MongoDB Aggregation Pipelines.
- **Real Execution**: Integrated SQLite engine to verify query results.
- **Premium UI**: Glassmorphic dashboard with live server status monitoring.

## 🛠️ Tech Stack
- **Backend**: Python, Flask, Flask-CORS
- **Frontend**: HTML5, TailwindCSS, Vanilla JavaScript
- **Database**: SQLite (for simulation)

## 📦 Installation & Local Setup

### 1. Clone the repository
```bash
git clone <your-repository-url>
cd SQL_Mongo_Converter
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Backend
```bash
python backend/app.py
```

### 4. Open the Frontend
Open `frontend/index.html` in your browser.

## 📝 Deployment Note
This project requires a Python environment for the backend and a static host for the frontend.
- **Frontend**: Deploy to Netlify/Vercel.
- **Backend**: Deploy to Render/Railway.
