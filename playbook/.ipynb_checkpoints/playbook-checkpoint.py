import requests
import json
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import imaplib

def analyze_email(email_text):
    print("Analyzing email...")
    url = "http://127.0.0.1:5000/predict"
    headers = {"Content-Type": "application/json"}
    data = {"email_text": email_text}

    try:
        response = requests.post(url, headers=headers, data=json.dumps(data))
        response.raise_for_status()
        print(f"Response status code: {response.status_code}")
        print(f"Response content: {response.content}")
        prediction = response.json().get("prediction")
        if prediction is None:
            print("Error: No prediction found in the response.")
            return "Unknown"
        return "phishing" if prediction == 1 else "safe"
    except requests.RequestException as e:
        print(f"HTTP request failed: {e}")
        return "Error"

def take_action(mail, email_id, prediction, email_body, email_subject, email_from):
    if prediction == "phishing":
        print("Phishing email detected. Taking action...")
        # Move the email to spam
        result = mail.store(email_id, '+X-GM-LABELS', '\\Spam')
        if result[0] == 'OK':
            print("Email successfully moved to spam.")
        else:
            print("Failed to move email to spam.")
        # Send alert email
        send_alert_email(email_body, email_subject, email_from)
    else:
        print("Email is safe.")

def send_alert_email(email_body, email_subject, email_from):
    alert_email = "rajankitma07@gmail.com"
    sender_email = "myprojects.create@gmail.com"
    sender_password = "wbtqybpjhbvvgkrp"
    smtp_server = "smtp.gmail.com"
    smtp_port = 587

    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = alert_email
    msg["Subject"] = "Phishing Email Alert"

    body = f"A phishing email has been detected:\n\nFrom: {email_from}\nSubject: {email_subject}\nBody: {email_body}"
    msg.attach(MIMEText(body, "plain"))

    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, alert_email, msg.as_string())
        server.quit()
        print("Alert email sent successfully.")
    except Exception as e:
        print(f"Failed to send alert email: {e}")
