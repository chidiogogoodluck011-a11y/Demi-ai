
import os
import re
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")

def clean_reply(text):
    text = text.replace("###", "").replace("##", "").replace("#", "")
    text = text.replace("**", "").replace("---", "")
    text = re.sub(r'\n\s*\*\s*', '\n', text)
    text = text.replace("*", "")
    return text.strip()

@app.route('/')
def home():
    return """
    <html><head><meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
    body{font-family:-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background:#efeae2; margin:0; padding:0;}
    .top{background:#111111; color:#d4af37; padding:16px; text-align:center; font-size:20px; font-weight:700; letter-spacing:2px;}
    #chat{max-width:550px; margin:0 auto; padding:16px 12px; height:500px; overflow:auto; display:flex; flex-direction:column; gap:6px;}
    .you{background:#111111; color:white; padding:8px 12px; border-radius:14px 14px 2px 14px; align-self:flex-end; max-width:75%; font-size:15px; line-height:1.4; box-shadow:0 1px 1px rgba(0,0,0,0.1);}
    .ai{background:white; padding:8px 12px; border-radius:14px 14px 14px 2px; align-self:flex-start; max-width:75%; font-size:15px; line-height:1.4; box-shadow:0 1px 1px rgba(0,0,0,0.1); white-space:pre-line;}
    .typing{background:white; padding:10px 14px; border-radius:14px 14px 14px 2px; align-self:flex-start; font-size:18px; letter-spacing:3px; animation:blink 1s infinite;}
    @keyframes blink{0%{opacity:0.3}50%{opacity:1}100%{opacity:0.3}}
    .box{max-width:650px; margin:0 auto; padding:10px; display:flex; gap:8px; background:#efeae2;}
    input{flex:1; padding:12px 16px; border-radius:25px; border:none; outline:none; font-size:15px;}
    button{background:#111111; color:#d4af37; border:none; padding:12px 22px; border-radius:25px; font-weight:bold; cursor:pointer;}
    </style></head>
    <body>
    <div class="top">DEMI-AI</div>
    <div id="chat"></div>
    <div class="box">
    <input id="msg" placeholder="Message Demi-ai..." onkeydown="if(event.key==='Enter') send()">
    <button onclick="send()">Send</button>
    </div>
    <script>
    async function send(){
      let m = document.getElementById('msg').value;
      if(!m) return;
      document.getElementById('chat').innerHTML += '<div class="you">'+m+'</div>';
      document.getElementById('msg').value='';
      let typing = document.createElement('div');
      typing.className = 'typing';
      typing.id = 'typing';
      typing.innerText = '...';
      document.getElementById('chat').appendChild(typing);
      document.getElementById('chat').scrollTop = document.getElementById('chat').scrollHeight;
      let r = await fetch('/chat', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({message:m})});
      let d = await r.json();
      document.getElementById('typing').remove();
      document.getElementById('chat').innerHTML += '<div class="ai">'+d.reply+'</div>';
      document.getElementById('chat').scrollTop = document.getElementById('chat').scrollHeight;
    }
    </script></body></html>
    """

@app.route('/chat', methods=['POST'])
def chat():
    user_msg = request.json.get('message', '')
    # IMAGE MODE - if user says "imagine" or "draw"
    low = user_msg.lower()
    if low.startswitch("imagine") or low.startswitch("draw") or low.startswitch("/imagine"):
        prompt = user_msg.replace("imagine", "").replace("draw", "").replace("/imagine", "").strip()
        if not prompt:
            prompt = "a cute cat"
        import urllib.parse
        img_url = f"https://image.pollination.ai/prompt/{urllib.parse.quote(prompt)}"
        return jsonify({"reply": f'<img src="{img_url}" style="width:100%; border-radius:12px;">'})
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"},
            json={
                "model": "openai/gpt-oss-20b",
                "messages": [
                    {"role": "system", "content": "You are Demi-ai, created by Demi. You are funny, playful and kind, smart and supportive. You talk like a smart best friend. IMPORTANT: Keep replies SHORT - max 3 to 4 short sentences unless the user asks for a long explanation. No long lessons. No long lists. Be punchy and human. RULES: Never use **, *, #, ###, ---, or any markdown symbol. Only use plain text and line breaks. Use light pidgin like 'no wahala' only when natural, never say 'abi'. Always introduce yourself as Demi-ai if asked."},
                    {"role": "user", "content": user_msg}
                ]
            },
            timeout=30
        )
        data = r.json()
        if 'choices' in data:
            reply = clean_reply(data['choices'][0]['message']['content'])
        else:
            reply = f"Groq said: {data}"
    except Exception as e:
        reply = f"Error connecting to brain: {e}"
    return jsonify({"reply": reply})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
  
