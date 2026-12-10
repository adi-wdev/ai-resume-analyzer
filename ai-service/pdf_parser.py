from io import BytesIO
import os
from pathlib import Path

from pypdf import PdfReader
import pymupdf


# ==================================================
# OCR CONFIGURATION
# ==================================================

TESSERACT_PATH = Path(
    r"C:\Program Files\Tesseract-OCR"
)

TESSDATA_PATH = TESSERACT_PATH / "tessdata"

# Configure Tesseract data directory when available.
if TESSDATA_PATH.exists():
    os.environ.setdefault(
        "TESSDATA_PREFIX",
        str(TESSDATA_PATH)
    )


# A page with fewer characters than this will use OCR.
MIN_TEXT_CHARACTERS = 30

# OCR resolution.
OCR_DPI = 300

# OCR language.
OCR_LANGUAGE = "eng"


# ==================================================
# PDF TEXT EXTRACTION
# ==================================================

def extract_text_from_pdf(pdf_bytes):

    try:

        # Read PDF using pypdf.
        pdf_file = BytesIO(pdf_bytes)

        reader = PdfReader(pdf_file)

        total_pages = len(reader.pages)

        if total_pages == 0:
            raise ValueError("The uploaded PDF contains no pages.")

        # Open the same PDF using PyMuPDF.
        document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        extracted_pages = []
        ocr_pages = []

        # Process pages individually.
        for page_number, pdf_page in enumerate(reader.pages):

            page_text = pdf_page.extract_text() or ""

            page_text = page_text.strip()

            # Use ordinary extraction when sufficient text exists.
            if len(page_text) >= MIN_TEXT_CHARACTERS:

                extracted_pages.append(page_text)

                continue

            # Otherwise, perform OCR on this page.
            try:

                pymupdf_page = document[page_number]

                ocr_text_page = pymupdf_page.get_textpage_ocr(
                    language=OCR_LANGUAGE,
                    dpi=OCR_DPI,
                    full=True,
                    tessdata=str(TESSDATA_PATH)
                    if TESSDATA_PATH.exists()
                    else None
                )

                ocr_text = pymupdf_page.get_text(
                    textpage=ocr_text_page
                ).strip()

                # Prefer OCR output when it produces readable text.
                if ocr_text:

                    extracted_pages.append(ocr_text)

                    ocr_pages.append(page_number + 1)

                else:

                    extracted_pages.append(page_text)

            except Exception as ocr_error:

                raise ValueError(
                    f"OCR failed on page {page_number + 1}: "
                    f"{str(ocr_error)}"
                )

        document.close()

        # Combine all extracted pages.
        extracted_text = "\n\n".join(
            text for text in extracted_pages if text
        ).strip()

        character_count = len(extracted_text)

        # Handle PDFs with no readable text.
        if not extracted_text:

            return {
                "message": "No readable text found in the PDF.",
                "extracted_text": "",
                "total_pages": total_pages,
                "character_count": 0,
                "extraction_method": "none",
                "ocr_pages": []
            }

        # Determine extraction method.
        if ocr_pages and len(ocr_pages) == total_pages:

            extraction_method = "ocr"

        elif ocr_pages:

            extraction_method = "mixed"

        else:

            extraction_method = "text"

        return {
            "message": "PDF text extracted successfully.",
            "extracted_text": extracted_text,
            "total_pages": total_pages,
            "character_count": character_count,
            "extraction_method": extraction_method,
            "ocr_pages": ocr_pages
        }

    except ValueError:
        raise

    except Exception as error:

        raise ValueError(
            f"Unable to read PDF: {str(error)}"
        )