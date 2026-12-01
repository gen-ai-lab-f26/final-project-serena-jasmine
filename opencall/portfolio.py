"""Checking and preparing uploaded artwork images.

Images are handled in memory only: nothing here writes to disk or logs.
Each accepted image is re-encoded as a JPEG, which drops hidden metadata
(camera details, GPS location), and resized so the longest side is at most
MAX_EDGE pixels before anything is sent to an AI service.
"""

import base64
import io
import warnings

from PIL import Image, ImageOps, UnidentifiedImageError

MAX_FILES = 5
MAX_BYTES = 8 * 1024 * 1024          # per image
MAX_EDGE = 1568                      # longest side sent to the model
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
Image.MAX_IMAGE_PIXELS = 60_000_000  # refuse absurdly large ("bomb") images


class ImageProblem(ValueError):
    """A problem the artist can fix, worded for them."""


def prepare_images(files):
    """Validate uploaded files and return prepared images.

    files: list of (filename, bytes). Returns a list of dicts with
    'name', 'media_type', 'b64', 'width', 'height'. Raises ImageProblem.
    """
    files = [(name, data) for name, data in files if data]
    if not files:
        raise ImageProblem("Add at least one image of your work.")
    if len(files) > MAX_FILES:
        raise ImageProblem(f"Add up to {MAX_FILES} images at a time.")
    prepared = []
    for name, data in files:
        label = name or "One file"
        if len(data) > MAX_BYTES:
            raise ImageProblem(f"{label} is larger than {MAX_BYTES // (1024 * 1024)} MB.")
        prepared.append(_prepare_one(label, data))
    return prepared


def _prepare_one(label, data):
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        return _prepare_checked(label, data)


def _prepare_checked(label, data):
    try:
        with Image.open(io.BytesIO(data)) as probe:
            fmt = probe.format
            probe.verify()  # catches truncated or corrupt files
        if fmt not in ALLOWED_FORMATS:
            raise ImageProblem(f"{label} isn't a JPEG, PNG or WebP image.")
        with Image.open(io.BytesIO(data)) as img:
            img = ImageOps.exif_transpose(img)  # respect phone rotation, then drop EXIF
            img = img.convert("RGB")
            img.thumbnail((MAX_EDGE, MAX_EDGE))
            out = io.BytesIO()
            img.save(out, format="JPEG", quality=85)  # no exif= argument: metadata is not copied
            width, height = img.size
    except ImageProblem:
        raise
    except (UnidentifiedImageError, Image.DecompressionBombError, Image.DecompressionBombWarning,
            OSError, SyntaxError, ValueError):
        raise ImageProblem(f"{label} couldn't be read as an image.") from None
    return {
        "name": label,
        "media_type": "image/jpeg",
        "b64": base64.b64encode(out.getvalue()).decode("ascii"),
        "width": width,
        "height": height,
    }
