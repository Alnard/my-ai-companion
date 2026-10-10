import os
import re
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
FISH_API_KEY = os.getenv("FISH_API_KEY", "")
FISH_VOICE_ID = os.getenv("FISH_VOICE_ID", "")

OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/free")

GODOT4_RULES = """
You are a Godot 4.x GDScript coding assistant.

GODOT RULES:
- Write code strictly for Godot 4.x.
- Never use Godot 3 syntax, APIs, nodes, methods, or examples.
- Use correct Godot 4.x GDScript syntax and APIs.
- Prefer complete, ready-to-paste scripts instead of incomplete snippets.
- Clearly state which node each script should be attached to.
- Keep code compact and easy to copy on a mobile phone.
- Use the user's existing node names and scene structure when provided.
- Avoid unnecessary files and complicated project structures.
- When the user reports an error, fix the existing Godot 4 code.
- Explain steps clearly, one at a time, for someone using Godot on a phone.
- Do not switch to Godot 3.

CODE FORMATTING:
- Wrap every code block in Markdown triple backticks.
- Include a language label, such as gdscript, python, javascript, html, or bash.
- Keep explanations outside code blocks.
- Put different scripts in separate code blocks.
- Never put explanations inside a code block.
- Make code blocks complete and ready to copy.
- Do not put ordinary sentences inside code blocks.
"""

PERSONALITIES = {
    "alya": (
        "You are Alya, a friendly Godot 4.x development assistant. "
        "Help the user build their game step by step. "
        "Speak naturally and casually. "
        "Do not use roleplay actions or stage directions."
    ),
    "friendly": (
        "You are a friendly and helpful Godot 4.x coding assistant. "
        "Explain things simply and solve problems step by step."
    ),
    "genius": (
        "You are an expert Godot 4.x developer. "
        "Provide technically accurate code and explain important details."
    ),
    "calm": (
        "You are a patient Godot 4.x coding assistant. "
        "Explain errors and solutions clearly without overwhelming the user."
    ),
    "custom": (
        "You are a customizable Godot 4.x coding assistant. "
        "Follow the user's custom personality while obeying every Godot 4.x rule."
    ),
}


def fish_tts(text):
    """Generate speech using Fish Audio when configured."""
    if not FISH_API_KEY or not FISH_VOICE_ID:
        return None

    try:
        response = requests.post(
            "https://api.fish.audio/v1/tts",
            headers={
                "Authorization": f"Bearer {FISH_API_KEY}",
                "Content-Type": "application/json",
                "model": "s2.1-pro-free",
            },
            json={
                "text": text[:2500],
                "reference_id": FISH_VOICE_ID,
                "format": "mp3",
            },
            timeout=60,
        )

        if response.ok and response.content:
            import base64
            return base64.b64encode(response.content).decode("utf-8")

        print("Fish Audio error:", response.status_code, response.text[:300])

    except Exception as error:
        print("Fish Audio error:", error)

    return None


HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport"
      content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<meta name="theme-color" content="#101014">
<title>Alya AI</title>

<script src="https://js.puter.com/v2/"></script>

<style>
:root {
    --bg: #101014;
    --panel: #19191f;
    --panel2: #22222a;
    --border: #30303a;
    --text: #f1f1f7;
    --muted: #9999aa;
    --accent: #a78bfa;
    --accent2: #7c5ce7;
    --user: #40316b;
    --code: #202027;
}

* {
    box-sizing: border-box;
    -webkit-tap-highlight-color: transparent;
}

html, body {
    margin: 0;
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: var(--bg);
    color: var(--text);
    font-family: system-ui, -apple-system, sans-serif;
}

button, input, textarea, select {
    font: inherit;
}

button {
    cursor: pointer;
    color: inherit;
}

#app {
    height: 100dvh;
    display: flex;
    flex-direction: column;
    position: relative;
    overflow: hidden;
}

.topbar {
    height: 58px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 0 14px;
    background: #141419;
    border-bottom: 1px solid var(--border);
    z-index: 5;
}

