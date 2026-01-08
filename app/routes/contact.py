from fastapi import APIRouter, Form, HTTPException, status
from fastapi.responses import JSONResponse
import resend

from app.config import settings

router = APIRouter()

# Submit contact form
@router.post("/")
async def submit_contact_form(
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    message: str = Form(...)
):
    try:
        # Initialize Resend with API key
        resend.api_key = settings.resend_api_key

        # Send email using Resend
        params = {
            "from": "ASEDO Contact <onboarding@resend.dev>",
            "to": ["info@asedoenergygroup.com"],
            "reply_to": email,
            "subject": f"New Contact Inquiry from {first_name} {last_name}",
            "html": f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>New Contact Inquiry</title>
</head>
<body style="margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7fa;">
    <table role="presentation" style="width: 100%; border-collapse: collapse; background-color: #f4f7fa; padding: 40px 0;">
        <tr>
            <td align="center">
                <table role="presentation" style="width: 600px; max-width: 100%; border-collapse: collapse; background-color: #ffffff; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1); border-radius: 12px; overflow: hidden;">

                    <!-- Header -->
                    <tr>
                        <td style="background: linear-gradient(135deg, #0A1E3F 0%, #00A89D 100%); padding: 40px 30px; text-align: center;">
                            <h1 style="color: #ffffff; margin: 0; font-size: 28px; font-weight: 600; letter-spacing: -0.5px;">New Contact Inquiry</h1>
                        </td>
                    </tr>

                    <!-- Body Content -->
                    <tr>
                        <td style="padding: 40px 30px;">
                            <p style="font-size: 16px; color: #333333; line-height: 1.6; margin: 0 0 30px 0;">
                                You have received a new inquiry through the ASEDO Energy Group contact form.
                            </p>

                            <!-- Contact Details Card -->
                            <table role="presentation" style="width: 100%; border-collapse: collapse; background-color: #f8f9fa; border-radius: 8px; margin-bottom: 25px; border-left: 4px solid #00A89D;">
                                <tr>
                                    <td style="padding: 25px;">
                                        <h2 style="color: #0A1E3F; margin: 0 0 20px 0; font-size: 18px; font-weight: 600;">Contact Information</h2>
                                        <table role="presentation" style="width: 100%; border-collapse: collapse;">
                                            <tr>
                                                <td style="padding: 10px 0; color: #666666; font-weight: 600; width: 120px; vertical-align: top;">Full Name:</td>
                                                <td style="padding: 10px 0; color: #333333; font-weight: 500;">{first_name} {last_name}</td>
                                            </tr>
                                            <tr>
                                                <td style="padding: 10px 0; color: #666666; font-weight: 600; vertical-align: top;">Email:</td>
                                                <td style="padding: 10px 0;">
                                                    <a href="mailto:{email}" style="color: #00A89D; text-decoration: none; font-weight: 500;">{email}</a>
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                            </table>

                            <!-- Message Card -->
                            <table role="presentation" style="width: 100%; border-collapse: collapse; background-color: #f8f9fa; border-radius: 8px; margin-bottom: 25px;">
                                <tr>
                                    <td style="padding: 25px;">
                                        <h2 style="color: #0A1E3F; margin: 0 0 15px 0; font-size: 18px; font-weight: 600;">Message</h2>
                                        <p style="color: #333333; line-height: 1.8; white-space: pre-wrap; margin: 0; font-size: 15px;">{message}</p>
                                    </td>
                                </tr>
                            </table>

                            <!-- Action Tip -->
                            <table role="presentation" style="width: 100%; border-collapse: collapse; background-color: #0A1E3F; border-radius: 8px;">
                                <tr>
                                    <td style="padding: 20px;">
                                        <p style="margin: 0; color: #ffffff; font-size: 14px; line-height: 1.6;">
                                            <strong style="color: #00A89D;">💡 Quick Action:</strong> Reply directly to this email to respond to {first_name}. Their email is already set as the reply-to address.
                                        </p>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>

                    <!-- Footer -->
                    <tr>
                        <td style="background-color: #f8f9fa; padding: 30px; text-align: center; border-top: 1px solid #e0e0e0;">
                            <p style="margin: 0 0 10px 0; color: #666666; font-size: 14px; font-weight: 600;">ASEDO Energy Group</p>
                            <p style="margin: 0 0 5px 0; color: #999999; font-size: 12px; line-height: 1.6;">
                                Powering Sustainable Energy Solutions
                            </p>
                            <p style="margin: 0; color: #999999; font-size: 11px;">
                                This is an automated message from asedoenergygroup.com
                            </p>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
            """
        }

        # Send email
        email_response = resend.Emails.send(params)

        return JSONResponse(
            status_code=200,
            content={
                "message": "Message sent successfully! We'll get back to you within 24 hours.",
                "data": {
                    "first_name": first_name,
                    "last_name": last_name,
                    "email": email
                }
            }
        )

    except Exception as e:
        # Log the error (in production, use proper logging)
        print(f"Error sending contact form: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to send message. Please try again or contact us directly at info@asedoenergygroup.com."
        )
