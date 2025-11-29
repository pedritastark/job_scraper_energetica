from flask import Flask, render_template, jsonify
import pandas as pd
import os

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/jobs')
def get_jobs():
    try:
        # Read the CSV file from the parent directory
        csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'jobs.csv')
        if not os.path.exists(csv_path):
            return jsonify([])
        
        df = pd.read_csv(csv_path)
        # Replace NaN with empty string/None for JSON serialization
        df = df.fillna('')
        return jsonify(df.to_dict(orient='records'))
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
