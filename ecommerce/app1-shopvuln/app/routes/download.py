import os
from flask import Blueprint, request, send_file, session, redirect, flash

download_bp = Blueprint('download', __name__)

# Create a sample files directory with a secret file
FILES_DIR = os.path.join(os.path.dirname(__file__), '..', 'static', 'files')

@download_bp.route('/download')
def download():
    if 'user_id' not in session:
        flash('Please login to download files.', 'warning')
        return redirect('/login')

    filename = request.args.get('file', '')

    if not filename:
        return "No file specified", 400

    # Vulnerability: Path Traversal - no sanitization of filename
    file_path = os.path.join(FILES_DIR, filename)

    try:
        return send_file(file_path, as_attachment=True)
    except Exception as e:
        return f"File not found: {filename}", 404