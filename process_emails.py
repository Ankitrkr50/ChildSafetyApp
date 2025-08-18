from playbook.playbook import analyze_email, take_action

def process_emails(emails):
    processed_emails = set()  
    for email_text in emails:
        if email_text in processed_emails:
            continue  
        processed_emails.add(email_text)
        
        print(f"Processing email: {email_text}")  
        try:
            prediction = analyze_email(email_text)
            take_action(prediction, email_text)
        except Exception as e:
            print(f"Error processing email: {email_text}\n{e}")

if __name__ == "__main__":
    emails = [
        "This is a phishing email. Click here to verify your account.",
        "This is a phishing email. Click here to verify your account.",  
        "Hello, I hope you're having a great day!"
    ]
    process_emails(emails)
