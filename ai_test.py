from flask import Flask, request, jsonify
import urllib.request
import urllib.error
import json
import os
import base64

app = Flask(__name__)

HTML = r'''
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">
<title>AI Companion</title>
<script src="https://js.puter.com/v2/"></script>

<style>
#loadingScreen{
    position:fixed;
    inset:0;
    background:
    radial-gradient(circle at top,#25254a,#090910 60%);
    z-index:9999;
    display:flex;
    align-items:center;
    justify-content:center;
    color:white;
}

.loader-box{
    text-align:center;
    animation:fadeIn 1s ease;
}

.logo{
    width:90px;
    height:90px;
    margin:auto;
    border-radius:50%;
    display:flex;
    align-items:center;
    justify-content:center;
    font-size:45px;
    background:linear-gradient(135deg,#6366f1,#ec4899);
    box-shadow:0 0 40px #6366f1;
}

.loader-box h1{
    margin:20px 0 5px;
    font-size:32px;
}

.loader-box p{
    color:#aaa;
    margin-bottom:25px;
}

.loading-bar{
    width:220px;
    height:8px;
    background:#222;
    border-radius:20px;
    overflow:hidden;
    margin:auto;
}

.loading-fill{
    height:100%;
    width:0%;
    background:linear-gradient(90deg,#6366f1,#ec4899);
    animation:load 2.5s forwards;
}

.loader-box span{
    display:block;
    margin-top:15px;
    letter-spacing:5px;
    font-size:12px;
    color:#aaa;
}

@keyframes load{
    from{width:0}
    to{width:100%}
}

@keyframes fadeIn{
    from{
        opacity:0;
        transform:scale(.8);
    }
    to{
        opacity:1;
        transform:scale(1);
    }
}

:root{
 --accent:#6366f1;
 --background:#090910;
 --panel:rgba(20,20,32,.96)
}

*{box-sizing:border-box}

body{
 margin:0;
 height:100vh;
 overflow:hidden;
 background:var(--background);
 color:white;
 font-family:Arial,sans-serif
}

.app{
 height:100vh;
 display:flex;
 flex-direction:column
}

.header{
 height:65px;
 flex:none;
 display:flex;
 align-items:center;
 padding:0 12px;
 background:rgba(10,10,18,.96);
 border-bottom:1px solid rgba(255,255,255,.08);
 position:fixed;
 top:0;
 left:0;
 right:0;
 z-index:100;
}

.avatar{
 width:40px;
 height:40px;
 border-radius:50%;
 display:flex;
 align-items:center;
 justify-content:center;
 background:var(--accent);
 margin-right:10px;
 font-size:20px
}

.title{
 flex:1
}

.title b{
 display:block;
 font-size:16px
}

.status{
 font-size:11px;
 color:#6cff9b
}

/* TOP BUTTON AREA */

.top-buttons{
    margin-left:auto;
    display:flex;
    align-items:center;
    justify-content:flex-end;
    gap:8px;
}


/* TOP BUTTONS */

.top-button{
    width:44px;
    height:44px;
    flex:none;
    display:flex;
    align-items:center;
    justify-content:center;

    border:none;
    border-radius:14px;

    color:white;
    font-size:20px;

    background:rgba(255,255,255,0.08);
    backdrop-filter:blur(15px);

    box-shadow:
    0 4px 20px rgba(0,0,0,.35),
    inset 0 0 12px rgba(255,255,255,.08);

    transition:
    transform .2s ease,
    box-shadow .2s ease,
    background .2s ease;
}


.top-button:hover{
    background:rgba(99,102,241,.35);

    box-shadow:
    0 0 20px var(--accent);

    transform:translateY(-2px);
}


.top-button:active{
    transform:scale(.9);
}

#chat{
 position:fixed;
 top:65px;
 bottom:70px;
 left:0;
 right:0;
 overflow-y:auto;
 padding:20px 14px 30px;
 scroll-behavior:smooth;
}

.message{
 display:flex;
 margin:12px 0
}

.message.user{
 justify-content:flex-end
}

.bubble{
 max-width:82%;
 padding:12px 15px;
 border-radius:18px;
 line-height:1.5;
 white-space:pre-wrap;
 overflow-wrap:anywhere
}

.ai .bubble{
 background:rgba(255,255,255,.08);
 border-bottom-left-radius:5px
}

.user .bubble{
 background:var(--accent);
 border-bottom-right-radius:5px
}

.input-area{
 position:fixed;
 bottom:0;
 left:0;
 right:0;
 height:70px;
 padding:10px;
 background:linear-gradient(
   transparent,
   rgba(5,5,10,.98) 30%
 );
 z-index:90;
}

.input-box{
 max-width:700px;
 margin:auto;
 display:flex;
 gap:7px;
 background:var(--panel);
 border:1px solid rgba(255,255,255,.1);
 border-radius:18px;
 padding:7px
}

textarea{
 width:100%;
 resize:none;
 border:0;
 outline:0;
 background:#11111c;
 color:white;
 font-size:15px;
 padding:11px;
 border-radius:12px
}

.input-box textarea{
 background:transparent
}

.send{
    width:50px;
    height:50px;
    border-radius:17px;
    background:
    linear-gradient(
        135deg,
        var(--accent),
        #a855f7
    );
    border:none;
    color:white;
    font-size:22px;
    display:flex;
    align-items:center;
    justify-content:center;
    box-shadow:
    0 0 25px rgba(99,102,241,.6);
    transition:.25s;
}

.send:hover{
    transform:rotate(-8deg) scale(1.08);
}

.send:active{
    transform:scale(.85);
}

.sidebar{
 position:fixed;
 top:0;
 right:-320px;
 width:310px;
 height:100vh;
 z-index:30;
 background:rgba(15,15,25,.99);
 border-left:1px solid rgba(255,255,255,.08);
 padding:20px;
 transition:.25s;
 overflow-y:auto
}

.sidebar.open{
 right:0
}

.sidebar h2{
 margin-top:5px
}

.close{
 position:absolute;
 top:13px;
 right:14px;
 background:none;
 border:0;
 color:white;
 font-size:26px
}

.setting{
 margin-top:22px
}

.setting label{
 display:block;
 margin-bottom:8px;
 color:#aaa;
 font-size:12px
}

select,
input[type=text],
input[type=color]{
 width:100%;
 padding:11px;
 border-radius:10px;
 border:1px solid #333;
 background:#20202d;
 color:white
}

input[type=color]{
 height:45px;
 padding:3px
}

.toggle{
 display:flex;
 align-items:center;
 justify-content:space-between;
 background:#20202d;
 padding:11px;
 border-radius:10px
}

.toggle input{
 width:20px;
 height:20px;
 accent-color:var(--accent)
}

.new-chat{
 width:100%;
 margin-top:28px;
 padding:12px;
 border:0;
 border-radius:12px;
 background:#ef4444;
 color:white;
 font-weight:bold
}

.overlay{
 position:fixed;
 inset:0;
 background:rgba(0,0,0,.5);
 z-index:20;
 display:none
}

.overlay.show{
 display:block
}

.image-panel{
 position:fixed;
 top:74px;
 right:12px;
 width:340px;
 max-width:calc(100vw - 24px);
 z-index:25;
 background:rgba(18,18,30,.99);
 border:1px solid rgba(255,255,255,.1);
 border-radius:18px;
 padding:16px;
 display:none;
 box-shadow:0 15px 50px rgba(0,0,0,.5)
}

.image-panel.open{
 display:block
}

.image-panel h3{
 margin:0 0 12px
}

.image-panel textarea{
 min-height:105px
}

.image-buttons{
 display:flex;
 gap:8px;
 margin-top:10px
}

.generate{
 flex:1;
 border:0;
 border-radius:11px;
 padding:12px;
 background:var(--accent);
 color:white;
 font-weight:bold
}

.generate:disabled{
 opacity:.5
}

.image-close{
 width:45px;
 border:0;
 border-radius:11px;
 background:#30303d;
 color:white;
 font-size:20px
}

.image-status{
 margin-top:10px;
 color:#aaa;
 font-size:12px
}

.generated{
 max-width:92%;
 background:rgba(255,255,255,.07);
 padding:8px;
 border-radius:18px
}

.generated img{
 display:block;
 width:100%;
 border-radius:13px
}

.image-links{
 display:flex;
 gap:8px;
 margin-top:8px
}

.image-links a{
 flex:1;
 text-align:center;
 padding:9px;
 border-radius:10px;
 background:var(--accent);
 color:white;
 text-decoration:none
}

.typing{
 display:inline-flex;
 gap:4px;
 padding:8px 12px;
 background:rgba(255,255,255,.08);
 border-radius:15px
}

.dot{
 width:6px;
 height:6px;
 background:#aaa;
 border-radius:50%;
 animation:blink 1.2s infinite
}

.dot:nth-child(2){animation-delay:.2s}
.dot:nth-child(3){animation-delay:.4s}

@keyframes blink{
 0%,100%{opacity:.2}
 50%{opacity:1}
}

/* ALYA PREMIUM OVERRIDE */

body{
background:
radial-gradient(circle at 20% 0%,#312e81 0%,transparent 35%),
radial-gradient(circle at 90% 30%,#4c1d95 0%,transparent 30%),
#090910;
}

.header{
background:rgba(10,10,18,.72);
backdrop-filter:blur(20px);
}

.avatar{
box-shadow:0 0 25px var(--accent);
animation:alyaPulse 3s infinite;
}

@keyframes alyaPulse{
50%{
box-shadow:0 0 45px var(--accent);
}
}

.bubble{
backdrop-filter:blur(12px);
border:1px solid rgba(255,255,255,.08);
box-shadow:0 8px 25px rgba(0,0,0,.25);
}

.ai .bubble{
background:linear-gradient(
135deg,
rgba(255,255,255,.14),
rgba(255,255,255,.04)
);
}

.user .bubble{
background:linear-gradient(
135deg,
var(--accent),
#a855f7
);
}

.input-box{
backdrop-filter:blur(20px);
background:rgba(20,20,32,.75);
}

.send{
box-shadow:0 0 20px var(--accent);
transition:.2s;
}

.send:active{
transform:scale(.9);
}

.sidebar,
.image-panel{
backdrop-filter:blur(25px);
background:rgba(15,15,25,.85);
}

.top-button{
box-shadow:0 0 15px rgba(99,102,241,.5);
}

.status{
text-shadow:0 0 10px #6cff9b;
}

</style>
</head>

<body>
<div id="loadingScreen">
    <div class="loader-box">
        <div class="logo">🤖</div>
        <h1>Alya AI</h1>
        <p>Created by Alnard</p>

        <div class="loading-bar">
            <div class="loading-fill"></div>
        </div>

        <span>LOADING...</span>
    </div>
</div>


<div class="app">

<div class="header">

<div class="avatar">🤖</div>

<div class="title">
<b id="characterName">Alya</b>
<span class="status">● Online</span>
</div>

<div class="top-buttons">

<button class="top-button" onclick="toggleImagePanel()">
🖼️
</button>

<button class="top-button" onclick="openSettings()">
⚙️
</button>

</div>
</div>


<div id="chat">

<div class="message ai">
<div class="bubble">
Hi! 👋 What would you like to talk about?
</div>
</div>

</div>


<div class="input-area">

<div class="input-box">

<textarea
id="message"
rows="1"
placeholder="Message AI..."
></textarea>

<button class="send" onclick="sendMessage()">
➤
</button>

</div>

</div>

</div>


<div id="overlay" class="overlay" onclick="closePanels()"></div>


<div id="imagePanel" class="image-panel">

<h3>🖼️ Create Image</h3>

<textarea
id="imagePrompt"
placeholder="Describe the image you want..."
></textarea>

<div class="image-buttons">

<button
id="generateButton"
class="generate"
onclick="generateImage()"
>
✨ Generate
</button>

<button
class="image-close"
onclick="closeImagePanel()"
>
×
</button>

</div>

<div id="imageStatus" class="image-status"></div>

</div>


<div id="sidebar" class="sidebar">

<button class="close" onclick="closeSettings()">×</button>

<h2>⚙️ Settings</h2>


<div class="setting">

<label>AI CHARACTER</label>

<select id="character" onchange="changeCharacter()">

<option value="alya">Alya</option>
<option value="friendly">Friendly</option>
<option value="genius">Genius</option>
<option value="calm">Calm</option>
<option value="custom">Custom</option>

</select>

</div>


<div class="setting">

<label>CUSTOM PERSONALITY</label>

<input
id="customPersonality"
type="text"
placeholder="cheerful and helpful"
>

</div>


<div class="setting">

<label>VOICE</label>

<div class="toggle">

<span>Speak AI replies 🔊</span>

<input
id="voiceEnabled"
type="checkbox"
>

</div>

</div>


<div class="setting">

<label>BACKGROUND</label>

<select id="background" onchange="changeBackground()">

<option value="#090910">Dark</option>
<option value="#111827">Midnight Blue</option>
<option value="#1a1025">Purple Night</option>
<option value="#071a17">Dark Green</option>
<option value="#1a0f0f">Dark Red</option>
<option value="#000000">Pure Black</option>

</select>

</div>


<div class="setting">

<label>CUSTOM BACKGROUND</label>

<input
id="customBackground"
type="color"
value="#090910"
oninput="customBG()"
>

</div>


<div class="setting">

<label>UI / ACCENT COLOR</label>

<input
id="accent"
type="color"
value="#6366f1"
oninput="changeAccent()"
>

</div>


<button class="new-chat" onclick="newChat()">
🗑 New Conversation
</button>

</div>


<script>

let history=[];

let personality=
"You are Alya, a friendly anime-inspired AI companion. "+
"Speak naturally and casually. "+
"Do not describe physical actions, facial expressions, gestures, "+
"stage directions, or roleplay actions. "+
"Simply respond naturally. Emojis are allowed when appropriate.";


const characters={

alya:
"You are Alya, a friendly anime-inspired AI companion. "+
"Speak naturally and casually. "+
"Do not describe physical actions, facial expressions, gestures, "+
"stage directions, or roleplay actions. "+
"Simply respond naturally. Emojis are allowed when appropriate.",

friendly:
"You are a warm and friendly AI companion. "+
"Speak naturally and conversationally. "+
"Do not describe physical actions or roleplay actions. "+
"Do not use stage directions.",

genius:
"You are a highly intelligent AI assistant. "+
"Give accurate, clear and useful answers. "+
"Speak naturally. Do not use stage directions.",

calm:
"You are a calm, thoughtful AI companion. "+
"Speak naturally and clearly. Be relaxed and friendly. "+
"Do not use roleplay actions or stage directions."

};


const names={
alya:"Alya",
friendly:"Friendly",
genius:"Genius",
calm:"Calm"
};


function openSettings(){

closeImagePanel();

document
.getElementById("sidebar")
.classList.add("open");

document
.getElementById("overlay")
.classList.add("show");

}


function closeSettings(){

document
.getElementById("sidebar")
.classList.remove("open");

document
.getElementById("overlay")
.classList.remove("show");

}


function closeImagePanel(){

document
.getElementById("imagePanel")
.classList.remove("open");

document
.getElementById("overlay")
.classList.remove("show");

}


function closePanels(){

closeSettings();
closeImagePanel();

}


function toggleImagePanel(){

closeSettings();

const panel=
document.getElementById("imagePanel");

if(panel.classList.contains("open")){

closeImagePanel();

}else{

panel.classList.add("open");

document
.getElementById("overlay")
.classList.add("show");

document
.getElementById("imagePrompt")
.focus();

}

}


function changeCharacter(){

const choice=
document.getElementById("character").value;

if(choice==="custom"){

personality=
document.getElementById("customPersonality")
.value.trim()
||
"You are a friendly AI companion. Speak naturally.";

document.getElementById("characterName")
.innerText="Custom";

}else{

personality=characters[choice];

document.getElementById("characterName")
.innerText=names[choice];

}

}


document
.getElementById("customPersonality")
.addEventListener("input",function(){

if(
document.getElementById("character").value==="custom"
){

personality=
this.value.trim()
||
"You are a friendly AI companion. Speak naturally.";

}

});


function changeBackground(){

document.documentElement.style.setProperty(
"--background",
document.getElementById("background").value
);

}


function customBG(){

document.documentElement.style.setProperty(
"--background",
document.getElementById("customBackground").value
);

}


function changeAccent(){

document.documentElement.style.setProperty(
"--accent",
document.getElementById("accent").value
);

}


function scrollToMessage(element){

    const chat =
        document.getElementById("chat");

    chat.scrollTo({
        top:
            element.offsetTop -
            chat.clientHeight / 2 +
            element.clientHeight / 2,

        behavior:"smooth"
    });

}


function addMessage(text,type){

const message=
document.createElement("div");

message.className=
"message "+type;

const bubble=
document.createElement("div");

bubble.className="bubble";

bubble.innerText=text;

message.appendChild(bubble);

document
.getElementById("chat")
.appendChild(message);

scrollToMessage(message);

}


function showTyping(){

const message=
document.createElement("div");

message.id="typing";

message.className="message ai";

message.innerHTML=
'<div class="typing">'+
'<span class="dot"></span>'+
'<span class="dot"></span>'+
'<span class="dot"></span>'+
'</div>';

document
.getElementById("chat")
.appendChild(message);

scrollToMessage(message);

}


function removeTyping(){

const element=
document.getElementById("typing");

if(element){
element.remove();
}

}


/* PUTER IMAGE GENERATOR */

async function generateImage(){

const prompt=
document
.getElementById("imagePrompt")
.value
.trim();

const button=
document
.getElementById("generateButton");

const status=
document
.getElementById("imageStatus");


if(!prompt){

status.innerText=
"Enter a prompt first.";

return;

}


if(
typeof puter==="undefined" ||
!puter.ai ||
!puter.ai.txt2img
){

status.innerText=
"Puter image service is unavailable.";

return;

}


button.disabled=true;

button.innerText=
"⏳ Generating...";

status.innerText=
"🎨 Generating with Puter...";


try{

/*
 * EXACT working Puter call.
 */

const image=
await puter.ai.txt2img(
prompt,
{
model:"openai/gpt-image-2",
quality:"low"
}
);


if(!image){

throw new Error(
"Puter returned no image."
);

}


addMessage(
"🖼️ Generated: "+prompt,
"ai"
);


const message=
document.createElement("div");

message.className="message ai";


const card=
document.createElement("div");

card.className="generated";


image.style.width="100%";
image.style.display="block";
image.style.borderRadius="13px";

card.appendChild(image);


const links=
document.createElement("div");

links.className="image-links";


const download=
document.createElement("a");

download.href=image.src;
download.download="puter-image.png";
download.innerText="⬇️ Download";


const open=
document.createElement("a");

open.href=image.src;
open.target="_blank";
open.rel="noopener";
open.innerText="🔗 Open";


links.appendChild(download);
links.appendChild(open);

card.appendChild(links);

message.appendChild(card);

document
.getElementById("chat")
.appendChild(message);

scrollToMessage(message);


document
.getElementById("imagePrompt")
.value="";

status.innerText="✅ Done!";

}catch(error){

console.error(
"Puter image error:",
error
);

status.innerText=
"❌ Generation failed: "+
(error.message || String(error));

}finally{

button.disabled=false;

button.innerText=
"✨ Generate";

}

}


/* CHAT */

async function sendMessage(){

const input=
document.getElementById("message");

const text=
input.value.trim();

if(!text){
return;
}

input.value="";

addMessage(text,"user");

history.push({
role:"user",
content:text
});

showTyping();


try{

const response=
await fetch(
"/chat",
{
method:"POST",
headers:{
"Content-Type":"application/json"
},
body:JSON.stringify({
history:history,
personality:personality,
voice:document
.getElementById("voiceEnabled")
.checked
})
}
);


const data=
await response.json();

removeTyping();


if(data.error){

addMessage(
"⚠️ "+data.error,
"ai"
);

return;

}


addMessage(
data.reply,
"ai"
);


history.push({
role:"assistant",
content:data.reply
});


if(
data.audio &&
document
.getElementById("voiceEnabled")
.checked
){

playVoice(
data.audio,
data.audio_type
);

}


if(data.voice_error){

console.error(
"Fish Audio:",
data.voice_error
);

}

}catch(error){

removeTyping();

addMessage(
"⚠️ Connection error: "+
error.message,
"ai"
);

}

}


/* AUDIO */

function playVoice(audio,audioType){

try{

const type=
audioType || "audio/mpeg";

const player=
new Audio(
"data:"+type+";base64,"+audio
);

player.volume=1;

player.play().catch(function(error){

console.error(
"Audio playback error:",
error
);

addMessage(
"⚠️ The browser could not play the AI voice.",
"ai"
);

});

}catch(error){

console.error(
"Voice error:",
error
);

}

}


/* NEW CHAT */

function newChat(){

history=[];

document
.getElementById("chat")
.innerHTML=
'<div class="message ai">'+
'<div class="bubble">'+
'New conversation started. ✨'+
'</div>'+
'</div>';

closeSettings();

}


/* ENTER TO SEND */

document
.getElementById("message")
.addEventListener("keydown",function(event){

if(
event.key==="Enter" &&
!event.shiftKey
){

event.preventDefault();

sendMessage();

}

});


/* IMAGE ENTER */

document
.getElementById("imagePrompt")
.addEventListener("keydown",function(event){

if(
event.key==="Enter" &&
!event.shiftKey
){

event.preventDefault();

generateImage();

}

});


/* ESC */

document.addEventListener("keydown",function(event){

if(event.key==="Escape"){
closePanels();
}

});

window.onload=function(){
    setTimeout(()=>{
        document.getElementById("loadingScreen").style.opacity="0";
        
        setTimeout(()=>{
            document.getElementById("loadingScreen").remove();
        },500);

    },2500);
};

</script>

</body>
</html>
'''


