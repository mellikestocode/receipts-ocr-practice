from PIL import Image
import pytesseract

# Simple image to string
text = pytesseract.image_to_string(Image.open('test.png'))
print(text)