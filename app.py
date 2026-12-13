
# python -m streamlit run app.py

import streamlit as st
from google import genai
from google.genai import types
from supabase import create_client
from datetime import datetime, timezone
from io import BytesIO
from PIL import Image
import uuid
import time
import logging

# =====================================
# PAGE CONFIG
# =====================================
st.set_page_config(
    page_title="Nur's AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

MODEL = "gemini-3.5-flash-lite"
MAX_HISTORY_MESSAGES = 12
MAX_IMAGE_SIDE = 1600
IMAGE_JPEG_QUALITY = 85
STORAGE_BUCKET = "chat-images"

# Smart Error Recovery settings
MAX_RETRIES = 3
RETRY_DELAYS = [2, 4]

logging.basicConfig(level=logging.INFO)

# =====================================
# SMART ERROR RECOVERY
# =====================================
def is_temporary_error(error):
    """Identify temporary network, SSL and server errors."""

    message = str(error).lower()

    status = (
        getattr(error, "status_code", None)
        or getattr(error, "code", None)
    )

    if status is not None:
        try:
            status = int(status)
            if 500 <= status <= 599:
                return True
        except (ValueError, TypeError):
            if str(status) == "526":
                return True

    temporary_keywords = [
        "526",
        "502",
        "503",
        "504",
        "500",
        "timeout",
        "timed out",
        "connection reset",
        "connection refused",
        "connection error",
        "network error",
        "temporarily unavailable",
        "temporary failure",
        "ssl",
        "certificate",
        "server disconnected",
        "remoteprotocolerror"
    ]

    return any(word in message for word in temporary_keywords)


def supabase_retry(operation, operation_name="Supabase request"):
    """Retry temporary Supabase failures up to three times."""

    for attempt in range(MAX_RETRIES):
        try:
            return operation()

        except Exception as error:
            if not is_temporary_error(error):
                raise

            if attempt == MAX_RETRIES - 1:
                logging.error(
                    "%s failed after %s attempts: %s",
                    operation_name,
                    MAX_RETRIES,
                    error
                )
                raise

            delay = RETRY_DELAYS[attempt]

            logging.warning(
                "%s failed. Retrying in %s seconds. Attempt %s/%s",
                operation_name,
                delay,
                attempt + 1,
                MAX_RETRIES
            )

            time.sleep(delay)

    raise RuntimeError("Supabase retry failed.")


def execute_supabase(query, operation_name="Database request"):
    return supabase_retry(
        lambda: query.execute(),
        operation_name
    )


def show_retry_button(label="Retry", key="retry_connection"):
    if st.button(
        f"🔄 {label}",
        key=key,
        use_container_width=True
    ):
        get_chats.clear()
        get_messages.clear()
        st.rerun()


# =====================================
# PURPLE-BLUE THEME
# =====================================
st.markdown("""
<style>

/* Main application background */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
.main {
    background: linear-gradient(
        135deg,
        #f7f8ff 0%,
        #eef0ff 55%,
        #f9f7ff 100%
    ) !important;
    color: #172044 !important;
}

/* Main content */
[data-testid="stMain"] .block-container {
    background: transparent !important;
}

/* Header */
header[data-testid="stHeader"] {
    background: transparent !important;
}

/* Sidebar */
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div {
    background: linear-gradient(
        180deg,
        #171b36 0%,
        #10152b 100%
    ) !important;
}

section[data-testid="stSidebar"] * {
    color: #f4f5ff !important;
}

/* Sidebar buttons */
section[data-testid="stSidebar"] .stButton > button {
    background: rgba(255,255,255,0.08) !important;
    color: #ffffff !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
}

section[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(110,105,255,0.35) !important;
    border-color: #9c8cff !important;
}

/* Hero section */
.hero {
    padding: 34px 36px;
    border-radius: 24px;
    background: linear-gradient(
        115deg,
        #ffffff 0%,
        #f1efff 55%,
        #e8edff 100%
    ) !important;
    border: 1px solid #e1e4ff !important;
    margin: 10px 0 22px 0;
    box-shadow: 0 12px 35px rgba(53, 66, 150, .08);
}

.hero h1 {
    color: #172044 !important;
    font-size: clamp(30px, 4vw, 48px);
    margin: 4px 0 8px 0;
}

.hero h1 span {
    background: linear-gradient(90deg, #4568f5, #9b4de8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero p {
    color: #64719c !important;
    font-size: 16px;
    margin-bottom: 0;
}

/* Feature cards */
.feature-card {
    background: rgba(255,255,255,.92) !important;
    border: 1px solid #e4e8ff !important;
    border-radius: 18px;
    padding: 19px;
    min-height: 145px;
    box-shadow: 0 8px 22px rgba(57, 75, 160, .05);
}

.feature-icon {
    font-size: 27px;
}

.feature-title {
    color: #18234b !important;
    font-weight: 750;
    margin-top: 8px;
}

.feature-desc {
    color: #7480a7 !important;
    font-size: 13px;
}

/* Main buttons */
.stButton > button,
.stFormSubmitButton > button {
    border-radius: 12px !important;
    border: 1px solid #d9ddff !important;
    background: linear-gradient(
        100deg,
        #5c67f2,
        #8050e8
    ) !important;
    color: #ffffff !important;
    font-weight: 650;
    min-height: 42px;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    border-color: #9c8cff !important;
    color: #ffffff !important;
    background: linear-gradient(
        100deg,
        #4858ed,
        #9148df
    ) !important;
}

/* Inputs */
.stTextInput input,
.stTextArea textarea {
    border-radius: 12px !important;
    background: #ffffff !important;
    color: #172044 !important;
}

/* Select boxes */
.stSelectbox div[data-baseweb="select"] > div {
    background: #ffffff !important;
    color: #172044 !important;
}

/* Chat messages */
div[data-testid="stChatMessage"] {
    background: rgba(255,255,255,.94) !important;
    border: 1px solid #e3e7ff !important;
    border-radius: 16px;
    padding: 14px;
}

/* File uploader */
div[data-testid="stFileUploader"] {
    background: rgba(255,255,255,.75) !important;
    border: 1px solid #e4e8ff !important;
    border-radius: 14px;
}

/* Form */
[data-testid="stForm"] {
    background: rgba(255,255,255,.55) !important;
    border: 1px solid #e4e8ff !important;
    border-radius: 16px;
    padding: 16px;
}

/* Divider */
hr {
    border-color: #e1e5fa !important;
}

/* Main text */
[data-testid="stMain"] p,
[data-testid="stMain"] label,
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: #172044;
}

.small-note {
    color: #7782a7 !important;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)


# =====================================
# SECRETS AND CONNECTIONS
# =====================================
try:
    GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
    SUPABASE_URL = st.secrets["SUPABASE_URL"]

    SUPABASE_KEY = (
        st.secrets.get("SUPABASE_SECRET_KEY")
        or st.secrets.get("SUPABASE_KEY")
    )

    if not SUPABASE_KEY:
        st.error("Supabase key is missing. Check Streamlit Secrets.")
        st.stop()

    supabase = create_client(
        SUPABASE_URL,
        SUPABASE_KEY
    )

    gemini_client = genai.Client(
        api_key=GEMINI_API_KEY
    )

except Exception:
    st.error(
        "Could not initialize the application. "
        "Please check your application settings and try again."
    )
    st.stop()


# =====================================
# GOOGLE LOGIN
# =====================================
if not st.user.is_logged_in:
    st.markdown("""
    <div class="hero">
        <h1>🤖 Welcome to <span>Nur's AI</span></h1>
        <p>
            Your personal AI assistant.
            Ask questions, explore ideas and understand images.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Welcome!")
    st.write(
        "Continue with your Google account "
        "to use Nur's AI Assistant."
    )

    if st.button("🔐 Login with Google", use_container_width=True):
        st.login("google")

    st.stop()


# =====================================
# USER INFORMATION
# =====================================
user_id = st.user.get("sub")
user_email = st.user.get("email", "User")

if not user_id:
    st.error("Google user ID was not found. Please log in again.")
    st.stop()


# =====================================
# SESSION STATE
# =====================================
if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = None


# =====================================
# DATABASE HELPERS
# =====================================
@st.cache_data(ttl=20, show_spinner=False)
def get_chats(current_user_id):
    result = supabase_retry(
        lambda: (
            supabase.table("chats")
            .select("id, title, updated_at")
            .eq("user_id", current_user_id)
            .order("updated_at", desc=True)
            .limit(50)
            .execute()
        ),
        "Load chat history"
    )

    return result.data or []


@st.cache_data(ttl=15, show_spinner=False)
def get_messages(current_user_id, chat_id):
    result = supabase_retry(
        lambda: (
            supabase.table("chat_messages")
            .select("id, role, content, image_path, created_at")
            .eq("user_id", current_user_id)
            .eq("chat_id", chat_id)
            .order("created_at")
            .execute()
        ),
        "Load chat messages"
    )

    return result.data or []


def create_new_chat(title="New Chat"):
    now = datetime.now(timezone.utc).isoformat()

    result = supabase_retry(
        lambda: (
            supabase.table("chats")
            .insert({
                "user_id": user_id,
                "title": title[:80] or "New Chat",
                "created_at": now,
                "updated_at": now
            })
            .execute()
        ),
        "Create new chat"
    )

    get_chats.clear()

    return result.data[0]["id"] if result.data else None


def save_message(chat_id, role, content, image_path=None):
    row = {
        "user_id": user_id,
        "chat_id": chat_id,
        "role": role,
        "content": content,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    if image_path:
        row["image_path"] = image_path

    supabase_retry(
        lambda: (
            supabase.table("chat_messages")
            .insert(row)
            .execute()
        ),
        "Save chat message"
    )

    get_messages.clear()


def update_chat_time(chat_id):
    supabase_retry(
        lambda: (
            supabase.table("chats")
            .update({
                "updated_at": datetime.now(timezone.utc).isoformat()
            })
            .eq("id", chat_id)
            .eq("user_id", user_id)
            .execute()
        ),
        "Update chat time"
    )

    get_chats.clear()


# =====================================
# IMAGE HELPERS - PRIVATE STORAGE
# =====================================
def prepare_image(uploaded_image):
    uploaded_image.seek(0)

    image = Image.open(uploaded_image)
    image.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE))

    if image.mode != "RGB":
        image = image.convert("RGB")

    output = BytesIO()

    image.save(
        output,
        format="JPEG",
        quality=IMAGE_JPEG_QUALITY,
        optimize=True
    )

    return output.getvalue()


def upload_chat_image(chat_id, image_bytes):
    image_path = (
        f"{user_id}/{chat_id}/{uuid.uuid4().hex}.jpg"
    )

    supabase_retry(
        lambda: supabase.storage.from_(
            STORAGE_BUCKET
        ).upload(
            image_path,
            image_bytes,
            file_options={
                "content-type": "image/jpeg",
                "upsert": "false"
            }
        ),
        "Upload image"
    )

    return image_path


def get_chat_image_url(image_path):
    result = supabase_retry(
        lambda: supabase.storage.from_(
            STORAGE_BUCKET
        ).create_signed_url(image_path, 3600),
        "Load image"
    )

    return (
        result.get("signedURL")
        or result.get("signedUrl")
    )


# =====================================
# GEMINI PROCESSING
# =====================================
def process_request(prompt, image_file=None):
    prompt = (prompt or "").strip()

    if not prompt and image_file is not None:
        prompt = "Please describe or analyze this image."

    if not prompt:
        st.warning("Please enter a message or upload an image.")
        return

    try:
        chat_id = st.session_state.current_chat_id

        if not chat_id:
            chat_id = create_new_chat(prompt[:45])
            st.session_state.current_chat_id = chat_id

        if not chat_id:
            st.error("Could not create a new chat.")
            return

        previous_messages = get_messages(user_id, chat_id)
        contents = []

        for msg in previous_messages[-MAX_HISTORY_MESSAGES:]:
            role = (
                "model"
                if msg["role"] == "assistant"
                else "user"
            )

            contents.append({
                "role": role,
                "parts": [{
                    "text": msg.get("content") or ""
                }]
            })

        current_parts = [
            types.Part.from_text(text=prompt)
        ]

        image_path = None
        image_bytes = None

        if image_file is not None:
            image_bytes = prepare_image(image_file)

            current_parts.append(
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type="image/jpeg"
                )
            )

            image_path = upload_chat_image(
                chat_id,
                image_bytes
            )

        save_message(
            chat_id,
            "user",
            prompt,
            image_path=image_path
        )

        contents.append({
            "role": "user",
            "parts": current_parts
        })

        update_chat_time(chat_id)

        with st.chat_message("user", avatar="👤"):
            st.markdown(prompt)

            if image_bytes is not None:
                st.image(image_bytes, width=280)

        with st.chat_message("assistant", avatar="🤖"):
            stream = gemini_client.models.generate_content_stream(
                model=MODEL,
                contents=contents
            )

            def text_chunks():
                for chunk in stream:
                    if getattr(chunk, "text", None):
                        yield chunk.text

            answer = st.write_stream(text_chunks())

        if answer:
            save_message(
                chat_id,
                "assistant",
                answer
            )
            update_chat_time(chat_id)

    except Exception as error:
        logging.exception("Request processing failed")

        st.error(
            "We couldn't complete your request. "
            "Please check your connection and try again. "
            "Your previously saved chat history has not been intentionally deleted."
        )

        show_retry_button(
            "Reload and Try Again",
            key="retry_request"
        )