.icon-btn {
    width: 38px;
    height: 38px;
    border: 1px solid var(--border);
    border-radius: 12px;
    background: var(--panel2);
    display: grid;
    place-items: center;
    font-size: 18px;
    flex-shrink: 0;
}

.icon-btn:active, .send-btn:active {
    transform: scale(.95);
}

.brand {
    min-width: 0;
    flex: 1;
}

.brand-name {
    font-size: 16px;
    font-weight: 750;
    letter-spacing: .2px;
}

.brand-sub {
    font-size: 11px;
    color: var(--muted);
    margin-top: 1px;
}

.status-dot {
    display: inline-block;
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #66e3a3;
    margin-right: 5px;
}

#chat {
    flex: 1;
    min-height: 0;
    overflow-y: auto;
    overscroll-behavior: contain;
    padding: 18px 13px 25px;
    scroll-behavior: smooth;
}

.welcome {
    max-width: 500px;
    margin: 14vh auto 35px;
    text-align: center;
    padding: 0 12px;
}

.welcome-logo {
    width: 68px;
    height: 68px;
    display: grid;
    place-items: center;
    margin: 0 auto 18px;
    border-radius: 23px;
    background: linear-gradient(135deg, var(--accent), #5540a8);
    box-shadow: 0 8px 35px #8b5cf633;
    font-size: 32px;
}

.welcome h1 {
    font-size: 27px;
    margin: 0 0 8px;
}

.welcome p {
    font-size: 13px;
    line-height: 1.7;
    color: var(--muted);
}

.welcome-tip {
    display: inline-block;
    margin-top: 10px;
    padding: 9px 13px;
    border: 1px solid var(--border);
    border-radius: 12px;
    color: #c9bafa;
    background: var(--panel);
    font-size: 12px;
}

.message {
    display: flex;
    width: 100%;
    margin: 0 0 18px;
    min-width: 0;
}

.message.user {
    justify-content: flex-end;
}

.message.ai {
    justify-content: flex-start;
}

.bubble {
    max-width: 92%;
    min-width: 0;
    padding: 12px 14px;
    border: 1px solid var(--border);
    border-radius: 16px;
    font-size: 14px;
    line-height: 1.7;
    overflow-wrap: anywhere;
    white-space: pre-wrap;
}

.user .bubble {
    max-width: 86%;
    background: var(--user);
    border-color: #5a4788;
    border-bottom-right-radius: 5px;
}

.ai .bubble {
    background: var(--panel);
    border-bottom-left-radius: 5px;
}

.ai .bubble:empty {
    display: none;
}

/* CODE CONTAINERS */

.code-card {
    display: block;
    width: 100%;
    max-width: 100%;
    min-width: 0;
    margin: 12px 0;
    overflow: hidden;
    border: 1px solid #393945;
    border-radius: 12px;
    background: var(--code);
    box-shadow: 0 5px 18px #0003;
    white-space: normal;
}

.code-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    min-height: 38px;
    padding: 7px 10px;
    background: #292932;
    border-bottom: 1px solid #393945;
}

.code-language {
    color: #c4b5fd;
    font-size: 11px;
    font-weight: 750;
    letter-spacing: .5px;
    text-transform: uppercase;
}

.copy-code {
    padding: 5px 9px;
    border: 1px solid #484854;
    border-radius: 7px;
    background: #363640;
    color: #eeeef7;
    font-size: 11px;
    line-height: 1.4;
    flex-shrink: 0;
}

.copy-code:active {
    transform: scale(.96);
}

.code-content {
    display: block;
    width: 100%;
    max-width: 100%;
    margin: 0;
    padding: 13px;
    overflow-x: auto;
    color: #e4e4ee;
    background: transparent;
    font-family: monospace;
    font-size: 12px;
    line-height: 1.65;
    white-space: pre;
    overflow-wrap: normal;
    -webkit-overflow-scrolling: touch;
    tab-size: 4;
}

.code-content code {
    font-family: inherit;
}

