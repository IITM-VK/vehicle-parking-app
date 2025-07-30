import smtplib
import traceback
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email import policy
from flask import current_app

def send_email(to, subject, body=None, html=None):
    try:
        sender_email = current_app.config.get("MAIL_DEFAULT_SENDER")
        smtp_server = current_app.config.get("MAIL_SERVER")
        smtp_port = current_app.config.get("MAIL_PORT")
        smtp_user = current_app.config.get("MAIL_USERNAME")
        smtp_password = current_app.config.get("MAIL_PASSWORD")
        use_tls = current_app.config.get("MAIL_USE_TLS", True)

        message = MIMEMultipart("alternative", policy=policy.SMTP)
        message['From'] = sender_email
        message['To'] = to
        message['Subject'] = subject

        if body:
            part1 = MIMEText(body, 'plain', 'utf-8')  
            message.attach(part1)
        if html:
            part2 = MIMEText(html, 'html', 'utf-8')
            message.attach(part2)

        server = smtplib.SMTP(smtp_server, smtp_port)
        if use_tls:
            server.starttls()
        server.login(smtp_user, smtp_password)

        server.sendmail(sender_email, to, message.as_bytes())
        server.quit()

        print(f"Email sent to {to}")
    except Exception as e:
        print(f"Failed to send email: {e}")
        traceback.print_exc()
