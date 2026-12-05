from flask import Flask, request, jsonify
import logging
import sys
import json
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_record = {
            "level": record.levelname,
            "message": record.getMessage(),
            "time": self.formatTime(record, self.datefmt)
        }
        return json.dumps(log_record)

logger = logging.getLogger("unit_converter")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
logger.addHandler(handler)

REQUEST_COUNT = Counter('app_requests_total', 'Total number of requests', ['method', 'endpoint', 'status'])

@app.route('/health', methods=['GET'])
def health():
    logger.info("Health check endpoint was called")
    REQUEST_COUNT.labels(method='GET', endpoint='/health', status='200').inc()
    return jsonify({"status": "UP", "message": "Application is healthy"}), 200

@app.route('/convert', methods=['GET'])
def convert():
    try:
        value = float(request.args.get('value', 0))
        from_unit = request.args.get('from_unit', 'kg')
        to_unit = request.args.get('to_unit', 'lb')
        
        if from_unit == 'kg' and to_unit == 'lb':
            result = value * 2.20462
        elif from_unit == 'lb' and to_unit == 'kg':
            result = value / 2.20462
        else:
            logger.warning(f"Unsupported conversion attempted: {from_unit} to {to_unit}")
            REQUEST_COUNT.labels(method='GET', endpoint='/convert', status='400').inc()
            return jsonify({"error": "Unsupported conversion. Use kg/lb."}), 400

        logger.info(f"Converted {value} from {from_unit} to {to_unit}")
        REQUEST_COUNT.labels(method='GET', endpoint='/convert', status='200').inc()
        return jsonify({"result": round(result, 2), "unit": to_unit}), 200
        
    except Exception as e:
        logger.error(f"Error occurred: {str(e)}")
        REQUEST_COUNT.labels(method='GET', endpoint='/convert', status='500').inc()
        return jsonify({"error": "Internal server error"}), 500

@app.route('/metrics', methods=['GET'])
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)