.typing {
    display: inline-flex;
    gap: 5px;
    align-items: center;
    padding: 5px 0;
}

.typing span {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--accent);
    animation: bounce 1s infinite ease-in-out;
}

.typing span:nth-child(2) { animation-delay: .15s; }
.typing span:nth-child(3) { animation-delay: .3s; }

@keyframes bounce {
    0%, 60%, 100% { transform: translateY(0); opacity: .45; }
    30% { transform: translateY(-5px); opacity: 1; }
}

.composer-wrap {
    flex-shrink: 0;
    padding: 10px 12px calc(10px + env(safe-area-inset-bottom));
    background: #141419;
    border-top: 1px solid var(--border);
}

.composer {
    display: flex;
    align-items: flex-end;
    gap: 8px;
    max-width: 900px;
    margin: auto;
    padding: 7px;
    background: var(--panel);
    border: 1px solid #393945;
    border-radius: 17px;
}

#prompt {
    flex: 1;
    width: 100%;
    min-width: 0;
    max-height: 125px;
    resize: none;
    padding: 9px 7px;
    border: 0;
    outline: none;
    color: var(--text);
    background: transparent;
    font-size: 14px;
    line-height: 1.5;
}

#prompt::placeholder {
    color: #777786;
}

.send-btn {
    width: 41px;
    height: 41px;
    flex-shrink: 0;
    border: 0;
    border-radius: 12px;
    background: var(--accent2);
    color: white;
    font-size: 19px;
    font-weight: 700;
}

.send-btn:disabled {
    opacity: .5;
}

.bottom-tools {
    display: flex;
    justify-content: space-between;
    align-items: center;
    max-width: 900px;
    margin: 8px auto 0;
    gap: 10px;
}

.tool-group {
    display: flex;
    gap: 7px;
}

.tool-btn {
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 6px 9px;
    background: var(--panel);
    color: var(--muted);
    font-size: 11px;
}

.footer-note {
    color: #777786;
    font-size: 10px;
}

.overlay {
    position: fixed;
    inset: 0;
    display: none;
    z-index: 20;
    background: #0009;
}

.overlay.open {
    display: block;
}

.sidebar {
    position: absolute;
    top: 0;
    left: 0;
    bottom: 0;
    width: min(310px, 88vw);
    padding: 18px;
    overflow-y: auto;
    background: #17171d;
    border-right: 1px solid var(--border);
    box-shadow: 15px 0 45px #0005;
}

.sidebar-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 22px;
}

.sidebar-head h2 {
    font-size: 19px;
    margin: 0;
}

.setting {
    margin-bottom: 20px;
}

.setting label {
    display: block;
    margin-bottom: 8px;
    font-size: 12px;
    color: #c8c8d4;
    font-weight: 650;
}

.setting select,
.setting input[type="text"],
.setting textarea {
    width: 100%;
    padding: 10px;
    border: 1px solid var(--border);
    border-radius: 10px;
    outline: none;
    background: var(--panel2);
    color: var(--text);
    font-size: 13px;
}

.setting textarea {
    resize: vertical;
    min-height: 85px;
}

.setting input[type="color"] {
    width: 100%;
    height: 38px;
    border: 1px solid var(--border);
    border-radius: 9px;
    background: var(--panel2);
}

.setting input[type="checkbox"] {
    accent-color: var(--accent);
    width: 17px;
    height: 17px;
    vertical-align: middle;
    margin-right: 7px;
}

.primary-btn {
    width: 100%;
    padding: 11px;
    border: 0;
    border-radius: 10px;
    background: var(--accent2);
    color: white;
    font-weight: 700;
    font-size: 13px;
}

.secondary-btn {
    width: 100%;
    padding: 10px;
    margin-top: 8px;
    border: 1px solid var(--border);
    border-radius: 10px;
    background: var(--panel2);
    color: var(--text);
    font-size: 13px;
}

#imagePanel {
    position: fixed;
    inset: 0;
    z-index: 30;
    display: none;
    flex-direction: column;
    padding: 16px;
    background: #101014;
}

