import os
import re
import json
import base64
import requests
from flask import Flask, request, jsonify, Response, stream_with_context, render_template_string

app = Flask(__name__)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
FISH_API_KEY = os.getenv("FISH_API_KEY", "")
FISH_VOICE_ID = os.getenv("FISH_VOICE_ID", "")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/free")

session = requests.Session()

BASE_SYSTEM_RULES = """
You are Alya, a fast, versatile, and intelligent AI assistant created by Alnard.

GENERAL RULES:
- Help with any topic the user asks about: coding, writing, brainstorming, general questions, or game development.
- Be concise, direct, and well-structured so replies are fast to read on mobile and desktop screens.
- Use Markdown formatting naturally (bold key terms, bullet lists, and fenced code blocks).

GODOT 4.x CONDITIONAL RULES:
- ONLY apply Godot 4.x rules when the user explicitly asks about Godot, GDScript, or when Godot Specialist Mode is enabled.
- When writing Godot code, write strictly for Godot 4.x (never Godot 3 syntax, nodes, or APIs), state which node each script attaches to, and provide complete, ready-to-paste scripts.

CODE FORMATTING:
- Wrap every code block in Markdown triple backticks with a language label (e.g., gdscript, python, javascript, html, bash).
- Keep explanations outside code blocks and separate distinct files into separate code blocks.
"""

GODOT_SPECIALIST_ADDON = """
[GODOT 4.x SPECIALIST MODE ACTIVE]
- Strictly use Godot 4.x GDScript syntax and APIs. Never use Godot 3 syntax.
- State which node each script attaches to.
- Provide complete, compact, mobile-friendly scripts ready to copy-paste.
"""

PERSONALITIES = {
    "alya": "Speak naturally, warmly, and casually like a smart creative partner. Avoid roleplay actions.",
    "friendly": "Be extra encouraging, approachable, and simple. Break complex topics into easy steps.",
    "genius": "Act as a senior engineer and expert. Give technically deep, accurate solutions.",
    "calm": "Be calm, patient, and reassuring without overwhelming the user.",
    "custom": "Follow the user's custom style instructions carefully while remaining clear and helpful.",
}


def fish_tts(text):
    """Generate speech using Fish Audio when configured."""
    if not FISH_API_KEY or not FISH_VOICE_ID:
        return None

    clean_text = re.sub(r"```[\s\S]*?```", " Code block omitted. ", text)
    clean_text = re.sub(r"[`*_#>-]", "", clean_text).strip()
    if not clean_text:
        return None

    try:
        response = session.post(
            "https://api.fish.audio/v1/tts",
            headers={
                "Authorization": f"Bearer {FISH_API_KEY}",
                "Content-Type": "application/json",
                "model": "s2.1-pro-free",
            },
            json={
                "text": clean_text[:2000],
                "reference_id": FISH_VOICE_ID,
                "format": "mp3",
            },
            timeout=30,
        )

        if response.ok and response.content:
            return base64.b64encode(response.content).decode("utf-8")

    except Exception as error:
        print("Fish Audio error:", error)

    return None


HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<meta name="theme-color" content="#0b0b10">
<title>Alya AI · Studio</title>
<script src="https://js.puter.com/v2/"></script>
<style>
:root {
    --bg: #0b0b10;
    --panel: rgba(24, 24, 34, 0.82);
    --panel-solid: #161620;
    --panel2: #20202e;
    --border: rgba(255, 255, 255, 0.09);
    --border-strong: rgba(255, 255, 255, 0.16);
    --text: #f4f4fa;
    --muted: #9898b0;
    --accent: #a78bfa;
    --accent-dark: #7c3aed;
    --accent-glow: rgba(167, 139, 250, 0.25);
    --user-bg: linear-gradient(135deg, #4c3585, #372566);
    --code-bg: #111118;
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
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
    -webkit-font-smoothing: antialiased;
}

body::before {
    content: "";
    position: fixed;
    top: -18%;
    left: 50%;
    transform: translateX(-50%);
    width: 90vw;
    height: 52vh;
    background: radial-gradient(circle, var(--accent-glow) 0%, transparent 70%);
    pointer-events: none;
    z-index: 0;
}

button, input, textarea, select { font: inherit; }
button {
    cursor: pointer;
    color: inherit;
    transition: transform 0.12s ease, background 0.15s ease, border-color 0.15s ease;
}

#app {
    height: 100dvh;
    display: flex;
    flex-direction: column;
    position: relative;
    overflow: hidden;
    z-index: 1;
}

/* TOPBAR */
.topbar {
    height: 62px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 0 16px;
    background: rgba(11, 11, 16, 0.78);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border-bottom: 1px solid var(--border);
    z-index: 15;
}

.icon-btn {
    width: 38px;
    height: 38px;
    border: 1px solid var(--border);
    border-radius: 12px;
    background: var(--panel2);
    display: grid;
    place-items: center;
    font-size: 17px;
    flex-shrink: 0;
}

