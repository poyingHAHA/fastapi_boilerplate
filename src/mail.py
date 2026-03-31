from src.config import Config
import resend
import logging

class MailService:
    def __init__(self):
        resend.api_key = Config.RESEND_API_KEY

    async def send_email(self, to: str, subject: str, html: str):
        try:
            await resend.Emails.send({
                "from": "onboarding@resend.dev",
                "to": to,
                "subject": subject,
                "html": html
            })
        except Exception as e:
            logging.exception(f"Error sending email: {e}")
            return f"Failed to send email: {str(e)}"
        return "Email sent successfully"