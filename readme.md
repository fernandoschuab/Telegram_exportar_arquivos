1. vá em compose.yaml e altere:
a) API_ID e API_HASH (você consegue em https://my.telegram.org/auth após fazer login)
b) ajuste caminhos de 
:/app/session 
:/app/output
:/app/export_zips.py

2. inicie docker e entre terminal e dê comando:
cd session
python3 login.py

e faça login Telegram

Reinicie o container


