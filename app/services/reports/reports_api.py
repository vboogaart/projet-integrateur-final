import json
import os
import report_generator as ReportGenerator
import requests
import zipfile
from flask import Flask, send_file
from flask_cors import cross_origin
from logger import setup_logger

READ_API_URL = 'database_read_api:9093'

app = Flask(__name__)
LOGGER = setup_logger(name=__name__)

@app.route('/reports/<file_id>', methods=['GET'])
@cross_origin()
def get_report(file_id):
    """
    Retrieves a report with the given file ID.

    Args:
        file_id (str): The ID of the file to retrieve the report for.

    Returns:
        flask.Response: The response containing the generated PDF report.
    """
    LOGGER.info('Reports API: Get report request received.')
    response = requests.get(f'http://{READ_API_URL}/get_report?id={file_id}')
    data = json.loads(response.content)[0]
    ReportGenerator.generate_pdf_report(data, 'report.pdf')
    return send_file('report.pdf', mimetype='application/pdf')

@app.route('/reports/info/<file_id>', methods=['GET'])
@cross_origin()
def get_report_infos(file_id):
    """
    Retrieves report information for a given file ID.

    Args:
        file_id (str): The ID of the file to retrieve report information for.

    Returns:
        dict: A dictionary containing the report information.

    Raises:
        None

    """
    LOGGER.info('Reports API: Get report info request received.')
    response = requests.get(f'http://{READ_API_URL}/get_report?id={file_id}')
    data = {'predictions': json.loads(response.content)[0]['results']}
    return data

@app.route('/reports', methods=['GET'])
@cross_origin()
def get_reports():
    """
    Retrieves all reports and generates a zip file containing PDF reports.

    Returns:
        The generated zip file containing the PDF reports.
    """
    LOGGER.info('Reports API: Get all reports request received.')
    response = requests.get(f'http://{READ_API_URL}/get_report')
    data_list = json.loads(response.content)
    zip_file = os.path.join(os.getcwd(), 'reports.zip')

    with zipfile.ZipFile(zip_file, 'w') as zipf:
        for index, data in enumerate(data_list):
            report_filename = f'report_{index + 1}.pdf'
            ReportGenerator.generate_pdf_report(data, report_filename)
            zipf.write(report_filename, arcname=report_filename)

    return send_file(zip_file, mimetype='application/zip')


if __name__ == '__main__':
    port = int(os.environ.get('FLASK_PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=True)
