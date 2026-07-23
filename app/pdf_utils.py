import fitz  # PyMuPDF


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract all text from a PDF file
    """

    # Open the PDF
    doc = fitz.open(file_path)

    full_text = ""

    # Loop through each page
    for page_number in range(len(doc)):
        page = doc[page_number]
        text = page.get_text()

        full_text += text + "\n"

    doc.close()

    return full_text