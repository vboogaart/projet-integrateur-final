import base64
import numpy as np
import pandas as pd
import pdfkit
from IPython.display import HTML
from io import BytesIO
import matplotlib.pyplot as plt
from logger import setup_logger

LOGGER = setup_logger(name=__name__)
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
    attributions = data["attributions"]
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
    for label_info in data["results"]:
        label = label_info["label"].replace("_", " ")
        probability = label_info["score"]
        dom.append(f"<li>{label}: {probability:.2%}</li>")
    dom.append("</ul>")
    dom.append(
        f"<p>The file was divided into {len(data['token_attributions'])} \
        {'sections' if len(data['token_attributions']) > 1 else 'section'}, \
        each of which was processed individually by the model.</p>")

    dom.append("<h3>Word Importance</h3>")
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
    dom.append("<ul>")
    for i, attribution_info in enumerate(data["token_attributions"]):
        dom.append("<li>")
        dom.append(f"<h2>Section {i+1} of {len(data['token_attributions'])}</h2>")
        dom.append("<h3>Text:</h3>")
        for token_info in attribution_info["attributions"]:
            token = token_info["token"]
            attribution = token_info["attribution"]
            dom.append(
                f"<span style='background-color: {get_color(attribution)}'>{token}</span> "
            )

        dom.append("</p>")

        dom.append("<h3>Attribution Information</h3>")
        dom.append(f"<p>The algorithm that has been used to compute the attributions is "
                   f"<strong>{attribution_info['attributionsAlgo']}</strong> "
                   f"and the global attributions error is {attribution_info['attributionsError']}</p>"
                   )

        # ATTRIBUTIONS TABLE
        dom.append(f"<h3>Top {num_top_tokens} Tokens and Their Attributions</h3>")
        attributions_table = generate_attributions_table(attribution_info, num_top_tokens)

        # Split the DataFrame into two equal parts
        half_len = len(attributions_table) // 2
        table1 = attributions_table.iloc[:half_len]
        table2 = attributions_table.iloc[half_len:]

        # Create HTML for the first table
        html_table1 = table1.to_html(index=False, classes='styled-table')

        # Create HTML for the second table
        html_table2 = table2.to_html(index=False, classes='styled-table')

        # Combine HTML for both tables side-by-side
        dom.append("<div style='display: flex;'>")
        dom.append("<div style='flex: 1; margin-right: 10px;'>")
        dom.append("<style>")
        dom.append("th, td { padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }")
        dom.append("table { \
            border-collapse: collapse; width: 100%; \
            margin-bottom: 20px; border-bottom: 1px solid black;}")
        dom.append("th { background-color: #f2f2f2; }")
        dom.append("</style>")
        dom.append(html_table1)
        dom.append("</div>")
        dom.append("<div style='flex: 1;'>")
        dom.append(html_table2)
        dom.append("</div>")
        dom.append("</div>")

        # ATTRIBUTIONS BAR CHART
        top_attributions = sorted(attribution_info["attributions"], key=lambda x: abs(
            x["attribution"]), reverse=True)[:num_top_tokens]
        top_tokens = [item["token"] for item in top_attributions]
        top_attributions_values = [item["attribution"] for item in top_attributions]

        plt.figure(figsize=(10, 6))
        plt.barh(top_tokens, top_attributions_values, color=np.where(
            np.array(top_attributions_values) < 0, 'red', 'green'))
        plt.xlabel('Attribution Value')
        plt.ylabel('Token')
        plt.title(
            f"Top {num_top_tokens} Tokens and Their Attributions \
            for Section {i+1} of {len(data['token_attributions'])}")
        plt.tight_layout()

        buffer = BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
        plt.close()

        dom.append("<div>")
        dom.append(
            f"<img src='data:image/png;base64,{image_base64}' alt='Top {num_top_tokens} \
            Tokens Bar Chart' style='width:100%; height:auto;'>")
        dom.append("</div>")
        dom.append("</li>")
    dom.append("</ul>")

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
