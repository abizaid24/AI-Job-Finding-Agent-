from pypdf import PdfReader
import io


def extract_text_from_pdf(file) -> str:
    """
    Accepts a file-like object (e.g. from Streamlit uploader) or a path string.
    Returns all text from the PDF as a single string.
    """
    if isinstance(file, str):
        reader = PdfReader(file)
    else:
        # file-like object from Streamlit
        bytes_data = file.read()
        reader = PdfReader(io.BytesIO(bytes_data))

    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    return text.strip()
