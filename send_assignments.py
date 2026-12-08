from email_helpers.EmailService import EmailService
from participants import participants
from Participant import Participant
from dotenv import load_dotenv
from random import shuffle
import uuid
import os

# env variables
load_dotenv()
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
DELETE_ASSIGNMENTS = os.getenv("DELETE_ASSIGNMENTS")
EMAIL_SUBJECT = os.getenv("EMAIL_SUBJECT")

# shuffle the participant list twice to be safe :D
shuffle(participants)
shuffle(participants)

with EmailService(SENDER_EMAIL, SENDER_PASSWORD) as mailer:
    # create a campaign id
    campaign_id = str(uuid.uuid4())
    # send assignments to all participants
    for i in range(len(participants)):
        participant1 = Participant(participants[i - 1]["name"], participants[i - 1]["email"])
        participant2 = Participant(participants[i]["name"], participants[i]["email"])
        # build the message (participant1 gives to participant 2)
        msg = mailer.create_email_message(EMAIL_SUBJECT, campaign_id, participant1, participant2)
        # send email to participant 1
        mailer.send_email(participant1.email, msg)

    # If you want to remove sent emails.
    if DELETE_ASSIGNMENTS:
        mailer.delete_exchange_emails(campaign_id)