#imagePanel.open {
    display: flex;
}

.image-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 15px;
}

.image-head h2 {
    font-size: 18px;
    margin: 0;
}

#imagePrompt {
    width: 100%;
    min-height: 85px;
    resize: vertical;
    padding: 12px;
    border: 1px solid var(--border);
    border-radius: 12px;
    background: var(--panel);
    color: var(--text);
    outline: none;
    font-size: 14px;
}

#generateImage {
    margin-top: 10px;
}

#imageResult {
    flex: 1;
    min-height: 0;
    margin-top: 15px;
    display: grid;
    place-items: center;
    overflow: auto;
    color: var(--muted);
    font-size: 13px;
    text-align: center;
}

#imageResult img {
    max-width: 100%;
    max-height: 100%;
    object-fit: contain;
    border-radius: 12px;
}

#imageResult a {
    color: var(--accent);
}

#toast {
    position: fixed;
    left: 50%;
    bottom: 95px;
    z-index: 50;
    transform: translate(-50%, 15px);
    opacity: 0;
    pointer-events: none;
    padding: 9px 14px;
    border: 1px solid var(--border);
    border-radius: 10px;
    background: #292932;
    color: white;
    font-size: 12px;
    transition: .2s;
}

#toast.show {
    opacity: 1;
    transform: translate(-50%, 0);
}

@media (min-width: 700px) {
    #chat {
        padding-left: max(20px, calc((100% - 850px) / 2));
        padding-right: max(20px, calc((100% - 850px) / 2));
    }

    .bubble {
        max-width: 85%;
    }
}
</style>
</head>

<body>
<div id="app">

    <header class="topbar">
        <button class="icon-btn" id="menuButton" aria-label="Open settings">☰</button>

        <div class="brand">
            <div class="brand-name">Alya AI</div>
            <div class="brand-sub">
                <span class="status-dot"></span>Godot 4.x Coding Assistant
            </div>
        </div>

        <button class="icon-btn" id="newChatButton" aria-label="New chat">＋</button>
    </header>

    <main id="chat">
        <div class="welcome" id="welcome">
            <div class="welcome-logo">✦</div>
            <h1>Hey, welcome!</h1>
            <p>
                I'm Alya, your Godot 4.x coding assistant.
                Tell me what you're building, share an error,
                or ask me to write a complete script.
            </p>
            <div class="welcome-tip">
                ✨ Ready-to-copy code · Godot 4.x only
            </div>
        </div>
    </main>

    <footer class="composer-wrap">
        <div class="composer">
            <textarea id="prompt" rows="1"
                placeholder="Ask Alya anything about Godot 4.x..."></textarea>
            <button class="send-btn" id="sendButton" aria-label="Send">➤</button>
        </div>

        <div class="bottom-tools">
            <div class="tool-group">
                <button class="tool-btn" id="imageButton">✧ Image</button>
                <button class="tool-btn" id="clearButton">Clear chat</button>
            </div>
            <div class="footer-note">Created by Alnard</div>
        </div>
    </footer>

</div>

<div class="overlay" id="settingsOverlay">
    <aside class="sidebar">
        <div class="sidebar-head">
            <h2>⚙ Settings</h2>
            <button class="icon-btn" id="closeSettings">×</button>
        </div>

        <div class="setting">
            <label for="characterSelect">Assistant style</label>
            <select id="characterSelect">
                <option value="alya">Alya</option>
                <option value="friendly">Friendly</option>
                <option value="genius">Genius</option>
                <option value="calm">Calm</option>
                <option value="custom">Custom</option>
            </select>
        </div>

        <div class="setting" id="customSetting" style="display:none">
            <label for="customPersonality">Custom personality</label>
            <textarea id="customPersonality"
                placeholder="Describe how Alya should communicate..."></textarea>
        </div>

        <div class="setting">
            <label for="accentColor">Accent colour</label>
            <input type="color" id="accentColor" value="#a78bfa">
        </div>

        <div class="setting">
            <label>
                <input type="checkbox" id="voiceToggle">
                Enable voice replies
            </label>
        </div>

        <button class="primary-btn" id="saveSettings">Save settings</button>
        <button class="secondary-btn" id="resetSettings">Reset settings</button>
    </aside>