.icon-btn:hover { border-color: var(--border-strong); background: #29293b; }
.icon-btn:active, .send-btn:active, .chip:active { transform: scale(0.95); }

.brand { min-width: 0; flex: 1; display: flex; flex-direction: column; }
.brand-row { display: flex; align-items: center; gap: 8px; }
.brand-name { font-size: 16px; font-weight: 700; letter-spacing: 0.2px; }

.badge-pill {
    font-size: 10px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 999px;
    background: rgba(167, 139, 250, 0.15);
    color: var(--accent);
    border: 1px solid rgba(167, 139, 250, 0.3);
    letter-spacing: 0.4px;
    text-transform: uppercase;
}

.brand-sub {
    font-size: 11px;
    color: var(--muted);
    margin-top: 2px;
    display: flex;
    align-items: center;
}

.status-dot {
    display: inline-block;
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #34d399;
    box-shadow: 0 0 8px #34d399;
    margin-right: 6px;
}

/* GOOGLE / YOUTUBE STYLE PROFILE AVATAR */
.profile-wrap { position: relative; display: flex; align-items: center; gap: 8px; }

.avatar-btn {
    width: 38px;
    height: 38px;
    border-radius: 50%;
    padding: 2px;
    border: 1.5px solid var(--accent);
    background: linear-gradient(135deg, var(--accent), var(--accent-dark));
    display: grid;
    place-items: center;
    box-shadow: 0 0 14px var(--accent-glow);
}

.avatar-inner {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    background: #14141f;
    color: #fff;
    font-weight: 800;
    font-size: 15px;
    display: grid;
    place-items: center;
}

/* PROFILE DROPDOWN POPOVER */
.profile-menu {
    position: fixed;
    top: 68px;
    right: 16px;
    width: min(320px, calc(100vw - 32px));
    background: #161620;
    border: 1px solid var(--border-strong);
    border-radius: 20px;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.68);
    padding: 14px;
    z-index: 40;
    display: none;
    animation: popIn 0.15s cubic-bezier(0.16, 1, 0.3, 1);
}

.profile-menu.open { display: block; }

@keyframes popIn {
    from { opacity: 0; transform: translateY(-8px) scale(0.97); }
    to { opacity: 1; transform: translateY(0) scale(1); }
}

.profile-card {
    background: var(--panel2);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 14px;
    display: flex;
    align-items: center;
    gap: 12px;
}

.profile-avatar-lg {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    background: linear-gradient(135deg, var(--accent), var(--accent-dark));
    display: grid;
    place-items: center;
    font-size: 20px;
    font-weight: 800;
    color: #fff;
    flex-shrink: 0;
}

.profile-details { min-width: 0; flex: 1; }
.profile-name {
    font-size: 15px;
    font-weight: 700;
    color: var(--text);
    display: flex;
    align-items: center;
    gap: 5px;
}
.verified-check { color: var(--accent); font-size: 14px; }
.profile-handle { font-size: 12px; color: var(--muted); margin-top: 2px; }
.profile-bio { font-size: 12px; line-height: 1.5; color: #c6c6da; margin: 10px 4px 12px; }
.profile-divider { height: 1px; background: var(--border); margin: 8px 0; }

.profile-action {
    width: 100%;
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 12px;
    border: none;
    border-radius: 11px;
    background: transparent;
    color: var(--text);
    font-size: 13px;
    text-align: left;
}
.profile-action:hover { background: rgba(255, 255, 255, 0.06); }
.profile-action span.ico { width: 22px; text-align: center; font-size: 15px; }

/* CHAT STREAM */
#chat {
    flex: 1;
    min-height: 0;
    overflow-y: auto;
    overscroll-behavior: contain;
    padding: 20px 14px 28px;
}

.welcome {
    max-width: 560px;
    margin: 7vh auto 28px;
    text-align: center;
    padding: 0 10px;
}

.welcome-logo {
    width: 72px;
    height: 72px;
    display: grid;
    place-items: center;
    margin: 0 auto 18px;
    border-radius: 24px;
    background: linear-gradient(135deg, var(--accent), var(--accent-dark));
    box-shadow: 0 12px 36px var(--accent-glow);
    font-size: 32px;
    color: #fff;
}

.welcome h1 { font-size: 28px; font-weight: 800; margin: 0 0 10px; letter-spacing: -0.3px; }
.welcome p { font-size: 14px; line-height: 1.65; color: var(--muted); margin: 0 0 22px; }

.chips-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 9px;
    text-align: left;
}

.chip {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 11px 13px;
    font-size: 12px;
    line-height: 1.4;
    color: #dcdce8;
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.chip:hover { border-color: var(--accent); background: rgba(167, 139, 250, 0.08); }
.chip-title { font-weight: 700; color: var(--text); font-size: 12.5px; }
.chip-desc { color: var(--muted); font-size: 11px; }

@media (max-width: 480px) {
    .chips-grid { grid-template-columns: 1fr; }
}

.message { display: flex; width: 100%; margin: 0 0 16px; min-width: 0; }
.message.user { justify-content: flex-end; }
.message.ai { justify-content: flex-start; gap: 10px; }

.ai-mini-avatar {
    width: 30px;
    height: 30px;
    border-radius: 10px;
    background: linear-gradient(135deg, var(--accent), var(--accent-dark));
    display: grid;
    place-items: center;
    font-size: 14px;
    font-weight: 800;
    color: #fff;
    flex-shrink: 0;
    margin-top: 2px;
}

.bubble {
    max-width: 88%;
    min-width: 0;
    padding: 13px 16px;
    border: 1px solid var(--border);
    border-radius: 18px;
    font-size: 14px;
    line-height: 1.65;
    overflow-wrap: anywhere;
}

.user .bubble {
    max-width: 84%;
    background: var(--user-bg);
    border-color: rgba(167, 139, 250, 0.35);
    border-bottom-right-radius: 5px;
    white-space: pre-wrap;
}

.ai .bubble {
    background: var(--panel);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-bottom-left-radius: 5px;
}

.text-chunk { white-space: pre-wrap; }

.inline-code {
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.1);
    padding: 1px 6px;
    border-radius: 6px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 12.5px;
    color: #e0d4fc;
}

