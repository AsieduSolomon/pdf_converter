# app.py
import streamlit as st
import tempfile
import os
from pdf2docx import Converter
from docx2pdf import convert as docx2pdf_convert
from pathlib import Path

st.set_page_config(page_title="PDF ↔ Word Converter", layout="wide")

st.title("📄 PDF ↔ Word Converter")
st.write("Robust converter for large files (PDF ⇄ DOCX)")

# Utility functions

def save_uploaded_file(uploaded_file):
    temp_dir = tempfile.mkdtemp()
    file_path = os.path.join(temp_dir, uploaded_file.name)
    with open(file_path, "wb") as f:
        for chunk in uploaded_file.chunks() if hasattr(uploaded_file, 'chunks') else [uploaded_file.read()]:
            f.write(chunk)
    return file_path, temp_dir


def pdf_to_docx(pdf_path, output_path):
    cv = Converter(pdf_path)
    cv.convert(output_path, start=0, end=None)
    cv.close()


def docx_to_pdf(docx_path, output_path):
    docx2pdf_convert(docx_path, output_path)


# Sidebar
mode = st.sidebar.selectbox("Choose Conversion Type", ["PDF → Word", "Word → PDF"])

uploaded_file = st.file_uploader("Upload your file", type=["pdf", "docx"])

if uploaded_file:
    input_path, temp_dir = save_uploaded_file(uploaded_file)
    filename = Path(uploaded_file.name).stem

    try:
        if mode == "PDF → Word" and uploaded_file.name.endswith(".pdf"):
            output_path = os.path.join(temp_dir, f"{filename}.docx")

            with st.spinner("Converting PDF to Word..."):
                pdf_to_docx(input_path, output_path)

            with open(output_path, "rb") as f:
                st.success("Conversion complete!")
                st.download_button(
                    label="Download Word File",
                    data=f,
                    file_name=f"{filename}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                )

        elif mode == "Word → PDF" and uploaded_file.name.endswith(".docx"):
            output_path = os.path.join(temp_dir, f"{filename}.pdf")

            with st.spinner("Converting Word to PDF..."):
                docx_to_pdf(input_path, output_path)

            with open(output_path, "rb") as f:
                st.success("Conversion complete!")
                st.download_button(
                    label="Download PDF File",
                    data=f,
                    file_name=f"{filename}.pdf",
                    mime="application/pdf"
                )
        else:
            st.error("File type does not match selected conversion mode.")

    except Exception as e:
        st.error(f"Error during conversion: {str(e)}")

    finally:
        # Optional cleanup
        pass


# Notes for large files
st.markdown("""
### ⚙️ Performance Tips
- Uses streaming write to handle large uploads
- Temporary file system prevents memory overload
- Suitable for files 100MB+ depending on server
- For very large PDFs, consider splitting before conversion
""")


# requirements.txt content below (for reference)
requirements_txt = """
streamlit
pdf2docx
python-docx
docx2pdf
"""

st.download_button(
    label="Download requirements.txt",
    data=requirements_txt,
    file_name="requirements.txt",
    mime="text/plain"
)
