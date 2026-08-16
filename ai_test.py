from flask import Flask, request, jsonify
import urllib.request
import urllib.error
import json
import os

app = Flask(__name__)

HTML = r"""
<!DOCTYPE html>
<html>
<head>

<meta name="viewport"
      content="width=device-width,initial-scale=1,maximum-scale=1">

<title>AI Companion</title>

<style>

:root {
    --accent: #6366f1;
    --background: #090910;
    --panel: rgba(20,20,32,.92);
}

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    height: 100vh;
    overflow: hidden;

    background: var(--background);

    color: white;

    font-family: Arial, sans-serif;
}

/* APP */

.app {
    height: 100vh;
    display: flex;
    flex-direction: column;
}

/* HEADER */

.header {
    height: 65px;

    display: flex;
    align-items: center;

    padding: 0 14px;

    background: rgba(10,10,18,.82);

    backdrop-filter: blur(18px);

    border-bottom: 1px solid rgba(255,255,255,.08);
}

.avatar {
    width: 40px;
    height: 40px;

    border-radius: 50%;

    display: flex;
    align-items: center;
    justify-content: center;

    background: var(--accent);

    margin-right: 10px;

    font-size: 20px;
}

.title {
    flex: 1;
}

.title b {
    display: block;
    font-size: 16px;
}

.status {
    font-size: 11px;
    color: #6cff9b;
}

/* SETTINGS BUTTON */

#settingsButton {
    position: fixed;
    top: 10px;
    right: 10px;

    width: 48px;
    height: 48px;

    z-index: 100;

    border: 0;
    border-radius: 14px;

    background: #6366f1;
    color: white;

    font-size: 24px;

    display: flex;
    align-items: center;
    justify-content: center;

    box-shadow: 0 4px 20px rgba(0,0,0,.4);

    cursor: pointer;
}

/* CHAT */

#chat {
    flex: 1;
    overflow-y: auto;

    padding: 20px 14px 150px;

    scroll-behavior: smooth;

    scroll-padding-bottom: 150px;
}

.message {

    display: flex;

    margin: 12px 0;
}

.message.user {

    justify-content: flex-end;
}

.bubble {

    max-width: 82%;

    padding: 12px 15px;

    border-radius: 18px;

    line-height: 1.5;

    white-space: pre-wrap;

    overflow-wrap: anywhere;
}

.ai .bubble {

    background: rgba(255,255,255,.08);

    border-bottom-left-radius: 5px;
}

.user .bubble {

    background: var(--accent);

    border-bottom-right-radius: 5px;
}

/* INPUT */

.input-area {

    position: fixed;

    bottom: 0;
    left: 0;
    right: 0;

    padding: 10px;

    background:
        linear-gradient(
            transparent,
            rgba(5,5,10,.96) 25%
        );
}

.input-box {

    max-width: 700px;

    margin: auto;

    display: flex;

    gap: 8px;

    background: var(--panel);

    border: 1px solid rgba(255,255,255,.1);

    border-radius: 18px;

    padding: 7px;
}

textarea {

    flex: 1;

    resize: none;

    border: none;
    outline: none;

    background: transparent;

    color: white;

    font-size: 15px;

    padding: 10px;
}

.send {

    width: 45px;
    height: 45px;

    border: none;

    border-radius: 14px;

    background: var(--accent);

    color: white;

    font-size: 20px;

    cursor: pointer;
}

/* SIDEBAR */

.sidebar {

    position: fixed;

    top: 0;
    right: -310px;

    width: 300px;

    height: 100vh;

    z-index: 20;

    background: rgba(15,15,25,.98);

    backdrop-filter: blur(20px);

    border-left: 1px solid rgba(255,255,255,.08);

    padding: 20px;

    transition: .25s;

    overflow-y: auto;
}

.sidebar.open {

    right: 0;
}

.sidebar h2 {

    margin-top: 5px;

    margin-bottom: 25px;
}

.close {

    position: absolute;

    top: 15px;
    right: 15px;

    background: none;

    border: none;

    color: white;

    font-size: 25px;

    cursor: pointer;
}

.setting {

    margin-top: 22px;
}

.setting label {

    display: block;

    margin-bottom: 8px;

    color: #aaa;

    font-size: 12px;
}

select,
input[type=text],
input[type=color] {

    width: 100%;

    padding: 11px;

    border-radius: 10px;

    border: 1px solid #333;

    background: #20202d;

    color: white;
}

input[type=color] {

    height: 45px;

    padding: 3px;
}

/* BUTTONS */

.new-chat {

    width: 100%;

    margin-top: 28px;

    padding: 12px;

    border: none;

    border-radius: 12px;

    background: #ef4444;

    color: white;

    font-weight: bold;

    cursor: pointer;
}

/* OVERLAY */

.overlay {

    position: fixed;

    inset: 0;

    background: rgba(0,0,0,.45);

    z-index: 19;

    display: none;
}

.overlay.show {

    display: block;
}

/* TYPING */

.typing {

    display: inline-flex;

    gap: 4px;

    padding: 8px 12px;

    background: rgba(255,255,255,.08);

    border-radius: 15px;
}

.dot {

    width: 6px;
    height: 6px;

    background: #aaa;

    border-radius: 50%;

    animation: blink 1.2s infinite;
}

.dot:nth-child(2) {
    animation-delay: .2s;
}

.dot:nth-child(3) {
    animation-delay: .4s;
}

@keyframes blink {

    0%,100% {
        opacity: .2;
    }

    50% {
        opacity: 1;
    }
}

</style>

</head>

<body>

<div class="app">

<!-- HEADER -->

<div class="header">

<div class="avatar">
🤖
</div>

<div class="title">

<b id="characterName">Alya</b>

<span class="status">
● Online
</span>

</div>

<button
id="settingsButton"
onclick="openSettings()">
⚙️
</button>

</div>


<!-- CHAT -->

<div id="chat">

<div class="message ai">

<div class="bubble">

Hi! 👋
What would you like to talk about?

</div>

</div>

</div>


<!-- INPUT -->

<div class="input-area">

<div class="input-box">

<textarea
id="message"
rows="1"
placeholder="Message AI..."
></textarea>

<button
class="send"
onclick="sendMessage()">

➤

</button>

</div>

</div>

</div>


<!-- OVERLAY -->

<div
id="overlay"
class="overlay"
onclick="closeSettings()">
</div>


<!-- SETTINGS -->

<div
id="sidebar"
class="sidebar">

<button
class="close"
onclick="closeSettings()">

×
</button>

<h2>⚙️ Settings</h2>


<!-- CHARACTER -->

<div class="setting">

<label>AI CHARACTER</label>

<select
id="character"
onchange="changeCharacter()">

<option value="alya">
Alya
</option>

<option value="friendly">
Friendly
</option>

<option value="genius">
Genius
</option>

<option value="calm">
Calm
</option>

<option value="custom">
Custom
</option>

</select>

</div>


<!-- CUSTOM PERSONALITY -->

<div class="setting">

<label>
CUSTOM PERSONALITY
</label>

<input
id="customPersonality"
type="text"
placeholder="Example: cheerful and helpful">

</div>


<!-- BACKGROUND -->

<div class="setting">

<label>
BACKGROUND
</label>

<select
id="background"
onchange="changeBackground()">

<option value="#090910">
Dark
</option>

<option value="#111827">
Midnight Blue
</option>

<option value="#1a1025">
Purple Night
</option>

<option value="#071a17">
Dark Green
</option>

<option value="#1a0f0f">
Dark Red
</option>

<option value="#000000">
Pure Black
</option>

</select>

</div>


<!-- CUSTOM BACKGROUND -->

<div class="setting">

<label>
CUSTOM BACKGROUND
</label>

<input
id="customBackground"
type="color"
value="#090910"
oninput="customBG()">

</div>


<!-- UI COLOR -->

<div class="setting">

<label>
UI / ACCENT COLOR
</label>

<input
id="accent"
type="color"
value="#6366f1"
oninput="changeAccent()">

</div>


<!-- NEW CHAT -->

<button
class="new-chat"
onclick="newChat()">

🗑 New Conversation

</button>

</div>


<script>

let history = [];

let personality =
"You are Alya, a friendly AI companion. " +
"Speak naturally and conversationally. " +
"Do not describe physical actions, facial expressions, " +
"gestures, stage directions, or roleplay actions. " +
"Do not write things like *smiles*, *looks away*, " +
"*hugs*, or similar descriptions. " +
"Simply respond naturally to what the user says. " +
"Emojis are allowed when they naturally fit the conversation.";


const characters = {

alya:
"You are Alya, a friendly anime-inspired AI companion. " +
"Speak naturally and casually. " +
"Do not describe physical actions, facial expressions, " +
"gestures, stage directions, or roleplay actions. " +
"Do not write things like *smiles*, *looks away*, " +
"*hugs*, or similar descriptions. " +
"Simply respond naturally to the user's messages. " +
"Emojis are allowed when appropriate.",

friendly:
"You are a warm and friendly AI companion. " +
"Speak naturally and conversationally. " +
"Do not describe physical actions or roleplay actions. " +
"Do not use stage directions. " +
"Just have a normal conversation.",

genius:
"You are a highly intelligent AI assistant. " +
"Give accurate, clear and useful answers. " +
"Speak naturally. " +
"Do not describe physical actions, facial expressions, " +
"or stage directions.",

calm:
"You are a calm, thoughtful AI companion. " +
"Speak naturally and clearly. " +
"Be relaxed and friendly. " +
"Do not use roleplay actions or stage directions."

};


const names = {

alya: "Alya",

friendly: "Friendly",

genius: "Genius",

calm: "Calm"

};


function openSettings() {

document
.getElementById("sidebar")
.classList.add("open");

document
.getElementById("overlay")
.classList.add("show");

}


function closeSettings() {

document
.getElementById("sidebar")
.classList.remove("open");

document
.getElementById("overlay")
.classList.remove("show");

}


function changeCharacter() {

const choice =
document.getElementById("character").value;

if(choice === "custom") {

const custom =
document
.getElementById("customPersonality")
.value.trim();

personality =
custom ||
"You are a friendly AI companion. " +
"Speak naturally and do not use roleplay actions.";

document
.getElementById("characterName")
.innerText = "Custom";

return;

}

personality =
characters[choice];

document
.getElementById("characterName")
.innerText =
names[choice];

}


document
.getElementById("customPersonality")
.addEventListener(
"input",
function() {

if(
document.getElementById("character").value
===
"custom"
) {

personality =
this.value.trim() ||

"You are a friendly AI companion. " +
"Speak naturally.";

}

});


function changeBackground() {

const color =
document
.getElementById("background")
.value;

document
.documentElement
.style
.setProperty(
"--background",
color
);

}


function customBG() {

const color =
document
.getElementById("customBackground")
.value;

document
.documentElement
.style
.setProperty(
"--background",
color
);

}


function changeAccent() {

const color =
document
.getElementById("accent")
.value;

document
.documentElement
.style
.setProperty(
"--accent",
color
);

}


function addMessage(text, type) {

    const chat = document.getElementById("chat");

    const message = document.createElement("div");
    message.className = "message " + type;

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.innerText = text;

    message.appendChild(bubble);
    chat.appendChild(message);

    // Keep the newest message comfortably above the input bar
    requestAnimationFrame(() => {
        message.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });
    });
}

function showTyping() {

    const chat = document.getElementById("chat");

    const message = document.createElement("div");

    message.id = "typing";
    message.className = "message ai";

    message.innerHTML =
        '<div class="typing">' +
        '<span class="dot"></span>' +
        '<span class="dot"></span>' +
        '<span class="dot"></span>' +
        '</div>';

    chat.appendChild(message);

    requestAnimationFrame(() => {
        message.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });
    });
}

function removeTyping() {

const typing =
document.getElementById("typing");

if(typing)
typing.remove();

}


async function sendMessage() {

const input =
document.getElementById("message");

const text =
input.value.trim();

if(!text)
return;


input.value = "";

addMessage(text,"user");

showTyping();


history.push({

role: "user",

content: text

});


try {

const response =
await fetch("/chat", {

method: "POST",

headers: {

"Content-Type":
"application/json"

},

body: JSON.stringify({

history: history,

personality: personality

})

});


const data =
await response.json();

removeTyping();


if(data.error) {

addMessage(
"⚠️ " + data.error,
"ai"
);

return;

}


addMessage(
data.reply,
"ai"
);


history.push({

role: "assistant",

content: data.reply

});


}

catch(error) {

removeTyping();

addMessage(
"⚠️ Connection error.",
"ai"
);

}

}


function newChat() {

history = [];

document
.getElementById("chat")
.innerHTML =

'<div class="message ai">' +

'<div class="bubble">' +

"New conversation started. ✨" +

'</div>' +

'</div>';

closeSettings();

}


document
.getElementById("message")
.addEventListener(
"keydown",
function(event) {

if(
event.key === "Enter" &&
!event.shiftKey
) {

event.preventDefault();

sendMessage();

}

});

</script>

</body>
</html>
"""