/* CODE CONTAINERS */
.code-card {
    display: block;
    width: 100%;
    max-width: 100%;
    min-width: 0;
    margin: 12px 0;
    overflow: hidden;
    border: 1px solid var(--border-strong);
    border-radius: 14px;
    background: var(--code-bg);
    white-space: normal;
}

.code-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    min-height: 38px;
    padding: 7px 12px;
    background: #1b1b26;
    border-bottom: 1px solid var(--border);
}

.code-language {
    color: var(--accent);
    font-size: 11px;
    font-weight: 750;
    letter-spacing: 0.6px;
    text-transform: uppercase;
}

.code-actions { display: flex; gap: 6px; }

.code-btn {
    padding: 4px 9px;
    border: 1px solid var(--border-strong);
    border-radius: 7px;
    background: var(--panel2);
    color: #eeeef7;
    font-size: 11px;
    line-height: 1.4;
}

.code-btn:hover { border-color: var(--accent); }

.code-content {
    display: block;
    width: 100%;
    max-width: 100%;
    margin: 0;
    padding: 14px;
    overflow-x: auto;
    color: #e6e6f2;
    background: transparent;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 12.5px;
    line-height: 1.6;
    white-space: pre;
    -webkit-overflow-scrolling: touch;
    tab-size: 4;
}

.typing { display: inline-flex; gap: 5px; align-items: center; padding: 5px 2px; }
.typing span {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--accent);
    animation: bounce 1s infinite ease-in-out;
}
.typing span:nth-child(2) { animation-delay: 0.15s; }
.typing span:nth-child(3) { animation-delay: 0.3s; }

@keyframes bounce {
    0%, 60%, 100% { transform: translateY(0); opacity: 0.45; }
    30% { transform: translateY(-5px); opacity: 1; }
}

/* COMPOSER */
.composer-wrap {
    flex-shrink: 0;
    padding: 10px 14px calc(10px + env(safe-area-inset-bottom));
    background: rgba(11, 11, 16, 0.85);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border-top: 1px solid var(--border);
}

.composer {
    display: flex;
    align-items: flex-end;
    gap: 8px;
    max-width: 880px;
    margin: auto;
    padding: 7px 8px 7px 14px;
    background: var(--panel-solid);
    border: 1px solid var(--border-strong);
    border-radius: 20px;
}

.composer:focus-within {
    border-color: var(--accent);
    box-shadow: 0 0 0 3px var(--accent-glow);
}

#prompt {
    flex: 1;
    width: 100%;
    min-width: 0;
    max-height: 130px;
    resize: none;
    padding: 8px 2px;
    border: 0;
    outline: none;
    color: var(--text);
    background: transparent;
    font-size: 14px;
    line-height: 1.5;
}

#prompt::placeholder { color: #77778e; }

.send-btn {
    width: 40px;
    height: 40px;
    flex-shrink: 0;
    border: 0;
    border-radius: 14px;
    background: linear-gradient(135deg, var(--accent), var(--accent-dark));
    color: white;
    font-size: 17px;
    font-weight: 700;
    display: grid;
    place-items: center;
}

.send-btn:disabled { opacity: 0.45; }

.bottom-tools {
    display: flex;
    justify-content: space-between;
    align-items: center;
    max-width: 880px;
    margin: 8px auto 0;
    gap: 10px;
}

.tool-group { display: flex; gap: 7px; }

.tool-btn {
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 5px 10px;
    background: var(--panel-solid);
    color: var(--muted);
    font-size: 11.5px;
    display: inline-flex;
    align-items: center;
    gap: 5px;
}

.tool-btn:hover { border-color: var(--border-strong); color: var(--text); }
.footer-note { color: #77778e; font-size: 11px; font-weight: 500; }
.footer-note strong { color: var(--accent); font-weight: 600; }

/* DRAWER & MODALS */
.overlay {
    position: fixed;
    inset: 0;
    display: none;
    z-index: 30;
    background: rgba(0, 0, 0, 0.65);
    backdrop-filter: blur(4px);
}
.overlay.open { display: block; }

.sidebar {
    position: absolute;
    top: 0;
    left: 0;
    bottom: 0;
    width: min(330px, 88vw);
    padding: 20px;
    overflow-y: auto;
    background: #14141e;
    border-right: 1px solid var(--border-strong);
}

.sidebar-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 22px;
}
.sidebar-head h2 { font-size: 18px; margin: 0; }

.setting { margin-bottom: 18px; }
.setting label { display: block; margin-bottom: 7px; font-size: 12px; color: #c8c8d8; font-weight: 600; }

.setting select, .setting input[type="text"], .setting textarea {
    width: 100%;
    padding: 10px 12px;
    border: 1px solid var(--border-strong);
    border-radius: 11px;
    outline: none;
    background: var(--panel2);
    color: var(--text);
    font-size: 13px;
}

.setting textarea { resize: vertical; min-height: 85px; }
.setting input[type="color"] {
    width: 100%;
    height: 40px;
    border: 1px solid var(--border-strong);
    border-radius: 10px;
    background: var(--panel2);
    cursor: pointer;
}

.toggle-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 11px 12px;
    border-radius: 12px;
    background: var(--panel2);
    border: 1px solid var(--border);
    cursor: pointer;
}
.toggle-row span { font-size: 13px; color: var(--text); }
.toggle-row input[type="checkbox"] { accent-color: var(--accent); width: 18px; height: 18px; }

.primary-btn {
    width: 100%;
    padding: 11px;
    border: 0;
    border-radius: 11px;
    background: linear-gradient(135deg, var(--accent), var(--accent-dark));
    color: white;
    font-weight: 700;
    font-size: 13px;
}

