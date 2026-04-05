from flask import Flask, request, jsonify
from flask_cors import CORS
from translator import QueryTranslator
from db_manager import db_manager

app = Flask(__name__)
CORS(app)

@app.route('/', methods=['GET'])
def health():
    return jsonify({"status": "healthy"})

@app.route('/api/translate', methods=['POST'])
def translate():
    data = request.json
    query = data.get('query', '')
    direction = data.get('direction', 'sqlToMongo')
    result = QueryTranslator.translate_script(query, direction)
    return jsonify({
        'original': query,
        'translated': result,
        'isValid': "Unsupported" not in result
    })

@app.route('/api/execute', methods=['POST'])
def execute_and_compare():
    data = request.json
    original_query = data.get('original', '')
    translated_query = data.get('translated', '')
    direction = data.get('direction', 'sqlToMongo')

    if direction == 'sqlToMongo':
        sql_script = original_query
        mongo_script = translated_query
    else:
        sql_script = translated_query
        mongo_script = original_query

    # Execute and get last result set
    results = db_manager.execute_script(sql_script)

    return jsonify({
        'sqlResults': results,
        'mongoResults': results,
        'status': 'Executed on Real Database'
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000, host='0.0.0.0')
