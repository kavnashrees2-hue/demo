# =============================================================================
# Rural AI Chat Assistant — app.py
# =============================================================================
# Main Streamlit application entry point.
#
# Overall file structure (sections are added incrementally across tasks):
#
#   1. Imports
#   2. Page configuration
#   3. Session state initialisation  (task 2)
#   4. LABELS translation dictionary (task 2)
#   5. Custom CSS injection          (task 3)
#   6. Language toggle (sidebar)     (task 4)
#   7. Chat history rendering        (task 5)
#   8. Quick suggestion buttons      (task 6)
#   9. Text input / pending_input    (task 7)
#  10. API integration helper        (task 8)
#  11. Typing indicator + response   (task 9 & 10)
#  12. Voice input component         (task 12)
#
# Launch with:  streamlit run app.py
# =============================================================================

import streamlit as st                  # Streamlit framework — provides all UI primitives
import streamlit.components.v1 as components  # Used to inject custom HTML/JS components
import requests                          # HTTP client used to call the /chat backend API

# -----------------------------------------------------------------------------
# API integration helper (task 8.1)
# Sends the user's message to the local /chat backend and returns the AI reply.
# Returns None on any network or parsing failure so the caller can show an error.
# Requirements: 4.1, 4.4, 6.1, 6.2, 6.3, 12.3
# -----------------------------------------------------------------------------
def get_ai_response(message: str, language: str) -> str | None:
    """Send a message to the /chat endpoint and return the AI response string.

    Args:
        message:  The user's input text.
        language: The currently selected UI language ("English" or "Hindi").

    Returns:
        The AI response string on success, or None if any error occurs.
    """
    try:
        # POST the message and language to the local backend API with a 10-second
        # timeout so the UI never hangs indefinitely if the server is slow/down.
        resp = requests.post(
            "http://localhost:8000/chat",
            json={"message": message, "language": language},
            timeout=10,
        )

        # Raise an HTTPError for 4xx/5xx status codes so they are caught below.
        resp.raise_for_status()

        # Extract and return the "response" field from the JSON payload.
        return resp.json()["response"]

    except (requests.RequestException, KeyError):
        # requests.RequestException covers connection errors, timeouts, and HTTP
        # errors raised by raise_for_status().
        # KeyError covers a malformed response body that lacks the "response" key.
        # In both cases return None; the caller is responsible for showing an error.
        return None


# -----------------------------------------------------------------------------
# Page configuration — must be the first Streamlit call in the script
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Rural AI Assistant",
    page_icon="🌾",
    layout="centered",
)

# -----------------------------------------------------------------------------
# App title — displayed at the top of the main content area
# -----------------------------------------------------------------------------
st.title("🌾 Rural AI Assistant")

# -----------------------------------------------------------------------------
# Session state initialisation (task 2.1)
# Guard-initialise each key so it is set only on the very first run;
# subsequent reruns leave existing values untouched.
# Requirements: 12.2, 9.4
# -----------------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []          # chat history: list of {"role", "content"}

if "language" not in st.session_state:
    st.session_state.language = "English"   # default UI language

if "pending_input" not in st.session_state:
    st.session_state.pending_input = ""     # text queued by suggestion buttons / voice

# -----------------------------------------------------------------------------
# LABELS translation dictionary (task 2.2)
# All static UI strings are stored here, keyed by language name.
# Add a new language by inserting another top-level key with the same fields.
# Requirements: 9.2, 9.3, 10.1
# -----------------------------------------------------------------------------
LABELS = {
    "English": {
        "title":       "🌾 Rural AI Assistant",
        "placeholder": "Type your question here...",
        "send":        "Send",
        "suggestions": ["Farming Help", "Government Schemes", "Health Advice", "Jobs"],
        "typing":      "AI is typing...",
        "error":       "Server not responding. Please try again.",
    },
    "Hindi": {
        "title":       "🌾 ग्रामीण AI सहायक",
        "placeholder": "अपना प्रश्न यहाँ लिखें...",
        "send":        "भेजें",
        "suggestions": ["खेती सहायता", "सरकारी योजनाएं", "स्वास्थ्य सलाह", "नौकरियां"],
        "typing":      "AI टाइप कर रहा है...",
        "error":       "सर्वर प्रतिक्रिया नहीं दे रहा। कृपया पुनः प्रयास करें।",
    },
}

