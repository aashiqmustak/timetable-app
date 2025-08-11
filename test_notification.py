from twilio.rest import Client

# TWILIO_ACCOUNT_SID = ""
# TWILIO_AUTH_TOKEN = ""
# TWILIO_WHATSAPP_NUMBER = ""  # Twilio sandbox number


client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

message = client.messages.create(
    from_=TWILIO_WHATSAPP_NUMBER,
    body="i love u d pondatew",
    to="+916383226164"
)

print(f"Message sent! SID: {message.sid}")
