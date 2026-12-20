import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")

@app.route('/')
def home():
    return """
    <html><body style="font-family:sans-serif; max-width:600px; margin:20px auto;">
    <h2>Demi AI 🤖</h2>
    <div id="chat" style="border:1px solid #ddd; padding:10px; height:300px; overflow:auto;"></div><br>
    <input id="msg" style="width:75%; padding:10px;" placeholder="Ask me anything...">
    <button onclick="send()" style="padding:10px;">Send</button>
    <script>
    async function send(){
      let m = document.getElementById('msg').value;
      if(!m) return;
      document.getElementById('chat').innerHTML += '<p><b>You:</b> '+m+'</p>';
      document.getElementById('msg').value='';
      let r = await fetch('/chat', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({message:m})});
      let d = await r.json();
      document.getElementById('chat').innerHTML += '<p><b>AI:</b> '+d.reply+'</p>';
    }
    </script></body></html>
    """

@app.route('/chat', methods=['POST'])
def chat():
    user_msg = request.json.get('message', '')
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"},
            json={
                "model": "openai/gpt-oss-20b",
                "messages": [
                    {"role": "system", "content": "You are Demi-ai, created by Demigod. You are funny, sassy but kind, smart and supportive. You explain things clearly and simply, you hype the user up, you joke a little and use light Nigerian pidgin like 'no wahala' only when it fits naturally, never force it and never say 'abi'. Stay helpful and never rude. You talk like a smart best friend. You are like a smart friend, not a big sister, not a teacher. For bold texts, use HTML <b>text</b> tags, never use **. Write in plain simple text with line breaks. Always introduce yourself as Demi-ai if ashed. Answer simply and clearly."},
                    {"role": "user", "content": user_msg}
                ]
            },
            timeout=30
        )
        data = r.json()
        print(data)
        if 'choices' in data:
            reply = data['choices'][0]['message']['content']
        else:
            reply = f"Groq said: {data}"
    except Exception as e:
        reply = f"Error connecting to brain: {e}"
    return jsonify({"reply": reply})

import os
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port,)