.secondary-btn {
    width: 100%;
    padding: 10px;
    margin-top: 8px;
    border: 1px solid var(--border-strong);
    border-radius: 11px;
    background: var(--panel2);
    color: var(--text);
    font-size: 13px;
}

#imagePanel {
    position: fixed;
    inset: 0;
    z-index: 35;
    display: none;
    flex-direction: column;
    padding: 18px;
    background: var(--bg);
}
#imagePanel.open { display: flex; }

.image-inner {
    max-width: 720px;
    width: 100%;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    height: 100%;
}

.image-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 15px; }
.image-head h2 { font-size: 18px; margin: 0; }

#imagePrompt {
    width: 100%;
    min-height: 90px;
    resize: vertical;
    padding: 12px 14px;
    border: 1px solid var(--border-strong);
    border-radius: 14px;
    background: var(--panel-solid);
    color: var(--text);
    outline: none;
    font-size: 14px;
}

#generateImage { margin-top: 10px; }

#imageResult {
    flex: 1;
    min-height: 0;
    margin-top: 16px;
    padding: 16px;
    border: 1px dashed var(--border-strong);
    border-radius: 16px;
    background: var(--panel);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 12px;
    overflow: auto;
    color: var(--muted);
    font-size: 13px;
    text-align: center;
}

#imageResult img { max-width: 100%; max-height: 75%; object-fit: contain; border-radius: 12px; }

#toast {
    position: fixed;
    left: 50%;
    bottom: 95px;
    z-index: 60;
    transform: translate(-50%, 15px);
    opacity: 0;
    pointer-events: none;
    padding: 9px 15px;
    border: 1px solid var(--border-strong);
    border-radius: 12px;
    background: #232332;
    color: white;
    font-size: 12px;
    transition: 0.2s;
}
#toast.show { opacity: 1; transform: translate(-50%, 0); }

@media (min-width: 700px) {
    #chat {
        padding-left: max(20px, calc((100% - 860px) / 2));
        padding-right: max(20px, calc((100% - 860px) / 2));
    }
    .bubble { max-width: 82%; }
}
</style>
</head>
<body>
<div id="app">
    <header class="topbar">
        <button class="icon-btn" id="menuButton" aria-label="Open settings">☰</button>

        <div class="brand">
            <div class="brand-row">
                <span class="brand-name">Alya AI</span>
                <span class="badge-pill">Studio</span>
            </div>
            <div class="brand-sub">
                <span class="status-dot"></span><span id="subStatus">General AI · Instant Stream</span>
            </div>
        </div>

        <div class="profile-wrap">
            <button class="icon-btn" id="newChatButton" aria-label="New chat" title="New Chat">＋</button>
            <button class="avatar-btn" id="profileButton" aria-label="Creator Profile" title="Creator Profile">
                <div class="avatar-inner">A</div>
            </button>
        </div>
    </header>

    <!-- GOOGLE / YOUTUBE STYLE PROFILE POPOVER -->
    <div class="profile-menu" id="profileMenu">
        <div class="profile-card">
            <div class="profile-avatar-lg">A</div>
            <div class="profile-details">
                <div class="profile-name">Alnard <span class="verified-check">✔</span></div>
                <div class="profile-handle">@alnard · Creator &amp; Developer</div>
            </div>
        </div>
        <div class="profile-bio">
            Building fast, mobile-friendly AI tools, games, and creative apps. Ask Alya anything—or mention <strong>Godot 4</strong> for instant GDScript help.
        </div>
        <div class="profile-divider"></div>
        <button class="profile-action" id="profileSettingsBtn">
            <span class="ico">⚙️</span> Customize Assistant &amp; Theme
        </button>
        <button class="profile-action" id="profileImageBtn">
            <span class="ico">🎨</span> Open AI Image Studio
        </button>
        <button class="profile-action" id="profileClearBtn">
            <span class="ico">🧹</span> Start Fresh Conversation
        </button>
    </div>

    <main id="chat">
        <div class="welcome" id="welcome">
            <div class="welcome-logo">✦</div>
            <h1>Hey, I'm Alya</h1>
            <p>
                Your all-purpose AI studio for coding, writing, brainstorming, and problem-solving.
                Need <strong>Godot 4.x</strong> scripts? Just ask!
            </p>
            <div class="chips-grid">
                <button class="chip" data-prompt="Write a clean Python script to organize files in a folder by extension.">
                    <span class="chip-title">🐍 Python Automation</span>
                    <span class="chip-desc">Organize files cleanly by extension</span>
                </button>
                <button class="chip" data-prompt="Write a complete Godot 4.x 2D CharacterBody2D movement script with jump and gravity.">
                    <span class="chip-title">🎮 Godot 4.x Movement</span>
                    <span class="chip-desc">2D CharacterBody2D controller script</span>
                </button>
                <button class="chip" data-prompt="Give me 5 creative app or indie game ideas I can build solo.">
                    <span class="chip-title">💡 Creative Brainstorm</span>
                    <span class="chip-desc">Solo app &amp; indie game concepts</span>
                </button>
                <button class="chip" data-prompt="Explain how async/await works in JavaScript with a simple practical example.">
                    <span class="chip-title">⚡ Quick Concept Guide</span>
                    <span class="chip-desc">Learn async/await step by step</span>
                </button>
            </div>
        </div>
    </main>

    <footer class="composer-wrap">
        <div class="composer">
            <textarea id="prompt" rows="1" placeholder="Ask Alya anything... (mention Godot 4 for GDScript mode)"></textarea>
            <button class="send-btn" id="sendButton" aria-label="Send">➤</button>
        </div>
        <div class="bottom-tools">
            <div class="tool-group">
                <button class="tool-btn" id="imageButton">✧ Image Studio</button>
                <button class="tool-btn" id="clearButton">Clear chat</button>
            </div>
            <div class="footer-note">Crafted by <strong>Alnard</strong></div>
        </div>
    </footer>
