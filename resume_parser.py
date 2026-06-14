import PyPDF2


# Extract Text From Resume PDF
def extract_resume_text(uploaded_file):

    text = ""

    pdf_reader = PyPDF2.PdfReader(uploaded_file)

    for page in pdf_reader.pages:

        text += page.extract_text()

    return text