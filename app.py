"""
Web interface for Smart Waste Collection Planner.
This file starts a Flask server and opens the UI in the default browser.
"""

import os
import webbrowser
from threading import Timer
from flask import Flask, render_template, request
from agent import create_waste_agent, run_agent_query

app = Flask(__name__)

# Initialize the agent once
agent = create_waste_agent()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/favicon.ico')
def favicon():
    return ('', 204)

@app.route('/ask', methods=['POST'])
def ask():
    user_input = request.form.get('user_input', '').strip()
    if not user_input:
        return render_template('index.html', error='Please enter a question or request.')

    response = run_agent_query(agent, user_input)
    output = response.get('output', '')
    error = None
    if not response.get('success'):
        error = response.get('error') or 'Unable to generate a response.'

    return render_template('index.html', user_input=user_input, output=output, error=error)

def open_browser():
    webbrowser.open_new('http://127.0.0.1:5000/')

if __name__ == '__main__':
    Timer(1, open_browser).start()
    app.run(host='127.0.0.1', port=5000, debug=False)
