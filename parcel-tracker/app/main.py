from flask import Flask, jsonify, request
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import time

app = Flask(__name__)

# In-memory parcel store
parcels = {}

# Define metrics
REQUEST_COUNT = Counter(
    'parcel_tracker_requests_total',
    'Total number of requests',
    ['method', 'endpoint', 'status']
)

REQUEST_LATENCY = Histogram(
    'parcel_tracker_request_duration_seconds',
    'Request latency in seconds',
    ['endpoint']
)

PARCEL_STATUS_COUNT = Counter(
    'parcel_tracker_status_updates_total',
    'Total number of status updates',
    ['status']
)

@app.route('/parcel', methods=['POST'])
def create_parcel():
    start = time.time()
    data = request.get_json()
    parcel_id = data['id']
    parcels[parcel_id] = {
        'id': parcel_id,
        'description': data.get('description', ''),
        'status': 'RECEIVED'
    }
    REQUEST_COUNT.labels(method='POST', endpoint='/parcel', status='201').inc()
    REQUEST_LATENCY.labels(endpoint='/parcel').observe(time.time() - start)
    return jsonify(parcels[parcel_id]), 201

@app.route('/parcel/<parcel_id>', methods=['GET'])
def get_parcel(parcel_id):
    start = time.time()
    parcel = parcels.get(parcel_id)
    if not parcel:
        REQUEST_COUNT.labels(method='GET', endpoint='/parcel', status='404').inc()
        return jsonify({'error': 'Parcel not found'}), 404
    REQUEST_COUNT.labels(method='GET', endpoint='/parcel', status='200').inc()
    REQUEST_LATENCY.labels(endpoint='/parcel').observe(time.time() - start)
    return jsonify(parcel)

@app.route('/parcel/<parcel_id>/status', methods=['PUT'])
def update_status(parcel_id):
    start = time.time()
    parcel = parcels.get(parcel_id)
    if not parcel:
        REQUEST_COUNT.labels(method='PUT', endpoint='/parcel/status', status='404').inc()
        return jsonify({'error': 'Parcel not found'}), 404
    valid_statuses = ['RECEIVED', 'IN_TRANSIT', 'SORTED', 'OUT_FOR_DELIVERY', 'DELIVERED']
    new_status = request.get_json().get('status')
    if new_status not in valid_statuses:
        REQUEST_COUNT.labels(method='PUT', endpoint='/parcel/status', status='400').inc()
        return jsonify({'error': f'Invalid status. Must be one of {valid_statuses}'}), 400
    parcels[parcel_id]['status'] = new_status
    PARCEL_STATUS_COUNT.labels(status=new_status).inc()
    REQUEST_COUNT.labels(method='PUT', endpoint='/parcel/status', status='200').inc()
    REQUEST_LATENCY.labels(endpoint='/parcel/status').observe(time.time() - start)
    return jsonify(parcels[parcel_id])

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'})

@app.route('/metrics', methods=['GET'])
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)