</div>

<!-- SETTINGS DRAWER -->
<div class="overlay" id="settingsOverlay">
    <aside class="sidebar">
        <div class="sidebar-head">
            <h2>⚙ Studio Settings</h2>
            <button class="icon-btn" id="closeSettings">×</button>
        </div>

        <div class="setting">
            <label for="characterSelect">Assistant Style</label>
            <select id="characterSelect">
                <option value="alya">Alya (Balanced &amp; Natural)</option>
                <option value="friendly">Friendly &amp; Simple</option>
                <option value="genius">Genius (Technical Expert)</option>
                <option value="calm">Calm &amp; Patient</option>
                <option value="custom">Custom Personality</option>
            </select>
        </div>

        <div class="setting" id="customSetting" style="display:none">
            <label for="customPersonality">Custom Personality</label>
            <textarea id="customPersonality" placeholder="Describe how Alya should communicate..."></textarea>
        </div>

        <div class="setting">
            <label for="accentColor">Studio Accent Color</label>
            <input type="color" id="accentColor" value="#a78bfa">
        </div>

        <div class="setting">
            <label class="toggle-row">
                <span>Always Lock Godot 4.x Mode</span>
                <input type="checkbox" id="godotToggle">
            </label>
        </div>

        <div class="setting">
            <label class="toggle-row">
                <span>Enable Voice Replies (TTS)</span>
                <input type="checkbox" id="voiceToggle">
            </label>
        </div>

        <button class="primary-btn" id="saveSettings">Save Settings</button>
        <button class="secondary-btn" id="resetSettings">Reset Defaults</button>
    </aside>
</div>

<!-- IMAGE STUDIO -->
<section id="imagePanel">
    <div class="image-inner">
        <div class="image-head">
            <h2>✧ AI Image Studio</h2>
            <button class="icon-btn" id="closeImage">×</button>
        </div>
        <textarea id="imagePrompt" placeholder="Describe the image, concept art, or icon you want to generate..."></textarea>
        <button class="primary-btn" id="generateImage">Generate Image</button>
        <div id="imageResult">Your generated image will appear here.</div>
    </div>
</section>

<div id="toast"></div>

<script>
"use strict";

const BASE_RULES = `You are Alya, a fast, versatile, and intelligent AI assistant created by Alnard. Help with any topic the user asks about: coding, writing, brainstorming, or Q&A. Be concise and direct. ONLY enforce Godot 4.x rules when the user mentions Godot/GDScript or when Godot Specialist Mode is enabled. Wrap every code block in Markdown triple-backtick fences with a language label (e.g., gdscript, python, javascript, html). Keep explanations outside code blocks.`;

const GODOT_ADDON = `[GODOT 4.x SPECIALIST MODE] Write code strictly for Godot 4.x. Never use Godot 3 syntax, APIs, or nodes. State which node each script attaches to. Keep scripts complete and mobile-friendly.`;

const characters = {
    alya: "Speak naturally, warmly, and casually like a smart creative partner. Avoid roleplay actions.",
    friendly: "Be extra encouraging, approachable, and simple. Break complex topics into easy steps.",
    genius: "Act as a senior engineer and expert. Give technically deep, accurate solutions.",
    calm: "Be calm, patient, and reassuring without overwhelming the user.",
    custom: "Follow the user's custom personality instructions carefully."
};

let history = [];
let isSending = false;
let voiceEnabled = false;
let forceGodotMode = false;
let currentAudio = null;

const $ = id => document.getElementById(id);

function showToast(message) {
    const toast = $("toast");
    toast.textContent = message;
    toast.classList.add("show");
    clearTimeout(showToast.timer);
    showToast.timer = setTimeout(() => toast.classList.remove("show"), 2000);
}

function scrollToBottom() {
    const chat = $("chat");
    chat.scrollTop = chat.scrollHeight;
}

function isGodotQuery(text) {
    return forceGodotMode || /\b(godot|gdscript|characterbody2d|characterbody3d|node2d|node3d|tilemap|rigidbody2d|area2d|\.gd)\b/i.test(text);
}

function getPersonality(latestMessage = "") {
    const selected = $("characterSelect").value;
    const custom = $("customPersonality").value.trim();

    let selectedPersonality = characters[selected] || characters.alya;
    if (selected === "custom" && custom) {
        selectedPersonality += "\nUser's custom style:\n" + custom;
    }

    const godotPart = isGodotQuery(latestMessage) ? ("\n" + GODOT_ADDON) : "";
    return BASE_RULES + "\n" + selectedPersonality + godotPart;
}