# -----------------------------------------------------------------------------
# Custom CSS injection (task 3)
# Applies visual styling for the app background, chat container width,
# chat bubble appearance, and pill-shaped touch-friendly suggestion buttons.
# Injected via unsafe_allow_html so Streamlit renders it as a <style> block.
# Requirements: 1.6, 1.7, 2.1, 2.2, 13.4
# -----------------------------------------------------------------------------
st.markdown(
    """
    <style>
    /* General font and background */
    .stApp {
        background-color: #f5f5f0;
        font-size: 16px;
        font-family: 'Segoe UI', sans-serif;
    }

    /* Chat container max width for mobile */
    .main .block-container {
        max-width: 720px;
        padding: 1rem;
    }

    /* Chat bubble — rounded corners and subtle shadow */
    [data-testid="stChatMessageContent"] {
        border-radius: 18px;
        padding: 10px 14px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }

    /* Suggestion buttons — pill shape with large touch targets
       Touch target compliance (Requirements 13.1, 13.2, 13.3, 13.4):
       min-height: 44px and min-width: 44px meet the WCAG 2.5.5 / Apple HIG
       44×44pt minimum. The voice mic button uses 48×48px (exceeds minimum).
       Confirmed compliant. */
    .stButton > button {
        min-height: 44px;
        min-width: 44px;
        border-radius: 22px;
        font-size: 14px;
        background-color: #e8f5e9;
        border: 1px solid #a5d6a7;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Language toggle (task 4)
# Sidebar radio widget lets the user switch between English and Hindi.
# The selected value is stored in session state so it persists across reruns.
# `lang` is a shorthand used throughout the rest of the script for label lookups.
# Requirements: 9.1, 9.2, 9.3, 9.4
# -----------------------------------------------------------------------------
st.session_state.language = st.sidebar.radio(
    "Language / भाषा",
    options=["English", "Hindi"],
    index=["English", "Hindi"].index(st.session_state.language),
)
lang = st.session_state.language  # shorthand used throughout the rest of the script

# -----------------------------------------------------------------------------
# Chat history rendering (task 5.1)
# Loop through all messages stored in session state and render each one as a
# chat bubble using Streamlit's native st.chat_message context manager.
# - "user" messages appear right-aligned with a user avatar
# - "assistant" messages appear left-aligned with a bot avatar
# st.markdown renders the content so basic formatting is supported.
# Requirements: 1.4, 1.5, 3.1, 7.1, 7.3
# -----------------------------------------------------------------------------
if st.session_state.messages:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
else:
    # Empty-state guidance for first-time users (requirement 2.3)
    # Shown only when there are no messages yet so it disappears once the
    # conversation starts, keeping the UI clean.
    st.caption(
        "👋 Welcome! Ask a question below or tap one of the suggestion buttons to get started."
        if lang == "English"
        else "👋 स्वागत है! नीचे प्रश्न पूछें या शुरू करने के लिए सुझाव बटन दबाएं।"
    )

# -----------------------------------------------------------------------------
# Voice input component (task 12.1 & 12.2)
# Injects a mic button via st.components.v1.html() that uses the browser's
# Web Speech API. If SpeechRecognition is unavailable the button is hidden.
# On a successful recognition result the transcript is passed back to Streamlit
# by redirecting to the same URL with ?voice_input=<transcript> appended.
# Streamlit then reads the query param, stores it in pending_input, clears the
# param, and reruns so the transcript flows through the normal input pipeline.
# Requirements: 8.1, 8.2, 8.3, 8.4
# -----------------------------------------------------------------------------
components.html(
    """
    <div id="voice-container" style="margin-bottom: 8px;">
        <button id="mic-btn"
                title="Speak your question"
                style="
                    display: none;
                    background-color: #e8f5e9;
                    border: 1px solid #a5d6a7;
                    border-radius: 50%;
                    width: 48px;
                    height: 48px;
                    font-size: 22px;
                    cursor: pointer;
                    line-height: 1;
                ">🎤</button>
        <span id="voice-status" style="margin-left: 8px; font-size: 13px; color: #555;"></span>
    </div>

    <script>
    (function () {
        var SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

        // Hide the mic button entirely if the browser does not support the API
        if (!SpeechRecognition) {
            return;  // button stays display:none
        }

        var btn    = document.getElementById('mic-btn');
        var status = document.getElementById('voice-status');

        // Show the button now that we know the API is available
        btn.style.display = 'inline-block';

        var recognition = new SpeechRecognition();
        recognition.continuous    = false;
        recognition.interimResults = false;
        recognition.maxAlternatives = 1;

        btn.addEventListener('click', function () {
            status.textContent = '🔴 Listening…';
            btn.disabled = true;
            recognition.start();
        });

        recognition.onresult = function (event) {
            var transcript = event.results[0][0].transcript;
            status.textContent = '✅ Got: ' + transcript;

            // Pass the transcript back to Streamlit by navigating to the same
            // page with ?voice_input=<encoded transcript> in the query string.
            // Streamlit will pick this up on the next rerun via st.query_params.
            var url = window.location.href.split('?')[0];
            window.location.href = url + '?voice_input=' + encodeURIComponent(transcript);
        };

        recognition.onerror = function (event) {
            status.textContent = '⚠️ Error: ' + event.error;
            btn.disabled = false;
        };

        recognition.onend = function () {
            btn.disabled = false;
        };
    })();
    </script>
    """,
    height=60,
)

# Task 12.2 — Read voice transcript from query params
# If the page was loaded with ?voice_input=..., capture the value into
# pending_input so it is processed by the normal input pipeline below,
# then clear the param and rerun to remove it from the URL.
# Requirements: 8.2, 8.3
_voice_transcript = st.query_params.get("voice_input", "")
if _voice_transcript:
    st.session_state.pending_input = _voice_transcript
    st.query_params.clear()
    st.rerun()

# -----------------------------------------------------------------------------
# Quick suggestion buttons (task 6)
# Renders four pill-shaped buttons in a single row using st.columns(4).
# Each button label is pulled from the LABELS dictionary for the active language,
# so the buttons automatically switch between English and Hindi.
# When a button is clicked:
#   - The label is stored in st.session_state.pending_input so the next section
#     (task 7) can treat it exactly like manually typed text.
#   - st.rerun() triggers an immediate rerun so the input is processed without
#     the user having to press anything else.
# Requirements: 10.1, 10.2, 10.3
# -----------------------------------------------------------------------------
cols = st.columns(4)
for i, label in enumerate(LABELS[lang]["suggestions"]):
    if cols[i].button(label, use_container_width=True):
        st.session_state.pending_input = label
        st.rerun()

# -----------------------------------------------------------------------------
# Text input and pending_input handling (task 7)
# st.chat_input renders a fixed-bottom input bar that handles Enter-to-send
# natively and clears itself after each submission.
# pending_input (set by suggestion buttons or voice) takes priority over
# manually typed text so that button/voice flows feel seamless.
# Requirements: 3.1, 3.2, 3.3, 10.3
# -----------------------------------------------------------------------------

# Text input — st.chat_input handles Enter-to-send and self-clears after submission
chat_input_value = st.chat_input(LABELS[lang]["placeholder"])

# Resolve user_input: pending_input (from suggestion/voice) takes priority
if st.session_state.pending_input:
    user_input = st.session_state.pending_input
    st.session_state.pending_input = ""  # clear after consuming
else:
    user_input = chat_input_value

# Only proceed if there is actual input to process
if user_input:
    # Append user message to session state immediately so it appears in the chat
    st.session_state.messages.append({"role": "user", "content": user_input})

    # Show typing indicator while waiting for the API response
    with st.spinner(LABELS[lang]["typing"]):
        response = get_ai_response(user_input, lang)

    if response is None:
        # API call failed — show error banner; do NOT append to messages
        st.error(LABELS[lang]["error"])
    else:
        # Successful response — append to messages and rerun to render the new bubble
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.rerun()
