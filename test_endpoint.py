import requests
response = requests.post("http://127.0.0.1:8000/api/v1/chat", json={"message": "Who are the cardiologists available at the hospital?"})
print(response.json())
