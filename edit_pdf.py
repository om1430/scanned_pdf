import streamlit as st
import fitz  # PyMuPDF
import io

# =========================
# 🔐 CONFIG
# =========================
st.set_page_config(page_title="PDF Bottom Remover", layout="wide")

# Get password from Streamlit secrets
APP_PASSWORD = st.secrets["APP_PASSWORD"]

# =========================
# 🔐 AUTHENTICATION
# =========================
def check_password():
    st.sidebar.title("🔐 Secure Access")
    password = st.sidebar.text_input("Enter Password", type="password")

    if password != APP_PASSWORD:
        st.warning("Unauthorized access")
        st.stop()

check_password()

# =========================
# UI
# =========================
st.title("📄 PDF Bottom Section Remover")

st.write("Upload PDF → Remove bottom section → Download cleaned file")

uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

# =========================
# VALIDATION
# =========================
if uploaded_file:
    # File type check
    if uploaded_file.type != "application/pdf":
        st.error("❌ Only PDF files are allowed")
        st.stop()

    # File size check (5MB)
    if uploaded_file.size > 5 * 1024 * 1024:
        st.error("❌ File too large (Max 5MB)")
        st.stop()

# =========================
# SLIDER
# =========================
cut_percentage = st.slider(
    "Adjust bottom removal",
    min_value=0.6,
    max_value=0.95,
    value=0.82,
    step=0.01
)

# =========================
# PROCESS FUNCTION
# =========================
def process_pdf(file, cut_percentage):
    file_bytes = file.read()
    doc = fitz.open(stream=file_bytes, filetype="pdf")

    for page in doc:
        rect = fitz.Rect(
            0,
            page.rect.height * cut_percentage,
            page.rect.width,
            page.rect.height
        )
        page.add_redact_annot(rect, fill=(1, 1, 1))
        page.apply_redactions()

    output_buffer = io.BytesIO()
    doc.save(output_buffer)
    doc.close()

    output_buffer.seek(0)
    return output_buffer

# =========================
# MAIN
# =========================
if uploaded_file:
    st.success("✅ PDF Uploaded")

    if st.button("🚀 Process PDF"):
        try:
            output_pdf = process_pdf(uploaded_file, cut_percentage)

            st.success("✅ Processing Completed!")

            # Preview first page
            preview_doc = fitz.open(stream=output_pdf.getvalue(), filetype="pdf")
            page = preview_doc[0]
            pix = page.get_pixmap()

            st.image(pix.tobytes(), caption="Preview", use_container_width=True)

            # Download
            st.download_button(
                label="📥 Download Cleaned PDF",
                data=output_pdf,
                file_name="cleaned_output.pdf",
                mime="application/pdf"
            )

        except Exception as e:
            st.error(f"❌ Error: {str(e)}")