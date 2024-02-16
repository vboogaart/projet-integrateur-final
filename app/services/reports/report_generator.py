import pdfkit
import requests
import os
from IPython.display import HTML
from logger import setup_logger

WRITE_API_URL = os.environ['WRITE_API_URL']
LOGGER = setup_logger(name=__name__)
def _get_color(value):
    """
    Determine the color based on the given attribution value.

    Parameters:
    - value (float): The attribution value.

    Returns:
    - str: RGBA color representation.
    """
    if value > 0:
        return "rgba(0, 255, 0, {})".format(abs(value))
    elif value < 0:
        return "rgba(255, 0, 0, {})".format(abs(value))
    else:
        return "rgba(255, 255, 255, 1.0)"

def generate_html_text(data):
    """
    Generate HTML text for the medical report.

    Parameters:
    - data (dict): The data used to generate the report.

    Returns:
    - HTML: HTML representation of the medical report.
    """
    dom = ["<div style='font-family: Arial;'>"]
    dom.append("<h1>Medical Report</h1>")

    dom.append("<h2>Prediction Information</h2>")
    dom.append("<p>The probability for the patient to have a lung cancer is {:.2%}</p>".format(
        data["results"]["prediction"][0]["score"])
    )

    dom.append("<h2>Word Importance</h2>")
    dom.append("<p>")
    dom.append("<strong>Legend: </strong>")

    dom.append("<span style='background-color: rgba(255, 0, 0, 1.0); "
        "width: 10px; height: 10px; display: inline-block; "
        "border: 1px solid black; margin-right: 5px;'></span> Negative"
    )

    dom.append(" <span style='background-color: rgba(255, 255, 255, 1.0); "
        "width: 10px; height: 10px; display: inline-block; "
        "border: 1px solid black; margin-right: 5px;'></span> Neutral"
    )

    dom.append(" <span style='background-color: rgba(0, 255, 0, 1.0); "
        "width: 10px; height: 10px; display: inline-block; "
        "border: 1px solid black;'></span> Positive"
    )

    dom.append("</p>")
    dom.append("<p>")
    for token_info in data["results"]["attributions"]:
        token = token_info["token"]
        attribution = token_info["attribution"]
        dom.append(
            "<span style='background-color: {}'>{}</span> ".format(
                _get_color(attribution), token
            )
        )
    dom.append("</p>")

    dom.append("<h2>Attribution Information</h2>")
    dom.append(f"<p>The algorithm that has been used to compute the attributions is "
        f"<strong>{data['results']['attributionsAlgo']}</strong> "
        f"and the global attributions error is {data['results']['attributionsError']}</p>"
    )
    dom.append("</div>")

    return HTML("".join(dom))

def generate_pdf_report(data, output_path, file_id):
    """
    Generate a PDF report based on the given data.

    Parameters:
    - data (dict): The data used to generate the report.
    - output_path (str): The path where the PDF report will be saved.
    """
    _update_file_status(file_id, "Generating report")
    html = generate_html_text(data)
    pdfkit.from_string(html.data, output_path)

def _update_file_status(file_id: str, status: str):
    try:
        return requests.post(f'http://{WRITE_API_URL}/save_metadata', json={"status": status, "id":file_id})
    except requests.exceptions.RequestException as e:
        LOGGER.error(f'Error updating file status: {e}')
        return None