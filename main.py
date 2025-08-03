
from flask import Flask, request, jsonify, redirect
from storage import url_store, generate_code, is_valid_url
from datetime import datetime

app = Flask(__name__)

@app.route('/api/shorten', methods=['POST'])
def shorten_url():
    data = request.get_json()
    long_url = data.get('url')
    if not is_valid_url(long_url):
        return jsonify({'error': 'Invalid URL'}), 400

    short_code = generate_code()
    url_store[short_code] = {
        'url': long_url,
        'clicks': 0,
        'created_at': datetime.utcnow()
    }
    return jsonify({'short_code': short_code, 'short_url': f'http://localhost:5000/{short_code}'})

@app.route('/<short_code>')
def redirect_to_url(short_code):
    entry = url_store.get(short_code)
    if not entry:
        return jsonify({'error': 'Short code not found'}), 404

    entry['clicks'] += 1
    return redirect(entry['url'])

@app.route('/api/stats/<short_code>')
def get_stats(short_code):
    entry = url_store.get(short_code)
    if not entry:
        return jsonify({'error': 'Short code not found'}), 404

    return jsonify({
        'url': entry['url'],
        'clicks': entry['clicks'],
        'created_at': entry['created_at'].isoformat()
    })

@app.route('/')
def health_check():
    return jsonify({'status': 'OK'})
