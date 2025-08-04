
import streamlit as st
import re
import zipfile
from PyPDF2 import PdfReader

st.set_page_config(
    page_title="Password/IP Scanner - Ma'aden",
    page_icon="🔒",
    layout="centered",
    initial_sidebar_state="collapsed"
)

st.image("maaden_logo.png", width=150)
st.markdown("<h1 style='text-align: center; color: #006E44;'>Ma'aden File Security Scanner</h1>", unsafe_allow_html=True)
st.markdown("---")

def extract_passwords(text):
    patterns = [
        r'password\s*[:=]\s*(\S+)',
        r'pass\s*[:=]\s*(\S+)',
        r'pwd\s*[:=]\s*(\S+)',
        r'كلمة\s*السر\s*[:=]\s*(\S+)'
    ]
    passwords = []
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        passwords.extend(matches)
    return passwords

def extract_ip_addresses(text):
    ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
    return re.findall(ip_pattern, text)

def read_file_content(file):
    if file.type == "text/plain":
        return file.read().decode("utf-8", errors="ignore")
    elif file.type == "application/pdf":
        reader = PdfReader(file)
        return "".join([page.extract_text() or "" for page in reader.pages])
    return ""

def scan_zip_file(file):
    results = []
    with zipfile.ZipFile(file, "r") as z:
        for name in z.namelist():
            if name.endswith(".txt") or name.endswith(".pdf"):
                with z.open(name) as f:
                    try:
                        content = f.read().decode("utf-8", errors="ignore")
                    except:
                        content = ""
                passwords = extract_passwords(content)
                ips = extract_ip_addresses(content)
                if passwords or ips:
                    results.append((name, passwords, ips))
    return results

uploaded_file = st.file_uploader("Upload a file to scan (txt, pdf, zip):", type=["txt", "pdf", "zip"])

if uploaded_file:
    st.markdown("---")
    if uploaded_file.name.endswith(".zip"):
        scan_results = scan_zip_file(uploaded_file)
        if scan_results:
            for fname, pwds, ips in scan_results:
                if pwds:
                    for p in pwds:
                        st.error(f"🔐 Password found in {fname}: `{p}`")
                if ips:
                    for ip in ips:
                        st.warning(f"🌐 IP Address found in {fname}: `{ip}`")
        else:
            st.success("✅ No password or IP address found in ZIP contents.")
    else:
        content = read_file_content(uploaded_file)
        pwds = extract_passwords(content)
        ips = extract_ip_addresses(content)
        if pwds or ips:
            if pwds:
                for p in pwds:
                    st.error(f"🔐 Password found in {uploaded_file.name}: `{p}`")
            if ips:
                for ip in ips:
                    st.warning(f"🌐 IP Address found in {uploaded_file.name}: `{ip}`")
        else:
            st.success("✅ No password or IP address found.")
