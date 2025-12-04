from .base_agent import BaseAgent
from ..config import Config
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

class Emailer(BaseAgent):
    def __init__(self):
        super().__init__("Emailer")

    def send_notification(self, subject: str, body: str):
        if not Config.EMAIL_SENDER or not Config.EMAIL_PASSWORD or not Config.EMAIL_RECIPIENT:
            self.log("Email credentials not set. Skipping email notification.")
            return

        self.log(f"Sending email to {Config.EMAIL_RECIPIENT}...")
        
        try:
            msg = MIMEMultipart()
            msg['From'] = Config.EMAIL_SENDER
            msg['To'] = Config.EMAIL_RECIPIENT
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(Config.EMAIL_SENDER, Config.EMAIL_PASSWORD)
            text = msg.as_string()
            server.sendmail(Config.EMAIL_SENDER, Config.EMAIL_RECIPIENT, text)
            server.quit()
            
            self.log("Email sent successfully.")
            
        except Exception as e:
            self.log(f"Failed to send email: {e}")

    def run(self, data: dict):
        # Legacy run method wrapper
        artifact_path = data.get('artifact_path')
        topic = data.get('topic', 'AI Research Update')
        try:
            with open(artifact_path, 'r') as f:
                content = f.read()
            self.send_notification(f"Swarm Update: {topic}", f"Here is the latest AI research blog post:\n\n{content[:2000]}...\n\n(See attachment or full file for more)")
        except Exception as e:
            self.log(f"Error in run: {e}")
