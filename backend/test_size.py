import sys
sys.path.insert(0, '.')
from PIL import Image
img = Image.open('aadhaar_test.jpg')
print('Size:', img.size)
