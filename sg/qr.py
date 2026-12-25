"""QR codes for student cards and gate posters (v16).

Pure-Python via `segno` (no image libraries needed). If segno is not
installed, qr_svg() returns '' and the pages simply show no QR code —
nothing breaks.
"""
import io


def qr_svg(text, scale=3, dark='#000', light='none'):
    """Returns an SVG string (viewBox only, no XML header) or '' when segno is missing."""
    try:
        import segno
    except ImportError:
        return ''
    out = io.BytesIO()
    segno.make(text, error='m').save(
        out, kind='svg', scale=scale, border=1, dark=dark, light=None, xmldecl=False)
    return out.getvalue().decode('utf-8')