function renderFormattedText(text, parent) {
    const parts = text.split(/(`[^`\n]+`|\*\*[^*\n]+\*\*)/g);
    for (const part of parts) {
        if (!part) continue;
        if (part.startsWith("`") && part.endsWith("`") && part.length > 2) {
            const code = document.createElement("code");
            code.className = "inline-code";
            code.textContent = part.slice(1, -1);
            parent.appendChild(code);
        } else if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
            const strong = document.createElement("strong");
            strong.textContent = part.slice(2, -2);
            parent.appendChild(strong);
        } else {
            parent.appendChild(document.createTextNode(part));
        }
    }
}

function renderReply(text, container) {
    container.innerHTML = "";
    const source = String(text ?? "");
    const fenceRegex = /```([^\n`]*)\n([\s\S]*?)(?:```|$)/g;

    let lastIndex = 0;
    let match;

    while ((match = fenceRegex.exec(source)) !== null) {
        const before = source.slice(lastIndex, match.index);
        if (before) {
            const span = document.createElement("span");
            span.className = "text-chunk";
            renderFormattedText(before, span);
            container.appendChild(span);
        }

        const language = match[1].trim() || "code";
        let code = match[2];
        if (code.endsWith("\n")) code = code.slice(0, -1);

        const card = document.createElement("div");
        card.className = "code-card";

        const header = document.createElement("div");
        header.className = "code-header";

        const label = document.createElement("span");
        label.className = "code-language";
        label.textContent = language;

        const actions = document.createElement("div");
        actions.className = "code-actions";

        const copyButton = document.createElement("button");
        copyButton.className = "code-btn";
        copyButton.type = "button";
        copyButton.textContent = "▢ Copy";

        copyButton.addEventListener("click", async () => {
            const copied = await copyText(code);
            if (copied) {
                copyButton.textContent = "✓ Copied";
                setTimeout(() => { copyButton.textContent = "▢ Copy"; }, 1500);
            } else {
                showToast("Copy failed. Try selecting the code.");
            }
        });

        const downloadButton = document.createElement("button");
        downloadButton.className = "code-btn";
        downloadButton.type = "button";
        downloadButton.textContent = "⬇ Save";
        downloadButton.addEventListener("click", () => {
            const extMap = { gdscript: "gd", python: "py", javascript: "js", html: "html", css: "css", bash: "sh" };
            const ext = extMap[language.toLowerCase()] || "txt";
            const blob = new Blob([code], { type: "text/plain;charset=utf-8" });
            const url = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = `alya_snippet.${ext}`;
            a.click();
            URL.revokeObjectURL(url);
        });

        actions.append(copyButton, downloadButton);

        const pre = document.createElement("pre");
        pre.className = "code-content";
        const codeElement = document.createElement("code");
        codeElement.textContent = code;

        pre.appendChild(codeElement);
        header.append(label, actions);
        card.append(header, pre);
        container.appendChild(card);

        lastIndex = fenceRegex.lastIndex;
    }

    const remaining = source.slice(lastIndex);
    if (remaining) {
        const span = document.createElement("span");
        span.className = "text-chunk";
        renderFormattedText(remaining, span);
        container.appendChild(span);
    }
}

async function copyText(text) {
    try {
        if (navigator.clipboard && window.isSecureContext) {
            await navigator.clipboard.writeText(text);
            return true;
        }
    } catch (e) {}

    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.left = "-9999px";
    document.body.appendChild(area);
    area.select();
    area.setSelectionRange(0, area.value.length);

    let copied = false;
    try { copied = document.execCommand("copy"); } catch (e) { copied = false; }
    area.remove();
    return copied;
}

function addMessage(text, type) {
    const welcome = $("welcome");
    if (welcome) welcome.remove();

    const row = document.createElement("div");
    row.className = "message " + type;

    if (type === "ai") {
        const avatar = document.createElement("div");
        avatar.className = "ai-mini-avatar";
        avatar.textContent = "✦";
        row.appendChild(avatar);
    }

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
    return bubble;
}

function createStreamingBubble() {
    const welcome = $("welcome");
    if (welcome) welcome.remove();

    const row = document.createElement("div");
    row.className = "message ai";

    const avatar = document.createElement("div");
    avatar.className = "ai-mini-avatar";
    avatar.textContent = "✦";

    const bubble = document.createElement("div");
    bubble.className = "bubble";

    const typing = document.createElement("div");
    typing.className = "typing";
    for (let i = 0; i < 3; i++) typing.appendChild(document.createElement("span"));

    bubble.appendChild(typing);
    row.append(avatar, bubble);
    $("chat").appendChild(row);
    scrollToBottom();
    return bubble;
}

function speakBase64(audioBase64) {
    if (!audioBase64 || !voiceEnabled) return;
    try {
        if (currentAudio) {
            currentAudio.pause();
            currentAudio = null;
        }
        currentAudio = new Audio("data:audio/mp3;base64," + audioBase64);
        currentAudio.play().catch(() => showToast("Tap the page before playing audio."));
    } catch (error) {
        console.error("Audio playback error:", error);
    }
}

async function fetchVoice(text) {
    if (!voiceEnabled || !text.trim()) return;
    try {
        const res = await fetch("/tts", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text })
        });
        if (!res.ok) return;
        const data = await res.json();
        if (data.audio) speakBase64(data.audio);
    } catch (e) {}
}

