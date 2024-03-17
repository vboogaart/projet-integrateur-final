import base64
import numpy as np
import pandas as pd
import pdfkit
from IPython.display import HTML
from io import BytesIO
import matplotlib.pyplot as plt

def get_color(value):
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
    
def generate_attributions_table(data, num_tokens=25):
    """
    Generate a table containing the tokens and their attributions.

    Parameters:
    - data (dict): The data used to generate the table.
    - num_tokens (int): The number of tokens to include in the table.

    Returns:
    - pd.DataFrame: DataFrame containing the tokens and their attributions.
    """
    attributions = data["results"]["attributions"]
    sorted_attributions = sorted(attributions, key=lambda x: abs(x["attribution"]), reverse=True)[:num_tokens]
    
    tokens = [item["token"] for item in sorted_attributions]
    attributions_values = [item["attribution"] for item in sorted_attributions]
    
    table_data = {"Token": tokens, "Attribution": attributions_values}
    df = pd.DataFrame(table_data)
    return df

def generate_html_text(data, num_top_tokens=25):
    """
    Generate HTML text for the medical report.

    Parameters:
    - data (dict): The data used to generate the report.
    - num_top_tokens=25 (int): The number of top tokens to include in the report.

    Returns:
    - HTML: HTML representation of the medical report.
    """
    dom = ["<div style='font-family: Arial;'>"]
    dom.append("<h1>Medical Report</h1>")

    dom.append("<h2>Prediction Information</h2>")
    dom.append(f"<p>The used model, <strong>{data['model']}</strong>, predicts that the patient has:</p>")
    dom.append("<ul>")
    for label_info in data["results"]["prediction"]:
        label = label_info["label"].replace("_", " ") 
        probability = label_info["score"]
        dom.append(f"<li>{label}: {probability:.2%}</li>")
    dom.append("</ul>")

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
            f"<span style='background-color: {get_color(attribution)}'>{token}</span> "
        )

    dom.append("</p>")

    dom.append("<h2>Attribution Information</h2>")
    dom.append(f"<p>The algorithm that has been used to compute the attributions is "
        f"<strong>{data['results']['attributionsAlgo']}</strong> "
        f"and the global attributions error is {data['results']['attributionsError']}</p>"
    )

    # ATTRIBUTIONS TABLE
    dom.append(f"<h2>Top {num_top_tokens} Tokens and Their Attributions</h2>")
    attributions_table = generate_attributions_table(data, num_top_tokens)
    dom.append("<style>")
    dom.append("th, td { padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }")
    dom.append("table { border-collapse: collapse; width: 100%; margin-bottom: 20px;  border-bottom: 1px solid black;}")
    dom.append("th { background-color: #f2f2f2; }")
    dom.append("</style>")
    dom.append(attributions_table.to_html(index=False, classes='styled-table'))

    # ATTRIBUTIONS BAR CHART
    dom.append(f"<h2>Bar chart of the {num_top_tokens} top tokens</h2>")
    top_attributions = sorted(data["results"]["attributions"], key=lambda x: abs(x["attribution"]), reverse=True)[:num_top_tokens]
    top_tokens = [item["token"] for item in top_attributions]
    top_attributions_values = [item["attribution"] for item in top_attributions]

    plt.figure(figsize=(12, 8))
    plt.barh(top_tokens, top_attributions_values, color=np.where(np.array(top_attributions_values) < 0, 'red', 'green'))
    plt.xlabel('Attribution Value')
    plt.ylabel('Token')
    plt.title(f'Top {num_top_tokens} Tokens and Their Attributions')
    plt.tight_layout()

    buffer = BytesIO()
    plt.savefig(buffer, format='png')
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
    plt.close()

    dom.append("<div>")
    dom.append(f"<img src='data:image/png;base64,{image_base64}' alt='Top {num_top_tokens} Tokens Bar Chart' style='width:100%; height:auto;'>")
    dom.append("</div>")

    dom.append("</div>")

    return HTML("".join(dom))

def generate_pdf_report(data, output_path):
    """
    Generate a PDF report based on the given data.

    Parameters:
    - data (dict): The data used to generate the report.
    - output_path (str): The path where the PDF report will be saved.
    """
    html = generate_html_text(data, num_top_tokens=25)
    pdfkit.from_string(html.data, output_path)
