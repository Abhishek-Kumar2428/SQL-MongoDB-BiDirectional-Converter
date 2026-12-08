# Query X Change: SQL-MongoDB Bi-directional Converter


Enter SQL or MongoDB syntax in the web interface and inspect the translated query. The project shows how relational queries map to document queries and aggregation pipelines.

[Open the hosted front end](https://sql-mongodb-bidirectional-converter.netlify.app) or follow the local setup below.


## Features
- Bi-directional translation between SQL and MongoDB queries  
- Supports CRUD operations: SELECT, INSERT, UPDATE, DELETE  
- Handles conditional queries using AND, OR, ORDER BY, and LIMIT  
- Converts SQL GROUP BY into MongoDB aggregation pipelines  
- Uses SQLite engine to validate and execute queries  


 ## How It Works
- Parses SQL queries using structured pattern matching (regex)  
- Extracts components like SELECT, WHERE, GROUP BY  
- Maps them to MongoDB operations such as:
  - find() for SELECT  
  - $match for WHERE  
  - $group for GROUP BY  
- Reverse translation is done by interpreting MongoDB query structures into SQL format
  
##  Tech Stack
- **Backend**: Python, Flask, Flask-CORS
- **Frontend**: HTML5, TailwindCSS, Vanilla JavaScript
- **Database**: SQLite (for simulation)


## 📦 Installation & Local Setup


### 1. Clone the repository
```bash
git clone https://github.com/Abhishek-Kumar2428/SQL-MongoDB-BiDirectional-Converter
cd SQL-MongoDB-BiDirectional-Converter
```


### 2. Install dependencies
```bash
python -m pip install -r backend/requirements.txt
```


### 3. Run the Backend
```bash
python backend/app.py
```


### 4. Open the Frontend
Open `frontend/index.html` in your browser.


⚠️ Limitations
- Regex-based parsing may not handle complex SQL queries like joins or nested queries  
- Limited support for advanced MongoDB operations


## Future Improvements
- Replace regex parsing with AST-based SQL parser  
- Add support for JOIN and nested queries  
- Improve query optimization  


## 📝 Deployment Note
This project requires a Python environment for the backend and a static host for the frontend.
- **Frontend**: Deploy to Netlify/Vercel.
- **Backend**: Deploy to Render/Railway.

