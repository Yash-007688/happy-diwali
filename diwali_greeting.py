from flask import Flask, send_from_directory
import os

app = Flask(__name__, static_folder='.', static_url_path='')


@app.route('/')
def index():
    # serve the existing index.html in the project root
    return send_from_directory('.', 'index.html')


@app.route('/<path:path>')
def static_proxy(path):
    # serve static files (css, js, images) from project root
    return send_from_directory('.', path)


if __name__ == '__main__':
    # use 0.0.0.0 so it's reachable from other devices if needed
    app.run(host='0.0.0.0', port=5000, debug=True)
