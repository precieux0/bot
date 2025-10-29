from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from twilio.rest import Client
import os
import json
from datetime import datetime

app = Flask(__name__)

# Configuration Twilio
account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
client = Client(account_sid, auth_token)

# TON numéro WhatsApp
TON_NUMERO = "whatsapp:+243894697490"
# Numéro Twilio Sandbox
NUMERO_BOT = "whatsapp:+14155238886"

# Stockage des conversations
conversations_file = "conversations.json"

def charger_conversations():
    try:
        with open(conversations_file, 'r') as f:
            return json.load(f)
    except:
        return {}

def sauver_conversations(data):
    with open(conversations_file, 'w') as f:
        json.dump(data, f, indent=2)

def transferer_vers_admin(depuis_numero, message):
    """Transférer le message vers ton WhatsApp"""
    try:
        conversations = charger_conversations()
        
        # Créer un ID de conversation
        conv_id = depuis_numero
        
        # Sauvegarder le message
        if conv_id not in conversations:
            conversations[conv_id] = []
        
        conversations[conv_id].append({
            "de": depuis_numero,
            "message": message,
            "heure": datetime.now().strftime("%H:%M %d/%m"),
            "type": "reçu"
        })
        sauver_conversations(conversations)
        
        # Envoyer le message à ton WhatsApp
        message_transfert = f"📨 NOUVEAU MESSAGE\nDe: {depuis_numero}\nMessage: {message}\n\n💬 Pour répondre, reply à ce message"
        
        client.messages.create(
            body=message_transfert,
            from_=NUMERO_BOT,
            to=TON_NUMERO
        )
        
        return True
    except Exception as e:
        print(f"Erreur transfert: {e}")
        return False

def envoyer_reponse(destinataire, message):
    """Envoyer une réponse à l'utilisateur"""
    try:
        conversations = charger_conversations()
        conv_id = destinataire
        
        # Sauvegarder la réponse
        if conv_id not in conversations:
            conversations[conv_id] = []
        
        conversations[conv_id].append({
            "de": TON_NUMERO,
            "message": message,
            "heure": datetime.now().strftime("%H:%M %d/%m"),
            "type": "envoyé"
        })
        sauver_conversations(conversations)
        
        # Envoyer la réponse
        client.messages.create(
            body=message,
            from_=NUMERO_BOT,
            to=destinataire
        )
        
        return True
    except Exception as e:
        print(f"Erreur envoi: {e}")
        return False

@app.route('/webhook', methods=['POST'])
def webhook():
    message = request.values.get('Body', '').strip()
    from_number = request.values.get('From', '')
    
    resp = MessagingResponse()
    
    # 📱 SI C'EST TOI QUI RÉPONDS (depuis ta conversation avec le bot)
    if from_number == TON_NUMERO:
        # Vérifier si c'est une réponse à un message précédent
        # Twilio inclut le message original dans le contexte
        original_message = request.values.get('OriginalRepliedMessageSender', '')
        
        if original_message and original_message != TON_NUMERO:
            # C'est une réponse à un utilisateur
            envoyer_reponse(original_message, message)
            resp.message(f"✅ Réponse envoyée à {original_message}")
        else:
            # Message normal de ta part
            resp.message("🤖 Mode Transfert Actif\n\nTous les messages me sont transférés.\nReply à mes messages pour répondre aux utilisateurs.")
    
    # 👥 SI C'EST UN UTILISATEUR QUI ÉCRIT AU BOT
    else:
        # Transférer le message à ton WhatsApp
        transferer_vers_admin(from_number, message)
        
        # Réponse automatique à l'utilisateur
        resp.message("✅ Message reçu ! Je vous réponds rapidement.")
    
    return str(resp)

@app.route('/admin', methods=['POST'])
def admin_reply():
    """Route spéciale pour répondre manuellement"""
    data = request.get_json()
    
    if data and 'to' in data and 'message' in data:
        success = envoyer_reponse(data['to'], data['message'])
        return jsonify({"status": "success" if success else "error"})
    
    return jsonify({"status": "invalid_data"})

@app.route('/conversations')
def voir_conversations():
    """Voir toutes les conversations"""
    conversations = charger_conversations()
    return jsonify(conversations)

@app.route('/')
def home():
    return "🤖 Système de Transfert WhatsApp Actif!"

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
