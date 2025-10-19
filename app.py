"""
Flask Web Application for Mock Driver's License Generator
"""

import os
import base64
from datetime import datetime
from io import BytesIO
from flask import Flask, render_template, request, send_file, jsonify, session
from PIL import Image
from werkzeug.utils import secure_filename
import bleach

from main import generate_dl_image, image_to_bytes

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB max upload

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
RATE_LIMIT = 5  # Max requests per session


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def check_rate_limit():
    """Simple session-based rate limiting"""
    if 'request_count' not in session:
        session['request_count'] = 0
        session['reset_time'] = datetime.now().timestamp()
    
    # Reset counter if an hour has passed
    if datetime.now().timestamp() - session['reset_time'] > 3600:
        session['request_count'] = 0
        session['reset_time'] = datetime.now().timestamp()
    
    session['request_count'] += 1
    return session['request_count'] <= RATE_LIMIT


def sanitize_input(text):
    """Sanitize user input"""
    if not text:
        return ''
    return bleach.clean(text, tags=[], strip=True)


@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate():
    """Generate driver's license image"""
    try:
        # Check rate limit
        if not check_rate_limit():
            return jsonify({
                'error': 'Rate limit exceeded. Maximum 5 requests per hour.'
            }), 429
        
        # Get and sanitize form data
        data = {
            'full_name': sanitize_input(request.form.get('full_name', '')),
            'dob': sanitize_input(request.form.get('dob', '')),
            'address': sanitize_input(request.form.get('address', '')),
            'dl_number': sanitize_input(request.form.get('dl_number', '')),
            'issue_date': sanitize_input(request.form.get('issue_date', '')),
            'exp_date': sanitize_input(request.form.get('exp_date', '')),
            'signature': sanitize_input(request.form.get('signature', '')),
            'state': sanitize_input(request.form.get('state', 'CA')),
            'watermark': request.form.get('watermark', 'true').lower() == 'true'
        }
        
        # Validate required field
        if not data['full_name']:
            return jsonify({'error': 'Full name is required'}), 400
        
        # Validate DOB if provided
        if data['dob']:
            try:
                dob = datetime.strptime(data['dob'], '%Y-%m-%d')
                age = (datetime.now() - dob).days / 365.25
                if age < 16 or age > 120:
                    return jsonify({'error': 'Invalid date of birth'}), 400
            except ValueError:
                return jsonify({'error': 'Invalid date format for DOB'}), 400
        
        # Handle photo upload
        photo = None
        if 'photo' in request.files:
            file = request.files['photo']
            if file and file.filename and allowed_file(file.filename):
                try:
                    photo = Image.open(file.stream)
                    # Convert to RGB if necessary
                    if photo.mode != 'RGB':
                        photo = photo.convert('RGB')
                except Exception as e:
                    return jsonify({'error': f'Invalid image file: {str(e)}'}), 400
        
        # Generate image
        img = generate_dl_image(data, photo)
        
        # Convert to base64 for preview
        img_io = image_to_bytes(img)
        img_base64 = base64.b64encode(img_io.getvalue()).decode('utf-8')
        
        return jsonify({
            'success': True,
            'image': f'data:image/png;base64,{img_base64}',
            'message': 'Driver license generated successfully'
        })
    
    except Exception as e:
        app.logger.error(f'Error generating DL: {str(e)}')
        return jsonify({'error': f'Error generating license: {str(e)}'}), 500


@app.route('/download', methods=['POST'])
def download():
    """Download generated driver's license"""
    try:
        # Get data from request
        data = request.get_json()
        
        license_data = {
            'full_name': sanitize_input(data.get('full_name', '')),
            'dob': sanitize_input(data.get('dob', '')),
            'address': sanitize_input(data.get('address', '')),
            'dl_number': sanitize_input(data.get('dl_number', '')),
            'issue_date': sanitize_input(data.get('issue_date', '')),
            'exp_date': sanitize_input(data.get('exp_date', '')),
            'signature': sanitize_input(data.get('signature', '')),
            'state': sanitize_input(data.get('state', 'CA')),
            'watermark': data.get('watermark', True)
        }
        
        # Generate image
        img = generate_dl_image(license_data)
        
        # Create filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'mock_dl_{timestamp}.png'
        
        # Convert to bytes
        img_io = image_to_bytes(img)
        
        return send_file(
            img_io,
            mimetype='image/png',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        app.logger.error(f'Error downloading DL: {str(e)}')
        return jsonify({'error': f'Error downloading license: {str(e)}'}), 500


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})


if __name__ == '__main__':
    # For local development
    app.run(host='0.0.0.0', port=5000, debug=True)
