import requests
import json
import base64
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import imaplib
import email  

def analyze_email(email_text):
    print("Analyzing email...")
    url = "http://127.0.0.1:5000/predict"
    headers = {"Content-Type": "application/json"}
    data = {"text": email_text}  

    try:
        response = requests.post(url, headers=headers, data=json.dumps(data))
        response.raise_for_status()
        print(f"Response status code: {response.status_code}")
        print(f"Response content: {response.content}")
        
        # Debugging print
        prediction = response.json().get("prediction")
        print(f"Raw prediction value: {prediction} (Type: {type(prediction)})")
        
        if prediction is None:
            print("Error: No prediction found in the response.")
            return "Unknown"
        
        # Explicitly convert integer to string label
        result = "phishing" if prediction == 1 else "safe"
        print(f"Processed prediction: {result}")  
        
        return result
        
    except requests.RequestException as e:
        print(f"HTTP request failed: {e}")
        return "Error"

# Create a Jira ticket if a phishing email is detected
def create_jira_ticket(email_subject, email_body, email_from):
    jira_url = "https://rajankitma.atlassian.net/rest/api/3/issue"
    api_token = "ATATT3xFfGF0_yJEwH7on67wteagRSENnOiutek_gToSw0ISYBqLkTB4YHtmmjq49GSPFjvXa5-pT5S2hpKM8-4e-pBH1395XiouMLefry55HniMYQbDAWg_Y0gDn1xmuFeffYqaZsPUSI5kxLbuts_kzZgjKQ2k2Tq3nXNRz_1Om2tWXllJtgE"
    email = "rajankitma@gmail.com"

    auth = f"{email}:{api_token}"
    auth_header = base64.b64encode(auth.encode("utf-8")).decode("utf-8")

    headers = {
        "Authorization": f"Basic {auth_header}",
        "Content-Type": "application/json"
    }

    # Constructing the ADF format for the description
    description_adf = {
        "type": "doc",
        "version": 1,
        "content": [
            {
                "type": "paragraph",
                "content": [
                    {
                        "type": "text",
                        "text": f"A phishing email has been detected:\n\nFrom: {email_from}\nSubject: {email_subject}\nBody:\n{email_body}"
                    }
                ]
            }
        ]
    }

    data = {
        "fields": {
            "project": {
                "key": "IN"  
            },
            "summary": f"Phishing Alert: {email_subject}",
            "description": description_adf,  
            "issuetype": {
                "name": "Initiative"  
            },
            "priority": {
                "name": "High"  
            },
            "labels": [
                "phishing",
                "alert"
            ]
        }
    }

    response = requests.post(jira_url, headers=headers, json=data)  

    if response.status_code == 201:
        print("Jira ticket created successfully:", response.json())
    else:
        print(f"Failed to create Jira ticket: {response.status_code}, {response.text}")


def take_action(mail, email_id, prediction, email_body, email_subject, email_from):
    print(f"Received prediction: {prediction} (Type: {type(prediction)})")  
    
    # Handle both integer and string predictions
    if prediction == 1 or prediction == "phishing":
        print("Phishing email detected. Taking action...")
        # Move the email to spam
        result = mail.store(email_id, '+X-GM-LABELS', '\\Spam')
        if result[0] == 'OK':
            print("Email successfully moved to spam.")
        else:
            print("Failed to move email to spam.")
        # Send an alert email
        send_alert_email(email_body, email_subject, email_from)
        # Create a Jira ticket
        create_jira_ticket(email_subject, email_body, email_from)
    elif prediction == 0 or prediction == "safe":
        print("Email is safe.")
    else:
        print(f"Error: Unknown prediction result '{prediction}'. No action taken.")

# Send alert email when a phishing email is detected
def send_alert_email(email_body, email_subject, email_from):
    alert_email = "rajankitma07@gmail.com"
    sender_email = "rajankitma51@gmail.com"
    sender_password = "spbbkirhzprqdtum"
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

# Process each email to detect phishing and take action
def process_email(mail, email_id):
    status, msg_data = mail.fetch(email_id, '(RFC822)')
    for response_part in msg_data:
        if isinstance(response_part, tuple):
            msg = email.message_from_bytes(response_part[1])  
            email_subject = msg["Subject"]
            email_from = msg.get("From")
            email_body = ""

            if msg.is_multipart():
                for part in msg.walk():
                    content_type = part.get_content_type()
                    content_disposition = str(part.get("Content-Disposition"))
                    if "attachment" not in content_disposition:
                        try:
                            payload = part.get_payload(decode=True)
                            if payload is not None:
                                email_body = payload.decode('utf-8', errors='ignore')
                        except UnicodeDecodeError:
                            email_body = payload.decode('latin-1')
            else:
                payload = msg.get_payload(decode=True)
                if payload is not None:
                    try:
                        email_body = payload.decode('utf-8', errors='ignore')
                    except UnicodeDecodeError:
                        email_body = payload.decode('latin-1')

            # Analyze the email and take action
            prediction = analyze_email(email_body)
            take_action(mail, email_id, prediction, email_body, email_subject, email_from)

# Fetch emails from the inbox
def fetch_emails():
    username = 'rajankitma51@gmail.com'
    password = 'spbbkirhzprqdtum'
    imap_url = 'imap.gmail.com'

    mail = imaplib.IMAP4_SSL(imap_url)
    mail.login(username, password)
    mail.select("inbox")

    status, messages = mail.search(None, 'ALL')
    email_ids = messages[0].split()

    for email_id in email_ids:
        process_email(mail, email_id)

    mail.logout()

if __name__ == "__main__":
    fetch_emails()
