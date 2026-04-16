import cv2
import numpy as np
import os
from scipy.fftpack import dct, idct

def dct2(x):
    return dct(dct(x.T, norm='ortho').T, norm='ortho')

def idct2(x):
    return idct(idct(x.T, norm='ortho').T, norm='ortho')



def compress_image_dct(input_path, output_path):
    img = cv2.imread(input_path)

    if img is None:
        raise Exception("Image not found")

    original_size = os.path.getsize(input_path)

    # Convert to JPEG with controlled quality (REAL compression)
    encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 40]  # lower = more compression

    cv2.imwrite(output_path, img, encode_param)

    new_size = os.path.getsize(output_path)

    if new_size < original_size:
        return True
    else:
        # fallback stronger compression
        encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 20]
        cv2.imwrite(output_path, img, encode_param)
        return os.path.getsize(output_path) < original_size