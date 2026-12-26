import os
import imaplib
import email
from email.header import decode_header
from playbook.playbook import analyze_email, take_action
import requests

def fetch_emails():
    username = os.environ.get("IMAP_USERNAME", "rajankitma51@gmail.com")
    password = os.environ["IMAP_PASSWORD"]
    imap_url = 'imap.gmail.com'
    
    mail = imaplib.IMAP4_SSL(imap_url)
    mail.login(username, password)
    mail.select("inbox")

    status, messages = mail.search(None, 'ALL')
    email_ids = messages[0].split()

    for email_id in email_ids:
        try:
            status, msg_data = mail.fetch(email_id, '(RFC822)')
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    subject = msg["Subject"]
                    if subject is None:
                        email_subject = ""
                    else:
                        email_subject = decode_header(subject)[0][0]
                        if isinstance(email_subject, bytes):
                            email_subject = email_subject.decode(errors='ignore')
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

                    print(f"From: {email_from}\nSubject: {email_subject}\nBody: {email_body}\n")

                    # Send the email body to the Flask API for prediction
                    try:
                        response = requests.post('http://127.0.0.1:5000/predict', json={'text': email_body})  # Changed key to "text"
                        response.raise_for_status()  # Raise an error for bad status codes
                        prediction = response.json().get('prediction', 'unknown')
                    except requests.exceptions.RequestException as e:
                        print(f"HTTP request failed: {e}")
                        prediction = 'error'

                    if prediction == 1:
                        print(f"Phishing detected: {email_subject}")
                    else:
                        print(f"Safe email: {email_subject}")

                    take_action(mail, email_id, prediction, email_body, email_subject, email_from)
        except (imaplib.IMAP4.abort, imaplib.IMAP4.error) as e:
            print(f"IMAP error: {e}")
            # Attempt to reconnect and retry fetching the email
            try:
                mail = imaplib.IMAP4_SSL(imap_url)
                mail.login(username, password)
                mail.select("inbox")
            except Exception as re:
                print(f"Reconnection failed: {re}")
                break  # Break out of the loop if reconnection fails
        except Exception as e:
            print(f"General error: {e}")

    mail.logout()

if __name__ == "__main__":
    fetch_emails()