# =====================================
# SIDEBAR
# =====================================
with st.sidebar:
    st.markdown("## 🤖 Nur's AI Assistant")
    st.caption("Your personal AI companion")
    st.divider()

    st.markdown(f"👤 **{user_email}**")

    if st.button("＋ New Chat", use_container_width=True):
        st.session_state.current_chat_id = None
        st.rerun()

    st.divider()
    st.markdown("### 💬 Chat History")

    try:
        chat_list = get_chats(user_id)

        if not chat_list:
            st.caption("No chats yet.")

        for chat in chat_list:
            title = chat.get("title") or "New Chat"
            chat_id = chat["id"]

            if st.button(
                f"💬 {title[:28]}",
                key=f"open_chat_{chat_id}",
                use_container_width=True
            ):
                st.session_state.current_chat_id = chat_id
                st.rerun()

            if st.session_state.current_chat_id == chat_id:
                if st.button(
                    "🗑️ Delete this chat",
                    key=f"delete_chat_{chat_id}"
                ):
                    try:
                        files = supabase_retry(
                            lambda: supabase.storage.from_(
                                STORAGE_BUCKET
                            ).list(f"{user_id}/{chat_id}"),
                            "List chat images"
                        )

                        if files:
                            paths = [
                                f"{user_id}/{chat_id}/{file['name']}"
                                for file in files
                                if file.get("name")
                            ]

                            if paths:
                                supabase_retry(
                                    lambda: supabase.storage.from_(
                                        STORAGE_BUCKET
                                    ).remove(paths),
                                    "Delete chat images"
                                )

                    except Exception as storage_error:
                        st.warning(
                            "Some stored images could not be removed."
                        )
                        logging.warning(
                            "Storage deletion error: %s",
                            storage_error
                        )

                    supabase_retry(
                        lambda: (
                            supabase.table("chat_messages")
                            .delete()
                            .eq("user_id", user_id)
                            .eq("chat_id", chat_id)
                            .execute()
                        ),
                        "Delete chat messages"
                    )

                    supabase_retry(
                        lambda: (
                            supabase.table("chats")
                            .delete()
                            .eq("user_id", user_id)
                            .eq("id", chat_id)
                            .execute()
                        ),
                        "Delete chat"
                    )

                    get_chats.clear()
                    get_messages.clear()
                    st.session_state.current_chat_id = None
                    st.rerun()

    except Exception as error:
        logging.exception("Chat history loading failed")

        st.warning(
            "Unable to load chat history right now. "
            "Please check your connection and try again."
        )

        show_retry_button(
            "Retry Loading History",
            key="retry_sidebar_history"
        )

    st.divider()

    if st.button("🚪 Logout", use_container_width=True):
        st.logout()


