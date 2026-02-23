import io
import time
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from typing import Tuple, Optional
from pypdf import PdfReader
import streamlit as st
import datetime

def parse_pdf_resume(file_bytes: bytes) -> str:
    """Extracts raw text from a PDF resume using pypdf."""
    try:
        pdf_file = io.BytesIO(file_bytes)
        reader = PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
        return text.strip()
    except Exception as e:
        log_to_terminal(f"CRITICAL ERROR parsing PDF: {str(e)}", level="error")
        return ""

def send_email_with_attachment(
    sender_email: str,
    app_password: str,
    recipient_email: str,
    subject: str,
    body: str,
    attachment_bytes: Optional[bytes] = None,
    attachment_name: str = "resume.pdf"
) -> Tuple[bool, str]:
    """Sends an email via SMTP with optional attachment. Includes 20-second rate-limiting."""
    try:
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'plain'))

        if attachment_bytes:
            pdf_attachment = MIMEApplication(attachment_bytes, _subtype="pdf")
            pdf_attachment.add_header('Content-Disposition', 'attachment', filename=attachment_name)
            msg.attach(pdf_attachment)

        # Connect to Gmail SMTP
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.ehlo()
        server.starttls()
        server.login(sender_email, app_password)
        server.send_message(msg)
        server.quit()
        
        # Mandatory 20-second sleep to mimic human behavior and respect Google's SMTP limits
        log_to_terminal(f"Email sent to {recipient_email}. Rate limiting active (sleeping 20s)...", level="info")
        time.sleep(20)
        
        return True, "Email sent successfully."
    except smtplib.SMTPAuthenticationError:
        error_msg = "SMTP Authentication Error: Please check your App Password."
        log_to_terminal(error_msg, level="error")
        return False, error_msg
    except Exception as e:
        error_msg = f"Email sending failed: {str(e)}"
        log_to_terminal(error_msg, level="error")
        return False, error_msg

def load_css(file_name: str):
    """Loads external CSS to be injected into Streamlit."""
    try:
        with open(file_name, "r") as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    except FileNotFoundError:
        pass

def log_to_terminal(message: str, level: str = "info"):
    """Adds a message to the session state log array."""
    if 'execution_logs' not in st.session_state:
        st.session_state.execution_logs = []
    
    timestamp = datetime.datetime.now().strftime('%H:%M:%S')
    st.session_state.execution_logs.append({
        "time": timestamp,
        "message": message,
        "level": level
    })

def render_terminal() -> str:
    """Returns the custom HTML for the styled terminal window."""
    if 'execution_logs' not in st.session_state:
        return ""
        
    logs_html = "".join([
        f'<div class="terminal-line terminal-{log["level"]}">[{log["time"]}] {log["message"]}</div>'
        for log in st.session_state.execution_logs
    ])
    
    terminal_html = f"""
    <div class="terminal-window" id="terminal-window">
        {logs_html}
    </div>
    <script>
        var term = window.parent.document.getElementById("terminal-window");
        if(term) {{ term.scrollTop = term.scrollHeight; }}
    </script>
    """
    return terminal_html
