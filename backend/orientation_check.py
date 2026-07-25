from PIL import Image, ImageOps

path = r"processed_documents\Electricity_Bill\Electricity_Bill_4103773_4103773_lms_20260619122751403.jpeg"
img = Image.open(path)
print("Size (w, h):", img.size)
print("Mode:", img.mode)
print("EXIF orientation tag:", img.getexif().get(274, "none"))

img2 = ImageOps.exif_transpose(img)
print("After exif_transpose, size:", img2.size)