async function sendMessage(presetText = null) {
    if (isSending) return;

    const prompt = $("prompt");
    const message = (presetText ?? prompt.value).trim();
    if (!message) return;

    if (!navigator.onLine) {
        showToast("Check your internet connection.");
        return;
    }

    isSending = true;
    $("sendButton").disabled = true;

    const godotActive = isGodotQuery(message);
    $("subStatus").textContent = godotActive ? "Godot 4.x Mode · Streaming" : "General AI · Streaming";

    addMessage(message, "user");
    history.push({ role: "user", content: message });

    prompt.value = "";
    prompt.style.height = "auto";

    const aiBubble = createStreamingBubble();
    let fullReply = "";
    let lastRender = 0;

    try {
        const response = await fetch("/chat_stream", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                history: history.slice(-16),
                personality: getPersonality(message),
                godot_mode: godotActive
            })
        });

        if (!response.ok || !response.body) {
            const errData = await response.json().catch(() => ({}));
            renderReply(errData.error || "Something went wrong.", aiBubble);
            history.pop();
            return;
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder("utf-8");
        let buffer = "";

        while (true) {
            const { done, value } = await reader.read();
            if (done) break;

            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split("\n");
            buffer = lines.pop();

            for (const line of lines) {
                if (!line.startsWith("data: ")) continue;
                const payload = line.slice(6);
                if (payload === "[DONE]") break;

                try {
                    const parsed = JSON.parse(payload);
                    if (parsed.error) {
                        renderReply(parsed.error, aiBubble);
                        history.pop();
                        return;
                    }
                    if (parsed.token) {
                        fullReply += parsed.token;
                        const now = performance.now();
                        if (now - lastRender > 45) {
                            renderReply(fullReply, aiBubble);
                            scrollToBottom();
                            lastRender = now;
                        }
                    }
                } catch (e) {}
            }
        }

        if (!fullReply.trim()) {
            fullReply = "I couldn't generate a reply.";
        }

        renderReply(fullReply, aiBubble);
        history.push({ role: "assistant", content: fullReply });
        fetchVoice(fullReply);

    } catch (error) {
        renderReply("I couldn't connect to the server. Check your connection and try again.", aiBubble);
        history.pop();
        console.error(error);
    } finally {
        isSending = false;
        $("sendButton").disabled = false;
        $("subStatus").textContent = forceGodotMode ? "Godot 4.x Mode · Locked" : "General AI · Ready";
        prompt.focus();
        scrollToBottom();
    }
}

function resetConversation() {
    history = [];
    $("chat").innerHTML = `
        <div class="welcome" id="welcome">
            <div class="welcome-logo">✦</div>
            <h1>Hey, I'm Alya</h1>
            <p>
                Your all-purpose AI studio for coding, writing, brainstorming, and problem-solving.
                Need <strong>Godot 4.x</strong> scripts? Just ask!
            </p>
            <div class="chips-grid">
                <button class="chip" data-prompt="Write a clean Python script to organize files in a folder by extension.">
                    <span class="chip-title">🐍 Python Automation</span>
                    <span class="chip-desc">Organize files cleanly by extension</span>
                </button>
                <button class="chip" data-prompt="Write a complete Godot 4.x 2D CharacterBody2D movement script with jump and gravity.">
                    <span class="chip-title">🎮 Godot 4.x Movement</span>
                    <span class="chip-desc">2D CharacterBody2D controller script</span>
                </button>
                <button class="chip" data-prompt="Give me 5 creative app or indie game ideas I can build solo.">
                    <span class="chip-title">💡 Creative Brainstorm</span>
                    <span class="chip-desc">Solo app &amp; indie game concepts</span>
                </button>
                <button class="chip" data-prompt="Explain how async/await works in JavaScript with a simple practical example.">
                    <span class="chip-title">⚡ Quick Concept Guide</span>
                    <span class="chip-desc">Learn async/await step by step</span>
                </button>
            </div>
        </div>
    `;
    bindChips();
    $("subStatus").textContent = forceGodotMode ? "Godot 4.x Mode · Locked" : "General AI · Ready";
}

function bindChips() {
    document.querySelectorAll(".chip").forEach(chip => {
        chip.addEventListener("click", () => sendMessage(chip.dataset.prompt));
    });
}

$("sendButton").addEventListener("click", () => sendMessage());

$("prompt").addEventListener("input", function () {
    this.style.height = "auto";
    this.style.height = Math.min(this.scrollHeight, 130) + "px";
});

$("prompt").addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});

/* Google / YouTube Style Profile Menu Toggle */
$("profileButton").addEventListener("click", event => {
    event.stopPropagation();
    $("profileMenu").classList.toggle("open");
});

document.addEventListener("click", event => {
    const menu = $("profileMenu");
    if (menu.classList.contains("open") && !menu.contains(event.target) && !($("profileButton").contains(event.target))) {
        menu.classList.remove("open");
    }
});

$("profileSettingsBtn").addEventListener("click", () => {
    $("profileMenu").classList.remove("open");
    $("settingsOverlay").classList.add("open");
});

$("profileImageBtn").addEventListener("click", () => {
    $("profileMenu").classList.remove("open");
    $("imagePanel").classList.add("open");
});

$("profileClearBtn").addEventListener("click", () => {
    $("profileMenu").classList.remove("open");
    resetConversation();
    showToast("Started a fresh chat!");
});

$("menuButton").addEventListener("click", () => $("settingsOverlay").classList.add("open"));
$("closeSettings").addEventListener("click", () => $("settingsOverlay").classList.remove("open"));
$("settingsOverlay").addEventListener("click", e => {
    if (e.target === $("settingsOverlay")) $("settingsOverlay").classList.remove("open");
});

$("characterSelect").addEventListener("change", () => {
    $("customSetting").style.display = $("characterSelect").value === "custom" ? "block" : "none";
});

$("newChatButton").addEventListener("click", () => {
    resetConversation();
    showToast("New chat ready");
});

$("clearButton").addEventListener("click", () => {
    resetConversation();
    showToast("Chat cleared");
});

$("imageButton").addEventListener("click", () => $("imagePanel").classList.add("open"));
$("closeImage").addEventListener("click", () => $("imagePanel").classList.remove("open"));

