from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import os

app = Flask(__name__)

@app.route('/webhook', methods=['POST'])
def webhook():
    message = request.values.get('Body', '').lower().strip()
    
    # LOGIQUE DE PARRAINAGE
    if 'bonjour' in message:
        response = "👋 Bonjour ! Bienvenue sur notre bot de parrainage WhatsApp."
    elif 'parrain' in message or 'parrainage' in message:
        response = "🎯 **SYSTÈME DE PARRAINAGE**\n\nVotre code unique: BOT243\n\nPartagez ce code à 3 amis et gagnez 10€ chacun !"
    elif 'code' in message:
        response = "🔑 Votre code personnel: CD243\nUtilisez 'parrain' pour les détails"
    elif 'congo' in message or '243' in message:
        response = "🇨🇩 Félicitations ! Code spécial Congo: KINSHASA243"
    elif 'aide' in message or 'help' in message:
        response = "❓ **COMMANDES DISPONIBLES:**\n• bonjour - Accueil\n• parrain - Système de parrainage\n• code - Votre code\n• congo - Code spécial"
    else:
        response = "✅ Message reçu ! Tapez 'aide' pour voir les options disponibles."
    
    resp = MessagingResponse()
    resp.message(response)
    return str(resp)

@app.route('/')
def home():
    return "🤖 Bot WhatsApp de Parrainage Actif!"

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
