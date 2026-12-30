"""Opens and saves photos. The main page and the demo page both use this file."""
import io

import streamlit as st
from PIL import Image, ImageOps

import words as w

try:  # lets iPhone HEIC photos open
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass


def to_jpeg(img):
    buffer = io.BytesIO()
    img.save(buffer, "JPEG", quality=95)
    return buffer.getvalue()


def open_photo(file):
    """Turn the photo the right way up, shrink very large ones and give it back as a JPEG."""
    try:
        img = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
        img.thumbnail((2048, 2048))
        return to_jpeg(img)
    except Exception:
        st.error(w.BAD_PHOTO)
        st.stop()


def show_failure(error):
    st.error(w.CHECK_FAILED)
    st.caption(str(error)[:300] if isinstance(error, RuntimeError) else type(error).__name__)
    st.stop()