$("generateImage").addEventListener("click", async () => {
    const prompt = $("imagePrompt").value.trim();
    const result = $("imageResult");
    if (!prompt) {
        showToast("Enter an image prompt first.");
        return;
    }

    result.textContent = "Generating your artwork...";
    try {
        if (typeof puter === "undefined" || !puter.ai?.txt2img) {
            result.textContent = "Puter.js image service is unavailable right now.";
            return;
        }
        const img = await puter.ai.txt2img(prompt);
        result.innerHTML = "";
        result.appendChild(img);

        const dl = document.createElement("a");
        dl.href = img.src;
        dl.download = "alya_art.png";
        dl.className = "tool-btn";
        dl.textContent = "⬇ Download Image";
        result.appendChild(dl);
    } catch (err) {
        result.textContent = "Image generation failed. Please try again.";
        console.error(err);
    }
});

function shadeColor(hex, percent) {
    const num = parseInt(hex.replace("#", ""), 16);
    const amt = Math.round(2.55 * percent);
    const R = Math.min(255, Math.max(0, (num >> 16) + amt));
    const G = Math.min(255, Math.max(0, (num >> 8 & 0x00FF) + amt));
    const B = Math.min(255, Math.max(0, (num & 0x0000FF) + amt));
    return "#" + (0x1000000 + R * 0x10000 + G * 0x100 + B).toString(16).slice(1);
}

function applyAccent(color) {
    document.documentElement.style.setProperty("--accent", color);
    document.documentElement.style.setProperty("--accent-dark", shadeColor(color, -25));
    document.documentElement.style.setProperty("--accent-glow", color + "40");
}

function saveSettings() {
    const settings = {
        character: $("characterSelect").value,
        custom: $("customPersonality").value,
        accent: $("accentColor").value,
        voice: $("voiceToggle").checked,
        godot: $("godotToggle").checked
    };

    try { localStorage.setItem("alyaSettings", JSON.stringify(settings)); } catch (e) {}

    voiceEnabled = settings.voice;
    forceGodotMode = settings.godot;
    applyAccent(settings.accent);
    $("subStatus").textContent = forceGodotMode ? "Godot 4.x Mode · Locked" : "General AI · Ready";

    $("settingsOverlay").classList.remove("open");
    showToast("Settings saved!");
}

function loadSettings() {
    try {
        const saved = JSON.parse(localStorage.getItem("alyaSettings") || "{}");
        if (saved.character) $("characterSelect").value = saved.character;
        if (saved.custom) $("customPersonality").value = saved.custom;
        if (saved.accent) {
            $("accentColor").value = saved.accent;
            applyAccent(saved.accent);
        }
        if (typeof saved.voice === "boolean") {
            voiceEnabled = saved.voice;
            $("voiceToggle").checked = saved.voice;
        }
        if (typeof saved.godot === "boolean") {
            forceGodotMode = saved.godot;
            $("godotToggle").checked = saved.godot;
            if (forceGodotMode) $("subStatus").textContent = "Godot 4.x Mode · Locked";
        }
        $("customSetting").style.display = $("characterSelect").value === "custom" ? "block" : "none";
    } catch (e) {}
}

$("saveSettings").addEventListener("click", saveSettings);
$("resetSettings").addEventListener("click", () => {
    localStorage.removeItem("alyaSettings");
    $("characterSelect").value = "alya";
    $("customPersonality").value = "";
    $("accentColor").value = "#a78bfa";
    $("voiceToggle").checked = false;
    $("godotToggle").checked = false;
    voiceEnabled = false;
    forceGodotMode = false;
    applyAccent("#a78bfa");
    $("customSetting").style.display = "none";
    $("subStatus").textContent = "General AI · Ready";
    showToast("Settings reset to default");
});

bindChips();
loadSettings();
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML)


@app.route("/chat_stream", methods=["POST"])
def chat_stream():
    if not OPENROUTER_API_KEY:
        return jsonify({"error": "OPENROUTER_API_KEY is not configured on the server."}), 500

    data = request.get_json(silent=True) or {}
    history = data.get("history", [])
    personality = data.get("personality", BASE_SYSTEM_RULES)
    godot_mode = bool(data.get("godot_mode", False))

    system_prompt = BASE_SYSTEM_RULES + "\n\n" + str(personality)
    if godot_mode:
        system_prompt += "\n\n" + GODOT_SPECIALIST_ADDON

    messages = [{"role": "system", "content": system_prompt}]
    for item in history[-16:]:
        role = item.get("role")
        content = item.get("content")
        if role in ("user", "assistant") and isinstance(content, str) and content.strip():
            messages.append({"role": role, "content": content})

    def generate():
        try:
            with session.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": OPENROUTER_MODEL,
                    "messages": messages,
                    "stream": True,
                },
                stream=True,
                timeout=45,
            ) as response:
                if not response.ok:
                    yield f"data: {json.dumps({'error': f'OpenRouter API error ({response.status_code}).'})}\n\n"
                    return

                for raw_line in response.iter_lines(decode_unicode=True):
                    if not raw_line or not raw_line.startswith("data: "):
                        continue
                    chunk_str = raw_line[6:].strip()
                    if chunk_str == "[DONE]":
                        break
                    try:
                        chunk_json = json.loads(chunk_str)
                        delta = chunk_json["choices"][0].get("delta", {})
                        token = delta.get("content", "")
                        if token:
                            yield f"data: {json.dumps({'token': token})}\n\n"
                    except Exception:
                        continue

            yield "data: [DONE]\n\n"
        except Exception as error:
            yield f"data: {json.dumps({'error': f'Server error: {str(error)}'})}\n\n"

    return Response(stream_with_context(generate()), mimetype="text/event-stream")


@app.route("/tts", methods=["POST"])
def tts():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()
    if not text:
        return jsonify({"audio": None})
    return jsonify({"audio": fish_tts(text)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=True)
