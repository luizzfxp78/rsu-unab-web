"""Canonical, bounded PNG signatures. Never mutate an already issued file."""
import base64
import binascii
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageOps

MAX_INPUT = 8 * 1024 * 1024
MAX_PIXELS = 16_000_000
MAX_OUTPUT = 1024 * 1024
MAX_SIZE = (1200, 600)
FORMATS = {'.png': 'PNG', '.jpg': 'JPEG', '.jpeg': 'JPEG', '.webp': 'WEBP'}


def decode_signature(encoded):
    raw = str(encoded or '').split(',', 1)[-1]
    if len(raw) > ((MAX_INPUT + 2) // 3) * 4:
        raise ValueError('La firma supera 8 MB.')
    try:
        content = base64.b64decode(raw, validate=True)
    except (ValueError, binascii.Error) as exc:
        raise ValueError('La firma no tiene datos de imagen válidos.') from exc
    if not content or len(content) > MAX_INPUT:
        raise ValueError('La firma está vacía o supera 8 MB.')
    return content


def optimize_signature(content, filename=None):
    """Validate actual content, orient, scale without stretching, strip metadata.

    White backgrounds and colors remain intact unless the user edited the input.
    No automatic thresholding or tracing, no upscaling, no lossy recompression.
    """
    if not content or len(content) > MAX_INPUT:
        raise ValueError('La firma está vacía o supera 8 MB.')
    try:
        with Image.open(BytesIO(content)) as probe:
            if probe.format not in FORMATS.values():
                raise ValueError('Solo se admiten firmas PNG, JPG, JPEG o WEBP.')
            if filename is not None and FORMATS.get(Path(filename).suffix.lower()) != probe.format:
                raise ValueError('La extensión de la firma no coincide con su formato real.')
            if probe.width * probe.height > MAX_PIXELS:
                raise ValueError('La firma supera 16 megapíxeles. Recorta o reduce la imagen.')
            if getattr(probe, 'n_frames', 1) != 1:
                raise ValueError('La firma debe ser una imagen estática.')
            probe.verify()
        with Image.open(BytesIO(content)) as source:
            source.load()
            oriented = ImageOps.exif_transpose(source)
            if oriented.mode in ("P", "1"):
                oriented = oriented.convert("RGBA")
            oriented.thumbnail(MAX_SIZE, Image.Resampling.LANCZOS)
            rgba = oriented.convert('RGBA')
            # Preserve alpha when used, otherwise save a smaller RGB PNG.
            image = rgba if rgba.getchannel('A').getextrema()[0] < 255 else rgba.convert('RGB')
            # Construct a fresh image so EXIF, text and ICC metadata are not retained.
            clean = Image.frombytes(image.mode, image.size, image.tobytes())
        while True:
            buffer = BytesIO()
            clean.save(buffer, format='PNG', compress_level=6)
            result = buffer.getvalue()
            if len(result) <= MAX_OUTPUT:
                return result
            if min(clean.size) <= 1:
                raise ValueError('No se pudo optimizar la firma a 1 MB.')
            clean = clean.resize(tuple(max(1, int(v * .8)) for v in clean.size), Image.Resampling.LANCZOS)
    except ValueError:
        raise
    except (OSError, SyntaxError, Image.DecompressionBombError) as exc:
        raise ValueError('La firma es una imagen dañada o no admitida.') from exc


def signature_payload(item):
    """Shared adapter for EncodedFileIn; HTTP errors identify the affected signature."""
    from fastapi import HTTPException
    try:
        return optimize_signature(decode_signature(item.data_base64), item.filename)
    except ValueError as exc:
        raise HTTPException(400, f'Firma {item.label or item.filename}: {exc}') from exc


def png_name(filename):
    return (Path(str(filename or 'firma')).stem[:240] or 'firma') + '.png'
