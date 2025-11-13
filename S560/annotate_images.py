#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont
import os, glob

def annotate(path, outpath, text):
    im = Image.open(path).convert('RGBA')
    draw = ImageDraw.Draw(im)
    # simple watermark
    try:
        fnt = ImageFont.truetype('arial.ttf', 24)
    except Exception:
        fnt = None
    draw.rectangle([5, 5, 200, 34], fill=(0,0,0,120))
    draw.text((10,8), text, fill=(255,255,255,230), font=fnt)
    # draw a highlight box
    draw.rectangle([300, 140, 580, 210], outline=(76,175,80) if 'POST' in text else (244,67,54), width=6)
    im.save(outpath)

if __name__ == '__main__':
    for p in glob.glob('Project_A_FlickerUI/screenshots/*.png'):
        annotate(p, p.replace('.png','_annotated.png'), 'PRE-ENHANCEMENT')
    for p in glob.glob('Project_B_SmoothUI/screenshots/*.png'):
        annotate(p, p.replace('.png','_annotated.png'), 'POST-ENHANCEMENT')
    print('Annotated images saved.')
