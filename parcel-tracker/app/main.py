from flask import Flask, jsonify, request

app = Flask(__name__)

# In-memory parcel store (simple dict, no database needed yet)
parcels = {}

@app.route('/parcel', methods=['POST'])
def create_parcel():
    data = request.get_json()
    parcel_id = data['id']
    parcels[parcel_id] = {
        'id': parcel_id,
        'description': data.get('description', ''),
        'status': 'RECEIVED'
    }
    return jsonify(parcels[parcel_id]), 201

@app.route('/parcel/<parcel_id>', methods=['GET'])
def get_parcel(parcel_id):
    parcel = parcels.get(parcel_id)
    if not parcel:
        return jsonify({'error': 'Parcel not found'}), 404
    return jsonify(parcel)

@app.route('/parcel/<parcel_id>/status', methods=['PUT'])
def update_status(parcel_id):
    parcel = parcels.get(parcel_id)
    if not parcel:
        return jsonify({'error': 'Parcel not found'}), 404
    valid_statuses = ['RECEIVED', 'IN_TRANSIT', 'SORTED', 'OUT_FOR_DELIVERY', 'DELIVERED']
    new_status = request.get_json().get('status')
    if new_status not in valid_statuses:
        return jsonify({'error': f'Invalid status. Must be one of {valid_statuses}'}), 400
    parcels[parcel_id]['status'] = new_status
    return jsonify(parcels[parcel_id])

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)