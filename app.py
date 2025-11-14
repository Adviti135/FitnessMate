from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from chatbot import FitnessChatbot

app = Flask(__name__, template_folder="template", static_folder="static")
CORS(app)


chatbot = FitnessChatbot()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message')
    response = chatbot.get_response(user_message)
    return jsonify({'response': response})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)









'''from flask import Flask, render_template, request, jsonify
from chatbot import FitnessChatbot
import os
from flask import Flask, request, jsonify, render_template
#from flask_cors import CORS



app = Flask(__name__, static_folder='static', template_folder='template')
#CORS(app)
# Initialize chatbot
bot = FitnessChatbot(data_path='data/')

@app.route('/')
def home():
    """Serve the web UI."""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Receive user message, get response, and send JSON reply."""
    user_text = request.json.get('message', '')
    
    if not user_text.strip():
        return jsonify({"answer": "Please type something!"})
    
    response = bot.get_response(user_text)
    
    # Save to chat history
    bot.update_history(user_text, response['answer'])
    
    return jsonify({
        "answer": response['answer'],
        "confidence": response['confidence']
    })

if __name__ == '__main__':
    # Ensure data folder exists
    if not os.path.exists('data'):
        os.makedirs('data')

    app.run(host='0.0.0.0', port=5000, debug=True)'''
