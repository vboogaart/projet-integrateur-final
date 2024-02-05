import uuid
from pdf2image import convert_from_path
import cv2
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'/usr/bin/tesseract'


def convert_image_pdf(path: str) -> str:
    images = convert_to_image(path)
    text = ''
    for image_path in images:
        marked_image, coordinates = mark_image(image_path)
        text = extract_text(image_path, coordinates, text)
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

def mark_image(path: str) -> list:
    im = cv2.imread(path)

    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (9,9), 0)
    thresh = cv2.adaptiveThreshold(blur,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV,11,30)

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (10,10))
    dilate = cv2.dilate(thresh, kernel, iterations=4)

    cnts = cv2.findContours(dilate, cv2.REDUCE_MIN, cv2.CHAIN_APPROX_NONE)
    cnts = cnts[0] if len(cnts) == 2 else cnts[1]

    line_items_coordinates = []
    for c in cnts:
        area = cv2.contourArea(c)
        x,y,w,h = cv2.boundingRect(c)

        if area > 100  and w > 50 and h > 50:
            image = cv2.rectangle(im, (x,y), (x + w, y+h), color=(255,0,255), thickness=3)
            line_items_coordinates.append([(x,y), (x + w, y+h)])

    return image, line_items_coordinates

def extract_text(path : str, coordinates: list, text="") -> str:
    # load the original image
    image = cv2.imread(path)
    text = ""

    for c in coordinates:
        img = image[c[0][1]:c[1][1], c[0][0]:c[1][0]]    
        ret,thresh1 = cv2.threshold(img,120,255,cv2.THRESH_BINARY)
        text = text + str(pytesseract.image_to_string(thresh1, config='--psm 6'))
    
    return text
