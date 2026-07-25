from pathlib import Path
import cv2
import fitz
import numpy as np


class DocumentLoader:

    @staticmethod
    def load(file_path: Path):

        suffix = file_path.suffix.lower()

        # Images
        if suffix in [".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"]:
            return cv2.imread(str(file_path))

        # PDF
        elif suffix == ".pdf":

            doc = fitz.open(file_path)

            if len(doc) == 0:
                return None

            page = doc.load_page(0)

            pix = page.get_pixmap(dpi=300)

            img = np.frombuffer(pix.samples, dtype=np.uint8)

            img = img.reshape(pix.height, pix.width, pix.n)

            if pix.n == 4:
                img = cv2.cvtColor(img, cv2.COLOR_RGBA2BGR)
            else:
                img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

            doc.close()

            return img

        return None