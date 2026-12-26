import os
import smtplib
from email.message import EmailMessage


def enviar_email(destinatario, assunto, mensagem):

    remetente = os.getenv("MAIL_USERNAME")
    senha = os.getenv("MAIL_PASSWORD")

    if not remetente or not senha:
        raise ValueError("Gmail não configurado.")

    email = EmailMessage()

    email["From"] = remetente
    email["To"] = destinatario
    email["Subject"] = assunto

    email.set_content(mensagem)

    with smtplib.SMTP(
        "smtp.gmail.com", 587, timeout=30
    ) as servidor:

        servidor.starttls()
        servidor.login(remetente, senha)
        servidor.send_message(email)