# ============================================================
# HOME
# ============================================================

@app.route("/")
def home():
    return HTML


# ============================================================
# FISH AUDIO
# ============================================================

def fish_tts(text):

    api_key = os.environ.get("FISH_API_KEY")
    voice_id = os.environ.get("FISH_VOICE_ID")

    if not api_key:
        raise RuntimeError("FISH_API_KEY is missing.")

    if not voice_id:
        raise RuntimeError("FISH_VOICE_ID is missing.")

    payload = {
        "text": text,
        "reference_id": voice_id
    }

    body = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(
        "https://api.fish.audio/v1/tts",
        data=body,
        headers={
            "Authorization": "Bearer " + api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
            "model": "s2.1-pro-free"
        },
        method="POST"
    )

    try:

        with urllib.request.urlopen(req, timeout=90) as response:

            audio = response.read()

            content_type = response.headers.get(
                "Content-Type",
                "audio/mpeg"
            )

        if not audio:
            raise RuntimeError(
                "Fish Audio returned empty audio."
            )

        print(
            "Fish Audio:",
            len(audio),
            "bytes",
            content_type
        )

        return {
            "data": base64.b64encode(audio).decode("utf-8"),
            "type": content_type
        }

    except urllib.error.HTTPError as error:

        error_text = error.read().decode(
            "utf-8",
            errors="replace"
        )

        raise RuntimeError(
            "Fish Audio error: " + error_text
        )