@app.route("/")
def home():
    return HTML


@app.route("/chat", methods=["POST"])
def chat():

    data = request.json or {}

    history = data.get(
        "history",
        []
    )

    personality = data.get(
        "personality",
        "You are a helpful AI assistant. Speak naturally."
    )


    messages = [

        {
            "role": "system",
            "content": personality
        }

    ]


    for item in history:

        role = item.get("role")

        content = item.get("content")

        if role in ["user", "assistant"] and content:

            messages.append({

                "role": role,

                "content": content

            })


    api_key = os.environ.get(
        "OPENROUTER_API_KEY"
    )


    if not api_key:

        return jsonify({

            "error":
            "OpenRouter API key is missing."

        })


    payload = {

        "model":
        "openrouter/free",

        "messages":
        messages

    }


    body = json.dumps(
        payload
    ).encode("utf-8")


    req = urllib.request.Request(

        "https://openrouter.ai/api/v1/chat/completions",

        data=body,

        headers={

            "Content-Type":
            "application/json",

            "Authorization":
            "Bearer " + api_key,

            "HTTP-Referer":
            "http://localhost:5000",

            "X-Title":
            "AI Companion"

        },

        method="POST"

    )


    try:

        with urllib.request.urlopen(
            req,
            timeout=90
        ) as response:

            result = json.loads(
                response
                .read()
                .decode("utf-8")
            )


        reply = (
            result
            ["choices"]
            [0]
            ["message"]
            ["content"]
        )


        return jsonify({

            "reply":
            reply

        })


    except urllib.error.HTTPError as e:

        error = (
            e.read()
            .decode("utf-8")
        )

        print(error)

        return jsonify({

            "error":
            "OpenRouter error: " + error

        })


    except Exception as e:

        print(e)

        return jsonify({

            "error":
            "Server error: " + str(e)

        })


app.run(
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 5000)),
    debug=False
)
