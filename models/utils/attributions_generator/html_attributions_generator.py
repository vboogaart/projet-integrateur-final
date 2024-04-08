from typing import Iterable
from captum.attr import visualization as viz

class AttributionsDataRecord:
    r"""
    Inspired from captum.attr.visualization.VisualizationDataRecord class.
    A data record for storing attribution relevant information
    """
    __slots__ = [
        "word_attributions",
        "pred_prob",
        "pred_class",
        "true_class",
        "attr_class",
        "attr_score",
        "raw_input_ids",
        "convergence_score",
    ]

    def __init__(
        self,
        word_attributions,
        pred_prob,
        pred_class,
        true_class,
        attr_class,
        attr_score,
        raw_input_ids,
        convergence_score,
    ) -> None:
        self.word_attributions = word_attributions
        self.pred_prob = pred_prob
        self.pred_class = pred_class
        self.true_class = true_class
        self.attr_class = attr_class
        self.attr_score = attr_score
        self.raw_input_ids = raw_input_ids
        self.convergence_score = convergence_score


def _get_color(attr):
    # clip values to prevent CSS errors (Values should be from [-1,1])
    attr = max(-1, min(1, attr))
    if attr > 0:
        hue = 120
        sat = 75
        lig = 100 - int(50 * attr)
    else:
        hue = 0
        sat = 75
        lig = 100 - int(-40 * attr)
    return "hsl({}, {}%, {}%)".format(hue, sat, lig)


def format_classname(classname):
    """
    Formats the classname as a table cell with bold text.

    Args:
        classname (str): The classname to be formatted.

    Returns:
        str: The formatted classname as a table cell with bold text.
    """
    return '<td><text style="padding-right:2em"><b>{}</b></text></td>'.format(classname)


def format_special_tokens(token):
    """
    Formats special tokens by adding a '#' symbol at the beginning and removing the '<' and '>' characters.

    Args:
        token (str): The token to be formatted.

    Returns:
        str: The formatted token.
    """
    if token.startswith("<") and token.endswith(">"):
        return "#" + token.strip("<>")
    return token


def format_tooltip(item, text):
    """
    Formats a tooltip HTML element with the given item and text.

    Args:
        item (str): The item to be displayed in the tooltip.
        text (str): The text to be displayed when hovering over the item.

    Returns:
        str: The formatted tooltip HTML element.
    """
    """
    Formats a tooltip HTML element with the given item and text.

    Args:
        item (str): The item to be displayed in the tooltip.
        text (str): The text to be displayed when hovering over the tooltip.

    Returns:
        str: The formatted tooltip HTML element.
    """
    return '<div class="tooltip">{item}\
        <span class="tooltiptext">{text}</span>\
        </div>'.format(
        item=item, text=text
    )


def format_word_importances(words, importances):
    """
    Formats the word importances into an HTML table cell.

    Args:
        words (list): The list of words.
        importances (list): The list of importances corresponding to each word.

    Returns:
        str: The formatted HTML table cell.

    Raises:
        AssertionError: If the length of `words` is greater than the length of `importances`.
    """
    if importances is None or len(importances) == 0:
        return "<td></td>"
    assert len(words) <= len(importances)
    tags = ["<td>"]
    for word, importance in zip(words, importances[: len(words)]):
        word = format_special_tokens(word)
        color = _get_color(importance)
        unwrapped_tag = '<mark style="background-color: {color}; opacity:1.0; \
                    line-height:1.75"><font color="black"> {word}\
                    </font></mark>'.format(
            color=color, word=word
        )
        tags.append(unwrapped_tag)
    tags.append("</td>")
    return "".join(tags)


def visualize_text(
    datarecords: Iterable[viz.VisualizationDataRecord], legend: bool = True
) -> str:
    """
    Generates an HTML table visualization of text data records.

    Args:
        datarecords (Iterable[viz.VisualizationDataRecord]):    An iterable of VisualizationDataRecord objects
                                                                representing the text data records.
        legend (bool, optional): Specifies whether to include a legend in the visualization. Defaults to True.

    Returns:
        str: The generated HTML table visualization.

    """
    dom = ["<table width: 100%>"]
    rows = [
        "<tr><th>True Label</th>"
        "<th>Predicted Label</th>"
        "<th>Attribution Label</th>"
        "<th>Attribution Score</th>"
        "<th>Word Importance</th>"
    ]
    for datarecord in datarecords:
        rows.append(
            "".join(
                [
                    "<tr>",
                    format_classname(datarecord.true_class),
                    format_classname(
                        "{0} ({1:.2f})".format(
                            datarecord.pred_class, datarecord.pred_prob
                        )
                    ),
                    format_classname(datarecord.attr_class),
                    format_classname("{0:.2f}".format(datarecord.attr_score)),
                    format_word_importances(
                        datarecord.raw_input_ids, datarecord.word_attributions
                    ),
                    "<tr>",
                ]
            )
        )

    if legend:
        dom.append(
            '<div style="border-top: 1px solid; margin-top: 5px; \
            padding-top: 5px; display: inline-block">'
        )
        dom.append("<b>Legend: </b>")

        for value, label in zip([-1, 0, 1], ["Negative", "Neutral", "Positive"]):
            dom.append(
                '<span style="display: inline-block; width: 10px; height: 10px; \
                border: 1px solid; background-color: \
                {value}"></span> {label}  '.format(
                    value=_get_color(value), label=label
                )
            )
        dom.append("</div>")

    dom.append("".join(rows))
    dom.append("</table>")
    return "".join(dom)