# ============================================================
# CHAT
# ============================================================

@app.route("/chat", methods=["POST"])
def chat():

    data = request.json or {}

    history = data.get("history", [])

    personality = data.get(
        "personality",
        "You are a helpful AI assistant. Speak naturally."
    )

    voice_requested = bool(
        data.get("voice", False)
    )

    messages = [
        {
            "role": "system",
            "content": str(personality)
        }
    ]

    for item in history:

        if not isinstance(item, dict):
            continue

        role = item.get("role")
        content = item.get("content")

        if role in ["user", "assistant"] and content:

            messages.append({
                "role": role,
                "content": str(content)
            })


    # ========================================================
    # OPENROUTER
    # ========================================================

    api_key = os.environ.get(
        "OPENROUTER_API_KEY"
    )

    if not api_key:

        return jsonify({
            "error":
            "OpenRouter API key is missing."
        })


    payload = {
        "model": "openrouter/free",
        "messages": messages
    }

    body = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + api_key,
            "HTTP-Referer":
            "https://my-ai-companion-dtoi.onrender.com",
            "X-Title": "AI Companion"
        },
        method="POST"
    )


    try:

        with urllib.request.urlopen(
            req,
            timeout=90
        ) as response:

            result = json.loads(
                response.read().decode("utf-8")
            )


        choices = result.get("choices")

        if not choices:

            return jsonify({
                "error":
                "OpenRouter returned no response."
            })


        message = choices[0].get(
            "message",
            {}
        )

        reply = message.get("content")

        if not reply:

            return jsonify({
                "error":
                "The AI returned an empty response."
            })


        response_data = {
            "reply": reply
        }


        # ====================================================
        # FISH AUDIO
        # ====================================================

        if voice_requested:

            try:

                audio = fish_tts(reply)

                response_data["audio"] = audio["data"]

                response_data["audio_type"] = audio["type"]

            except Exception as voice_error:

                print(
                    "Fish TTS error:",
                    voice_error
                )

                response_data["voice_error"] = str(
                    voice_error
                )


        return jsonify(response_data)


    except urllib.error.HTTPError as error:

        error_text = error.read().decode(
            "utf-8",
            errors="replace"
        )

        print(
            "OpenRouter error:",
            error_text
        )

        return jsonify({
            "error":
            "OpenRouter error: " +
            error_text
        })


    except Exception as error:

        print(
            "Server error:",
            error
        )

        return jsonify({
            "error":
            "Server error: " +
            str(error)
        })


# ============================================================
# START SERVER
# ============================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(
            os.environ.get(
                "PORT",
                5000
            )
        ),
        debug=False
    )
