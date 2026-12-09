import os
from flask import Flask, send_from_directory, abort

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Security: Taaki koi browser se tumhara backend code ya config na dekh sake
BLOCKED_EXTENSIONS = {'.py', '.pyc', '.env', '.txt', '.yml', '.yaml'}
BLOCKED_FILES = {'Procfile', 'Dockerfile', 'requirements.txt', 'runtime.txt'}

@app.route('/')
def serve_index():
    return send_from_directory(BASE_DIR, 'index.html')

@app.route('/<path:req_path>')
def serve_files(req_path):
    # Hidden files/folders (.git, .env) ko block karo
    if any(part.startswith('.') for part in req_path.split('/')):
        abort(403)

    # Clean URLs: /index -> index.html, /contact -> contact.html
    if not os.path.splitext(req_path)[1]:
        html_candidate = f"{req_path}.html"
        if os.path.isfile(os.path.join(BASE_DIR, html_candidate)):
            return send_from_directory(BASE_DIR, html_candidate)

    # Direct files: CSS, JS, images, ya direct .html
    full_path = os.path.join(BASE_DIR, req_path)
    if os.path.isfile(full_path):
        filename = os.path.basename(req_path)
        ext = os.path.splitext(filename)[1].lower()
        if filename in BLOCKED_FILES or ext in BLOCKED_EXTENSIONS:
            abort(403)
        return send_from_directory(BASE_DIR, req_path)

    # Agar root mein 404.html hai toh woh dikhao, warna default 404
    if os.path.isfile(os.path.join(BASE_DIR, '404.html')):
        return send_from_directory(BASE_DIR, '404.html'), 404
    abort(404)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)