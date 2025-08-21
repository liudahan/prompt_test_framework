from flask import Flask, jsonify, request

app = Flask(__name__)

# Mock data for templates and mutation types
templates = [
    {"id": 1, "name": "Template 1"},
    {"id": 2, "name": "Template 2"},
    # Add more templates as needed
]

mutation_types = [
    {"id": 1, "name": "Mutation Type 1"},
    {"id": 2, "name": "Mutation Type 2"},
    # Add more mutation types as needed
]

@app.route('/api/templates', methods=['GET'])
def get_templates():
    return jsonify(templates)

@app.route('/api/mutation_types', methods=['GET'])
def get_mutation_types():
    return jsonify(mutation_types)

@app.route('/api/run_test', methods=['POST'])
def run_test():
    data = request.json
    template_id = data.get('template_id')
    input_text = data.get('input_text')
    mutation_type_id = data.get('mutation_type_id')

    # Perform test logic here
    result = {
        "status": "success",
        "message": f"Test ran with template {template_id}, input '{input_text}', and mutation type {mutation_type_id}"
    }
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True)