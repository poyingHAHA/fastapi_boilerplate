from celery import Celery
from src.mail import MailService
from asgiref.sync import async_to_sync
import logging

c_app = Celery()
c_app.config_from_object("src.config")

@c_app.task()
def send_email(to: str, subject: str, html: str):
    mail_service = MailService()
    async_to_sync(mail_service.send_email)(to, subject, html)
    logging.info(f"Email sent to {to} with subject '{subject}'")