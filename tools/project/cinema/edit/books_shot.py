"""Draw the 289-frame Books insert on the teaser's widescreen raster."""
import cv2
import numpy as np
from PIL import Image, ImageDraw

from assemble import Reader
from common import font, label_count, metric


def frames():
    # The first 94 frames introduce the library. The next 195 show its live interfaces.
    shots = (
        ('m09_ui01', 30, 94, 'books', 'Research monographs', 'Living verified monographs'),
        ('m09_ui01', 392, 63, 'lean_verified', 'Lean-verified theorem boxes', 'Four-color truth contract'),
        ('m09_ui02', 92, 74, 'labs', 'Interactive laboratories', 'Bloch sphere · State vector'),
        ('m09_ui02', 478, 30, None, 'Exact fractions', 'Two-Lens experiment'),
        ('m09_ui03', 618, 28, 'films', 'Generated films', 'Five publication formats'),
    )
    emitted = 0
    for key, first, length, stat, label, detail in shots:
        reader = Reader(key)
        try:
            if first+length > reader.n:
                raise ValueError(f'Books insert exceeds {key}')
            image = Image.new('RGB', (1920,818), '#071222')
            draw = ImageDraw.Draw(image)
            draw.line((0,700,1919,700), fill='#426077')
            draw.text((56,60), 'books.trureturing.org', font=font(38,'sans'), fill='#EFF8FF')
            draw.line((56,125,603,125), fill='#487082')
            draw.text((56,161), 'THE OMEGA INSTITUTE', font=font(22,'mono'), fill='#A4E9FF')
            value = label_count(metric('books',stat)) if stat else 'Math Ω'
            draw.text((52,213), value, font=font(135) if stat else font(110,'zh'), fill='#EFF8FF')
            draw.text((56,396), label, font=font(36,'sans'), fill='#EFF8FF')
            draw.line((56,480,603,480), fill='#487082')
            draw.text((56,504), detail, font=font(29,'sans'), fill='#A4E9FF')
            totals = f"{label_count(metric('books','films'))} FILMS · {label_count(metric('books','experiment_cards'))} EXPERIMENT CARDS"
            draw.text((56,572), totals, font=font(17,'mono'), fill='#A4E9FF')
            draw.rectangle((670,5,1905,700), fill='#7093A5')
            stage = cv2.cvtColor(np.asarray(image),cv2.COLOR_RGB2BGR)
            for frame in range(first,first+length):
                emitted += 1
                stage[8:701,672:1904] = cv2.resize(reader.frame(frame),(1232,693),interpolation=cv2.INTER_AREA)
                stage[657:660,56:56+547*emitted//289] = (238,215,126)
                yield stage.copy()
        finally:
            reader.c.release()
