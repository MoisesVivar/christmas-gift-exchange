from email.message import EmailMessage
from models.Participant import Participant
from random import shuffle
from pathlib import Path
import imaplib
import smtplib
import ssl
import re


class EmailService:
    def __init__(self, email, password):
        self.email = email
        self.password = password
        self.template_path = Path("templates/email_template.html")
        self.html_template = self.load_html_template()
        self.context = ssl.create_default_context()
        self.smtp = None

    def __enter__(self):
        self.smtp = smtplib.SMTP_SSL(
            "smtp.gmail.com",
            465,
            context=self.context
        )
        self.smtp.login(self.email, self.password)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.smtp.quit()

    def load_html_template(self) -> str:
        return self.template_path.read_text(encoding="utf-8")

    def send_email(self, to: str, message: EmailMessage):
        self.smtp.sendmail(self.email, to, message.as_string())

    def create_email_message(
            self,
            _subject: str,
            _campaign_id: str,
            _giver: Participant,
            _receiver: Participant
    ) -> EmailMessage:
        # build the body (fallback if HTML is not rendered)
        body = f"Giver: {_giver.name}. Receiver : {_receiver.name}"

        message = EmailMessage()
        message['From'] = self.email
        message['To'] = _receiver.email
        message['Subject'] = _subject
        message["X-Exchange-Id"] = _campaign_id
        message.set_content(body)
        html_msg = (
            self.html_template
                .replace("{{participant_name}}", _giver.name)
                .replace("{{recipient_name}}", _receiver.name)
        )
        message.add_alternative(html_msg, subtype="html")
        return message

    def delete_exchange_emails(self, campaign_id):
        sent_folder = self.get_sent_folder()
        with imaplib.IMAP4_SSL("imap.gmail.com") as imap:
            imap.login(self.email, self.password)
            imap.select(sent_folder)
            status, data = imap.search(None, f'HEADER X-Exchange-Id "{campaign_id}"')

            if status != "OK":
                return 0

            deleted = 0
            msg_ids = data[0].split()

            # shuffle msg_ids before printing, otherwise we will spoil the assignments
            shuffle(msg_ids)
            for msg_id in msg_ids:
                # print message subjects. Audit only
                status, header = imap.fetch(msg_id, '(BODY.PEEK[HEADER.FIELDS (SUBJECT TO)])')
                print(header)
                imap.store(msg_id, "+FLAGS", "\\Deleted")
                deleted += 1

            imap.expunge()

        print(f"Deleted {deleted} emails from your sent folder")

    def get_sent_folder(self):
        with imaplib.IMAP4_SSL("imap.gmail.com") as imap:
            imap.login(self.email, self.password)
            status, mailboxes = imap.list()

            for mailbox in mailboxes:
                mailbox_str = mailbox.decode()
                if r"\Sent" in mailbox_str:
                    return mailbox_str.split('"')[-2]

        raise RuntimeError("Could not find Sent mailbox")

    @staticmethod
    def is_email(email: str) -> bool:
        pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
        return bool(re.fullmatch(pattern, email))

