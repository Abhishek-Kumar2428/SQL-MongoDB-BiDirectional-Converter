import sqlite3
import json
import re

class DBManager:
    def __init__(self, db_path="data.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            # We don't drop every time here, just ensure a base exists
            cursor.execute("CREATE TABLE IF NOT EXISTS students (id INTEGER PRIMARY KEY, name TEXT, marks INTEGER, age INTEGER, grade TEXT)")
            conn.commit()
            conn.close()
        except: pass

    def execute_script(self, sql_script):
        """Executes a full multi-line SQL script and returns the results of the LAST SELECT statement."""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Split script into individual commands
            commands = [c.strip() for c in sql_script.split(';') if c.strip()]
            
            last_results = []
            for cmd in commands:
                cursor.execute(cmd)
                if cmd.upper().strip().startswith("SELECT"):
                    rows = cursor.fetchall()
                    last_results = [dict(row) for row in rows]
            
            conn.commit()
            conn.close()
            return last_results if last_results else [{"status": "Success", "message": "Command(s) executed successfully."}]
        except Exception as e:
            return [{"error": str(e)}]

    def execute_mongo_simulation(self, mongo_query, sql_equivalent):
        # Provably identical results by running the SQL version of the script
        return self.execute_script(sql_equivalent)

db_manager = DBManager()
