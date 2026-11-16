"""Deep-fry a render: python3 build/fry.py in.jpg out.jpg"""
import sys, io
from PIL import Image, ImageEnhance, ImageFilter
im = Image.open(sys.argv[1]).convert('RGB')
im = ImageEnhance.Color(im).enhance(2.0); im = ImageEnhance.Contrast(im).enhance(1.35); im = ImageEnhance.Sharpness(im).enhance(4)
for q in (12, 9, 14):
    s = im.resize((im.width // 2, im.height // 2)); b = io.BytesIO(); s.save(b, 'JPEG', quality=q); im = Image.open(b).convert('RGB').resize((1080, 1350))
im = im.filter(ImageFilter.UnsharpMask(3, 220, 2)); im.save(sys.argv[2], quality=88)
