import uuid
from pdf2image import convert_from_path
import cv2
from paddleocr import PaddleOCR
from logger import setup_logger

LOGGER = setup_logger(name=__name__)

def do_image_ocr(path: str) -> list:
    """
    Perform OCR (Optical Character Recognition) on an image.

    Parameters:
        path (str): The path to the image file.

    Returns:
        list: A list containing digital and handwritten text recognized from the image.
    """
    ocr = PaddleOCR(use_angle_cls=False, lang='fr')
    image = cv2.imread(path)
    results = ocr.ocr(image, cls=True)
    digital_text = []
    handwritten_text = []
    for idx in range(len(results)):
        res = results[idx]
        for line in res:
            if line[1][1] > 0.90:
                digital_text.append(line)
                continue
            handwritten_text.append(line)
    
    return [digital_text, handwritten_text]

def convert_image_pdf(path: str) -> str:
    """
    Convert images embedded in a PDF to text using OCR.

    Parameters:
        path (str): The path to the PDF file containing images.

    Returns:
        str: Extracted text from the images in the PDF.
    """
    LOGGER.info("EXTRACTING_PDF_IMAGES...")
    try :
        images = convert_to_image(path)
        text = ''
        for image_path in images:
            results = do_image_ocr(image_path)
            for result in results[0]:
                text += result[1][0]
        return text
    except Exception as e:
        LOGGER.error(f'Error extracting pdf images: {e}')
        return None

def convert_to_image(path: str) -> list:
    """
    Convert each page of a PDF to an image.

    Parameters:
        path (str): The path to the PDF file.

    Returns:
        list: A list of paths to the converted image files.
    """
    pdfs = rf"{path}"
    pages = convert_from_path(pdfs, 350)
    image_list = []
    for page in pages:
        image_name = "./temp" + str(uuid.uuid1()) + ".jpg"  
        page.save(image_name, "JPEG")
        image_list.append(image_name) 
    
    return image_list