# =====================================
# MAIN FRONT PAGE
# =====================================
st.markdown("""
<div class="hero">
    <h1>Welcome to <span>Nur's AI</span> 🤖</h1>
    <p>
        Ask questions, get answers, upload images
        and explore your ideas — all in one place.
    </p>
</div>
""", unsafe_allow_html=True)


# =====================================
# FEATURE CARDS
# =====================================
if st.session_state.current_chat_id is None:
    col1, col2, col3, col4 = st.columns(4)

    cards = [
        (col1, "💬", "Smart Chat", "Get intelligent answers."),
        (col2, "🖼️", "Image Analysis", "Upload an image and ask about it."),
        (col3, "💡", "Creative Ideas", "Explore new ideas with AI."),
        (col4, "📚", "Productivity", "Plan, write and learn.")
    ]

    for col, icon, title, description in cards:
        with col:
            st.markdown(
                f'<div class="feature-card">'
                f'<div class="feature-icon">{icon}</div>'
                f'<div class="feature-title">{title}</div>'
                f'<div class="feature-desc">{description}</div>'
                f'</div>',
                unsafe_allow_html=True
            )

    st.markdown("### Recent Chats")

    try:
        recent_chats = get_chats(user_id)[:4]

        if recent_chats:
            for chat in recent_chats:
                if st.button(
                    f"💬 {chat.get('title') or 'New Chat'}",
                    key=f"recent_{chat['id']}",
                    use_container_width=True
                ):
                    st.session_state.current_chat_id = chat["id"]
                    st.rerun()
        else:
            st.caption("Your conversations will appear here.")

    except Exception:
        st.warning(
            "Recent chats are temporarily unavailable. "
            "Your saved conversations have not been intentionally deleted."
        )

        show_retry_button(
            "Retry Loading Recent Chats",
            key="retry_recent_chats"
        )


