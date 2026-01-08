"""
Email utility for sending application notifications
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

# Email configuration from environment variables
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
CAREERS_EMAIL = "careers@asedoenergygroup.com"


def send_application_email(
    applicant_name: str,
    applicant_email: str,
    applicant_phone: str,
    role: str,
    message: str,
    resume_path: Optional[str] = None
) -> bool:
    """
    Send application notification email to careers@asedoenergygroup.com

    Args:
        applicant_name: Full name of applicant
        applicant_email: Email of applicant
        applicant_phone: Phone number of applicant
        role: Position applied for
        message: Cover letter/message from applicant
        resume_path: Path to resume file

    Returns:
        bool: True if email sent successfully, False otherwise
    """

    # Check if SMTP is configured
    if not SMTP_USER or not SMTP_PASSWORD:
        print("Warning: SMTP credentials not configured. Email not sent.")
        return False

    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = SMTP_USER
        msg['To'] = CAREERS_EMAIL
        msg['Subject'] = f"Job Application: {role} - {applicant_name}"

        # Email body
        body = f"""
New Job Application Received

Position: {role}

Applicant Information:
- Name: {applicant_name}
- Email: {applicant_email}
- Phone: {applicant_phone}

Cover Letter / Message:
{message}

---
This email was automatically generated from the ASEDO Energy Group careers portal.
        """

        msg.attach(MIMEText(body, 'plain'))

        # Attach resume if provided
        if resume_path and os.path.exists(resume_path):
            with open(resume_path, 'rb') as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
                encoders.encode_base64(part)

                filename = os.path.basename(resume_path)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename= {filename}'
                )
                msg.attach(part)

        # Send email
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)

        print(f"Application email sent successfully for {applicant_name}")
        return True

    except Exception as e:
        print(f"Failed to send application email: {str(e)}")
        return False


def send_applicant_confirmation_email(
    applicant_name: str,
    applicant_email: str,
    role: str
) -> bool:
    """
    Send confirmation email to applicant

    Args:
        applicant_name: Full name of applicant
        applicant_email: Email of applicant
        role: Position applied for

    Returns:
        bool: True if email sent successfully, False otherwise
    """

    # Check if SMTP is configured
    if not SMTP_USER or not SMTP_PASSWORD:
        print("Warning: SMTP credentials not configured. Confirmation email not sent.")
        return False

    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = SMTP_USER
        msg['To'] = applicant_email
        msg['Subject'] = f"Application Received - {role}"

        # Email body
        body = f"""
Dear {applicant_name},

Thank you for your interest in the {role} position at ASEDO Energy Group.

We have successfully received your application and our recruitment team will review it carefully. If your qualifications match our requirements, we will contact you to discuss the next steps.

Due to the high volume of applications we receive, please allow us some time to review your submission. We appreciate your patience.

Best regards,
ASEDO Energy Group
Recruitment Team

---
This is an automated confirmation email. Please do not reply to this message.
For inquiries, contact us at careers@asedoenergygroup.com
        """

        msg.attach(MIMEText(body, 'plain'))

        # Send email
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)

        print(f"Confirmation email sent to {applicant_email}")
        return True

    except Exception as e:
        print(f"Failed to send confirmation email: {str(e)}")
        return False
