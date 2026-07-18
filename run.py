from google_api import create_service

client_secret_file = 'credentials.json'
API_SERVICE_NAME = 'gmail'
API_VERSION = 'v1'
SCOPES = ['http://mail.google.com/']
SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]
service = create_service(client_secret_file,API_SERVICE_NAME, API_VERSION, SCOPES)

results = service.users().messages().list(userId="me",maxResults=5).execute()
print(results)