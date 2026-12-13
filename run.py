from services.ParticipantsService import ParticipantsService
from services.EmailService import EmailService
from services.ExcelService import ExcelService
from dotenv import load_dotenv
import uuid
import os

# env variables
load_dotenv()
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
DELETE_ASSIGNMENTS = os.getenv("DELETE_ASSIGNMENTS").strip().lower() == 'true'
EMAIL_SUBJECT = os.getenv("EMAIL_SUBJECT")

# services
participants_service = ParticipantsService()
excel_service = ExcelService()

# read the participants from the 'participants.xlsx' excel file
participants, families_count = excel_service.get_participants_list()

# get the best cycle of participants
participants = participants_service.get_best_participants_cycle(participants, families_count)

with EmailService(SENDER_EMAIL, SENDER_PASSWORD) as mailer:
    # create a campaign id
    campaign_id = str(uuid.uuid4())
    # send assignments to all participants
    for i in range(len(participants)):
        participant1 = participants[i - 1]
        participant2 = participants[i]
        # build the message (participant1 gives to participant 2)
        msg = mailer.create_email_message(EMAIL_SUBJECT, campaign_id, participant1, participant2)
        # send email to participant 1
        mailer.send_email(participant1.email, msg)

    # If you want to remove sent emails.
    if DELETE_ASSIGNMENTS:
        mailer.delete_exchange_emails(campaign_id)




