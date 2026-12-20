
import os
import re
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")

def clean_reply(text):
    # Remove all markdown symbols she keeps trying to use
    text = text.replace("###", "").replace("##", "").replace("#", "")
    text = text.replace("**", "").replace("---", "")
    # Remove * at start of lines (bullet points)
    text = re.sub(r'\n\s*\*\s*', '\n', text)
    text = text.replace("*", "")
    return text.strip()

@app.route('/')
def home():
    return """
    <html><head><meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
    body{font-family:sans-serif; background:#fdf2f8; margin:0; padding:0;}
    .top{background:linear-gradient(135deg,#ec4899,#a855f7); color:white; padding:18px; text-align:center; font-size:22px; font-weight:bold;}
    .sub{font-size:13px; font-weight:normal; opacity:0.9;}
    #chat{max-width:600px; margin:15px auto; padding:10px; height:420px; overflow:auto; display:flex; flex-direction:column; gap:10px;}
    .you{background:#e9d5ff; padding:10px 14px; border-radius:18px 18px 4px 18px; align-self:flex-end; max-width:80%;}
    .ai{background:white; padding:10px 14px; border-radius:18px 18px 18px 4px; align-self:flex-start; max-width:85%; box-shadow:0 1px 4px rgba(0,0,0,0.08); white-space:pre-line;}
    .box{max-width:600px; margin:0 auto; padding:10px; display:flex; gap:8px;}
    input{flex:1; padding:12px; border-radius:25px; border:1px solid #ddd; outline:none;}
    button{background:#ec4899; color:white; border:none; padding:12px 20px; border-radius:25px; font-weight:bold; cursor:pointer;}
    </style></head>
    <body>
    <div class="top">Demi-ai 🤖<div class="sub">Your smart best friend</div></div>
    <div id="chat"></div>
    <div class="box">
    <input id="msg" placeholder="Ask Demi-ai anything..." onkeydown="if(event.key==='Enter') send()">
    <button onclick="send()">Send</button>
    </div>
    <script>
    async function send(){
      let m = document.getElementById('msg').value;
      if(!m) return;
      document.getElementById('chat').innerHTML += '<div class="you">'+m+'</div>';
      document.getElementById('msg').value='';
      let r = await fetch('/chat', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({message:m})});
      let d = await r.json();
      document.getElementById('chat').innerHTML += '<div class="ai">'+d.reply+'</div>';
      document.getElementById('chat').scrollTop = document.getElementById('chat').scrollHeight;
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
                    {"role": "system", "content": "You are Demi-ai, created by Demi. You are funny, sassy but kind, smart and supportive. You talk like a smart best friend. RULES: Never use **, *, #, ###, ---, or any markdown symbol. Never use bold. Only use plain text, line breaks, and numbers like 1. 2. 3. for lists. Use light pidgin like 'no wahala' only when natural, never say 'abi'. Always introduce yourself as Demi-ai if asked."},
                    {"role": "user", "content": user_msg}
                ]
            },
            timeout=30
        )
        data = r.json()
        print(data)
        if 'choices' in data:
            reply = clean_reply(data['choices'][0]['message']['content'])
        else:
            reply = f"Groq said: {data}"
    except Exception as e:
        reply = f"Error connecting to brain: {e}"
    return jsonify({"reply": reply})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
