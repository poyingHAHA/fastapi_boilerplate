from dotenv import load_dotenv
import resend
import os

# Load .env file (finds it in the current or parent directories by default)
load_dotenv()


resend.api_key = os.getenv("RESEND_API_KEY")

r = resend.Emails.send({
    "from": "onboarding@resend.dev",
    "to": "poying.code@gmail.com",
    "subject": "Hello World",
    "html": "<p>Congrats on sending your <strong>first email</strong>!</p>"
})


print("Email sent successfully")