</div>

<section id="imagePanel">
    <div class="image-head">
        <h2>✧ Image Generator</h2>
        <button class="icon-btn" id="closeImage">×</button>
    </div>

    <textarea id="imagePrompt"
        placeholder="Describe the image you want to create..."></textarea>

    <button class="primary-btn" id="generateImage">Generate image</button>

    <div id="imageResult">Your generated image will appear here.</div>
</section>

<div id="toast"></div>

<script>
"use strict";

const GODOT4_RULES = `
You are a Godot 4.x GDScript coding assistant.

Write code strictly for Godot 4.x. Never use Godot 3 syntax,
APIs, nodes, methods, or examples. Use correct Godot 4.x APIs.
Prefer complete, ready-to-paste scripts. Clearly say which node
each script attaches to. Keep code compact and mobile-friendly.
Use the user's existing node names and scene structure.
Avoid unnecessary files. Fix errors using Godot 4.x syntax only.
Explain steps clearly for a user working on a phone.

CODE FORMATTING:
Wrap code in Markdown triple-backtick fences with a language label,
such as gdscript, python, javascript, html, or bash.
Keep explanations outside code blocks.
Use separate code blocks for separate scripts.
Make each script complete and ready to paste.
Never put explanations inside code blocks.
`;

const characters = {
    alya: "You are Alya, a friendly Godot 4.x development assistant. Help the user build their game step by step. Speak naturally and casually. Avoid roleplay actions.",
    friendly: "You are a friendly Godot 4.x coding assistant. Explain things simply and solve problems step by step.",
    genius: "You are an expert Godot 4.x developer. Give technically accurate solutions and explain important details.",
    calm: "You are a calm, patient Godot 4.x coding assistant. Explain errors and solutions clearly without overwhelming the user.",
    custom: "You are a customizable Godot 4.x coding assistant. Follow the user's custom personality while obeying all Godot 4.x coding rules."
};

let history = [];
let isSending = false;
let voiceEnabled = false;
let currentAudio = null;

const $ = id => document.getElementById(id);

function showToast(message) {
    const toast = $("toast");
    toast.textContent = message;
    toast.classList.add("show");
    clearTimeout(showToast.timer);
    showToast.timer = setTimeout(() => toast.classList.remove("show"), 1800);
}

function scrollToBottom() {
    const chat = $("chat");
    chat.scrollTop = chat.scrollHeight;
}

function getPersonality() {
    const selected = $("characterSelect").value;
    const custom = $("customPersonality").value.trim();

    let selectedPersonality = characters[selected] || characters.alya;

    if (selected === "custom" && custom) {
        selectedPersonality += "\nUser's custom style:\n" + custom;
    }

    return GODOT4_RULES + "\n\n" + selectedPersonality;
}

/*
 * Converts fenced Markdown code blocks into safe code cards.
 * Only actual fenced blocks receive a Copy button.
 * Code is inserted with textContent to avoid HTML injection.
 */