# =====================================
# CURRENT CONVERSATION
# =====================================
chat_id = st.session_state.current_chat_id

if chat_id:
    st.markdown("### ✨ Your Conversation")

    try:
        messages = get_messages(user_id, chat_id)

        for msg in messages:
            role = msg.get("role", "user")
            avatar = "🤖" if role == "assistant" else "👤"

            with st.chat_message(role, avatar=avatar):
                st.markdown(msg.get("content") or "")

                image_path = msg.get("image_path")

                if image_path:
                    try:
                        image_url = get_chat_image_url(image_path)

                        if image_url:
                            st.image(image_url, width=320)

                    except Exception as image_error:
                        logging.warning(
                            "Image display failed: %s",
                            image_error
                        )
                        st.caption(
                            "Image could not be displayed right now."
                        )

    except Exception:
        st.error(
            "Could not load this conversation right now. "
            "Please check your connection and try again."
        )

        show_retry_button(
            "Retry Loading Conversation",
            key="retry_current_conversation"
        )


# =====================================
# MESSAGE COMPOSER
# =====================================
st.divider()
st.markdown("### ✉️ Send a message")

with st.form("message_form", clear_on_submit=True):
    prompt_col, image_col = st.columns([4, 2])

    with prompt_col:
        prompt = st.text_input(
            "Message",
            placeholder="Message Nur's AI..."
        )

    with image_col:
        uploaded_image = st.file_uploader(
            "Upload image (optional)",
            type=["png", "jpg", "jpeg", "webp"]
        )

    send = st.form_submit_button(
        "➤ Send",
        use_container_width=True
    )

if send:
    if prompt.strip() or uploaded_image is not None:
        process_request(
            prompt,
            image_file=uploaded_image
        )
        st.rerun()
    else:
        st.warning("Please enter a message or upload an image.")
