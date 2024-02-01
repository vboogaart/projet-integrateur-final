from flask import Flask

app = Flask(__name__)

@app.route('/insert_notes', methods=['POST'])
def insert_notes():
    return 'Insert notes'

@app.route('/comment', methods=['POST'])
def insert_comment():
    return 'Insert comment'

@app.route('/report', methods=['GET'])
def download_final_report():
    return 'Download final report'

@app.route('/preprocess/download', methods=['GET'])
def download_preprocessing_data():
    return 'Downlaod Preprocessing data'

@app.route('/preprocess/load', methods=['POST'])
def load_data_for_training():
    return 'Load data for training'

if __name__ == '__main__':
    app.run(debug=True)
