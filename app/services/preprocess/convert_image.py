import uuid
from pdf2image import convert_from_path
import cv2
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'/usr/bin/tesseract'
from paddleocr import PaddleOCR


def do_image_ocr(path: str) -> list:
    ocr = PaddleOCR(use_angle_cls=False, lang='fr')
    image = cv2.imread(path)
    results = ocr.ocr(image, cls=True)
    digital_text = []
    handwritten_text = []
    for result in results:
        if result[1][1] > 90: 
            digital_text.append(result)
            continue
        handwritten_text.append(result)
    return [digital_text, handwritten_text]
        

def convert_image_pdf(path: str) -> str:
    images = convert_to_image(path)
    text = ''
    for image_path in images:
        results = do_image_ocr(image_path)[0]
        for result in results:
            text += result[1][0]
    return text




def convert_to_image(path: str) -> list:
    pdfs = rf"{path}"
    pages = convert_from_path(pdfs, 350)
    image_list = []
    for page in pages:
        image_name = "./temp" + str(uuid.uuid1()) + ".jpg"  
        page.save(image_name, "JPEG")
        image_list.append(image_name) 
    
    return image_list
