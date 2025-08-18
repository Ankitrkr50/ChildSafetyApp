import imaplib
import email
from email.header import decode_header
from playbook import analyze_email, take_action

def fetch_emails():
    username = 'rajankitma@gmail.com'
    password = 'ybnhqbsttqdjhktr'
    imap_url = 'imap.gmail.com'
    
    mail = imaplib.IMAP4_SSL(imap_url)
    mail.login(username, password)
    mail.select("inbox")

    status, messages = mail.search(None, 'ALL')
    email_ids = messages[0].split()

    for email_id in email_ids:
        status, msg_data = mail.fetch(email_id, '(RFC822)')
        for response_part in msg_data:
            if isinstance(response_part, tuple):
                msg = email.message_from_bytes(response_part[1])
                email_subject = decode_header(msg["Subject"])[0][0]
                if isinstance(email_subject, bytes):
                    email_subject = email_subject.decode()
                email_from = msg.get("From")
                email_body = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        content_type = part.get_content_type()
                        content_disposition = str(part.get("Content-Disposition"))
                        if "attachment" not in content_disposition:
                            try:
                                email_body = part.get_payload(decode=True).decode()
                            except:
                                pass
                else:
                    email_body = msg.get_payload(decode=True).decode()
                
                print(f"From: {email_from}\nSubject: {email_subject}\nBody: {email_body}\n")
                prediction = analyze_email(email_body)
                take_action(prediction, email_body, email_id)

    mail.logout()

if __name__ == "__main__":
    fetch_emails()