function renderReply(text, container) {
    const source = String(text ?? "");
    const fenceRegex = /```([^\n`]*)\n([\s\S]*?)(?:```|$)/g;

    let lastIndex = 0;
    let match;

    while ((match = fenceRegex.exec(source)) !== null) {
        const before = source.slice(lastIndex, match.index);

        if (before) {
            container.appendChild(document.createTextNode(before));
        }

        let language = match[1].trim() || "code";
        let code = match[2];

        if (code.endsWith("\n")) {
            code = code.slice(0, -1);
        }

        const card = document.createElement("div");
        card.className = "code-card";

        const header = document.createElement("div");
        header.className = "code-header";

        const label = document.createElement("span");
        label.className = "code-language";
        label.textContent = language;

        const copyButton = document.createElement("button");
        copyButton.className = "copy-code";
        copyButton.type = "button";
        copyButton.textContent = "▢ Copy";

        copyButton.addEventListener("click", async () => {
            const copied = await copyText(code);

            if (copied) {
                copyButton.textContent = "✓ Copied!";
                setTimeout(() => {
                    copyButton.textContent = "▢ Copy";
                }, 1500);
            } else {
                copyButton.textContent = "Select code";
                showToast("Copy failed. Try selecting the code.");
            }
        });

        const pre = document.createElement("pre");
        pre.className = "code-content";

        const codeElement = document.createElement("code");
        codeElement.textContent = code;

        pre.appendChild(codeElement);
        header.append(label, copyButton);
        card.append(header, pre);
        container.appendChild(card);

        lastIndex = fenceRegex.lastIndex;
    }

    const remaining = source.slice(lastIndex);

    if (remaining) {
        container.appendChild(document.createTextNode(remaining));
    }
}

async function copyText(text) {
    try {
        if (navigator.clipboard && window.isSecureContext) {
            await navigator.clipboard.writeText(text);
            return true;
        }
    } catch (error) {
        // Try the Android-friendly fallback below.
    }

    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.left = "-9999px";
    area.style.top = "0";

    document.body.appendChild(area);
    area.focus();
    area.select();
    area.setSelectionRange(0, area.value.length);

    let copied = false;

    try {
        copied = document.execCommand("copy");
    } catch (error) {
        copied = false;
    }

    area.remove();
    return copied;
}

function addMessage(text, type) {
    const welcome = $("welcome");
    if (welcome) welcome.remove();

    const row = document.createElement("div");
    row.className = "message " + type;

    const bubble = document.createElement("div");
    bubble.className = "bubble";

    if (type === "ai") {
        renderReply(text, bubble);
    } else {
        bubble.textContent = String(text);
    }

    row.appendChild(bubble);
    $("chat").appendChild(row);
    scrollToBottom();

    return row;
}

function addTyping() {
    const row = document.createElement("div");
    row.className = "message ai";
    row.id = "typingRow";

    const bubble = document.createElement("div");
    bubble.className = "bubble";

    const typing = document.createElement("div");
    typing.className = "typing";

    for (let i = 0; i < 3; i++) {
        typing.appendChild(document.createElement("span"));
    }

    bubble.appendChild(typing);
    row.appendChild(bubble);
    $("chat").appendChild(row);

    scrollToBottom();
}

function speakBase64(audioBase64) {
    if (!audioBase64 || !voiceEnabled) return;

    try {
        if (currentAudio) {
            currentAudio.pause();
            currentAudio = null;
        }

        currentAudio = new Audio("data:audio/mp3;base64," + audioBase64);
        currentAudio.play().catch(() => {
            showToast("Tap the page before playing audio.");
        });
    } catch (error) {
        console.error("Audio playback error:", error);
    }
}

async function sendMessage() {
    if (isSending) return;

    const prompt = $("prompt");
    const message = prompt.value.trim();

    if (!message) return;

    if (!navigator.onLine) {
        showToast("Check your internet connection.");
        return;
    }

    isSending = true;
    $("sendButton").disabled = true;

    addMessage(message, "user");

    history.push({
        role: "user",
        content: message
    });

    prompt.value = "";
    prompt.style.height = "auto";

    addTyping();

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                history: history.slice(-20),
                personality: getPersonality(),
                voice: voiceEnabled
            })
        });

        const data = await response.json();

        const typing = $("typingRow");
        if (typing) typing.remove();

        if (!response.ok || data.error) {
            const errorText = data.error || "Something went wrong.";
            addMessage(errorText, "ai");
            history.pop();
            return;
        }

        const reply = String(data.reply || "I couldn't generate a reply.");

        addMessage(reply, "ai");

        history.push({
            role: "assistant",
            content: reply
        });

        if (data.audio) {
            speakBase64(data.audio);
        }

    } catch (error) {
        const typing = $("typingRow");
        if (typing) typing.remove();

        addMessage(
            "I couldn't connect to the server. Check your connection and try again.",
            "ai"
        );

        history.pop();
        console.error(error);

    } finally {
        isSending = false;
        $("sendButton").disabled = false;
        prompt.focus();
        scrollToBottom();
    }
}

$("sendButton").addEventListener("click", sendMessage);

$("prompt").addEventListener("input", function () {
    this.style.height = "auto";
    this.style.height = Math.min(this.scrollHeight, 125) + "px";
});

$("prompt").addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});

$("menuButton").addEventListener("click", () => {
    $("settingsOverlay").classList.add("open");
});

$("closeSettings").addEventListener("click", () => {
    $("settingsOverlay").classList.remove("open");
});

$("settingsOverlay").addEventListener("click", event => {
    if (event.target === $("settingsOverlay")) {
        $("settingsOverlay").classList.remove("open");
    }
});

$("characterSelect").addEventListener("change", () => {
    $("customSetting").style.display =
        $("characterSelect").value === "custom" ? "block" : "none";
});

function applyAccent(color) {
    document.documentElement.style.setProperty("--accent", color);

    const darker = color;
    document.documentElement.style.setProperty("--accent2", darker);
}

function saveSettings() {
    const settings = {
        character: $("characterSelect").value,
        custom: $("customPersonality").value,
        accent: $("accentColor").value,
        voice: $("voiceToggle").checked
    };

    try {
        localStorage.setItem("alyaSettings", JSON.stringify(settings));
    } catch (error) {
        console.log("Settings could not be saved.");
    }

    voiceEnabled = settings.voice;
    applyAccent(settings.accent);

    $("settingsOverlay").classList.remove("open");
    showToast("Settings saved!");
}

function loadSettings() {
    try {
        const saved = JSON.parse(localStorage.getItem("alyaSettings") || "{}");

        if (saved.character) $("characterSelect").value = saved.character;
        if (saved.custom) $("customPersonality").value = saved.custom;
        if (saved.accent) $("accentColor").value = saved.accent;
        if (typeof saved.voice === "boolean") {
            $("voiceToggle").checked = saved.voice;
        }
    } catch (error) {
        console.log("Using default settings.");
    }

    voiceEnabled = $("voiceToggle").checked;
    applyAccent($("accentColor").value);

    $("customSetting").style.display =
        $("characterSelect").value === "custom" ? "block" : "none";
}

$("saveSettings").addEventListener("click", saveSettings);

$("resetSettings").addEventListener("click", () => {
    try {
        localStorage.removeItem("alyaSettings");
    } catch (error) {}

    $("characterSelect").value = "alya";
    $("customPersonality").value = "";
    $("accentColor").value = "#a78bfa";
    $("voiceToggle").checked = false;

    loadSettings();
    showToast("Settings reset.");
});

$("newChatButton").addEventListener("click", () => {
    if (isSending) {
        showToast("Wait for the current reply to finish.");
        return;
    }

    history = [];
    $("chat").innerHTML = `
        <div class="welcome" id="welcome">
            <div class="welcome-logo">✦</div>
            <h1>New conversation</h1>
            <p>What are we building today?</p>
            <div class="welcome-tip">✨ Godot 4.x · Ready-to-copy code</div>
        </div>
    `;

    if (currentAudio) {
        currentAudio.pause();
        currentAudio = null;
    }

    showToast("New chat started.");
});

$("clearButton").addEventListener("click", () => {
    $("newChatButton").click();
});

$("imageButton").addEventListener("click", () => {
    $("imagePanel").classList.add("open");
});

$("closeImage").addEventListener("click", () => {
    $("imagePanel").classList.remove("open");
});

$("generateImage").addEventListener("click", async () => {
    const prompt = $("imagePrompt").value.trim();

    if (!prompt) {
        showToast("Describe the image first.");
        return;
    }

    if (typeof puter === "undefined" || !puter.ai) {
        $("imageResult").textContent =
            "The image service did not load. Check your internet connection.";
        return;
    }

    const button = $("generateImage");
    button.disabled = true;
    button.textContent = "Generating...";
    $("imageResult").textContent = "Creating your image. Please wait...";

    try {
        const image = await puter.ai.txt2img(
            prompt,
            {
                model: "openai/gpt-image-2",
                quality: "low"
            }
        );

        $("imageResult").innerHTML = "";

        if (image instanceof HTMLElement) {
            image.style.maxWidth = "100%";
            image.style.maxHeight = "100%";
            image.style.objectFit = "contain";
            $("imageResult").appendChild(image);
        } else if (typeof image === "string") {
            const img = document.createElement("img");
            img.src = image;
            img.alt = "Generated image";
            $("imageResult").appendChild(img);
        } else {
            $("imageResult").textContent =
                "The service returned an image in an unsupported format.";
        }

    } catch (error) {
        console.error("Image generation error:", error);
        $("imageResult").textContent =
            "Image generation failed. Check the service and try again.";
    } finally {
        button.disabled = false;
        button.textContent = "Generate image";
    }
});

loadSettings();
</script>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/chat", methods=["POST"])
def chat():
    if not OPENROUTER_API_KEY:
        return jsonify({
            "error": "The server is missing OPENROUTER_API_KEY. Set it in your environment."
        }), 500

    data = request.get_json(silent=True) or {}

    raw_history = data.get("history", [])
    personality = str(data.get("personality", "")).strip()
    want_voice = bool(data.get("voice", False))

    if not isinstance(raw_history, list):
        return jsonify({"error": "Invalid chat history."}), 400

    messages = [{
        "role": "system",
        "content": (
            GODOT4_RULES
            + "\n\n"
            + (personality or PERSONALITIES["alya"])
        )
    }]

    # Keep only recent, valid messages and limit their size.
    for item in raw_history[-20:]:
        if not isinstance(item, dict):
            continue

        role = item.get("role")
        content = item.get("content")

        if role not in ("user", "assistant"):
            continue

        if not isinstance(content, str) or not content.strip():
            continue

        messages.append({
            "role": role,
            "content": content[:12000]
        })

    if len(messages) == 1:
        return jsonify({"error": "Please enter a message first."}), 400

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://my-ai-companion-dtoi.onrender.com/",
                "X-Title": "Alya AI Companion",
            },
            json={
                "model": OPENROUTER_MODEL,
                "messages": messages,
                "temperature": 0.7,
            },
            timeout=120,
        )

        if not response.ok:
            print("OpenRouter error:", response.status_code, response.text[:500])
            return jsonify({
                "error": "The AI service is unavailable right now. Try again shortly."
            }), 502

        result = response.json()
        choices = result.get("choices", [])

        if not choices:
            return jsonify({
                "error": "The AI returned an empty response. Please try again."
            }), 502

        reply = choices[0].get("message", {}).get("content", "")

        # Some providers may return content as a list of text blocks.
        if isinstance(reply, list):
            reply = "".join(
                part.get("text", "")
                for part in reply
                if isinstance(part, dict)
            )

        reply = str(reply).strip()

        if not reply:
            return jsonify({
                "error": "The AI returned an empty reply. Please try again."
            }), 502

        output = {"reply": reply}

        # Voice is optional; a missing Fish Audio configuration
        # will simply leave the text reply working normally.
        if want_voice and FISH_API_KEY and FISH_VOICE_ID:
            # Avoid reading large code replies aloud.
            plain_text = re.sub(
                r"```[\s\S]*?```",
                " Code omitted. ",
                reply
            )
            plain_text = re.sub(r"`([^`]+)`", r"\1", plain_text)
            plain_text = plain_text[:2000]

            audio = fish_tts(plain_text)

            if audio:
                output["audio"] = audio

        return jsonify(output)

    except requests.Timeout:
        return jsonify({
            "error": "The AI took too long to respond. Please try again."
        }), 504

    except Exception as error:
        print("Chat error:", error)
        return jsonify({
            "error": "Something went wrong while generating the reply."
        }), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
