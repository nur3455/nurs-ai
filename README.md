# 🤖 Nur's AI Assistant

An AI-powered personal assistant built with Python, Streamlit, Google Gemini, and Supabase.

Chat with AI, upload images, and access your saved conversations through a modern and user-friendly interface.

<p align="center">
  <a href="https://ft27bwpy74tzpzr8hqmkr5.streamlit.app/">
    <strong>🚀 Try Nur's AI Assistant</strong>
  </a>
</p>

---

## 📸 Screenshots

### 🏠 Home Screen

![Nur's AI Assistant - Home Screen](screenshots/home-screen.png)

### 💬 AI Chat Interface

![Nur's AI Assistant - Chat Interface](screenshots/chat-interface.png)

---

## ✨ Features

- 🤖 **AI-Powered Chat** – Intelligent responses using Google Gemini.
- 🔐 **Google Login** – Secure authentication with Google.
- 💬 **Chat History** – Save and access previous conversations.
- 🖼️ **Image Upload** – Upload images and ask AI questions about them.
- ☁️ **Cloud Storage** – Store images using Supabase Storage.
- 👤 **User-Based Data** – Keep conversations associated with individual users.
- ⚡ **Streaming Responses** – Receive AI responses progressively.
- 🎨 **Modern UI** – Clean purple-blue design with light mode.
- 📱 **Responsive Design** – Accessible from mobile and desktop browsers.

---

## 🛠️ Built With

| Technology | Purpose |
|---|---|
| Python | Programming Language |
| Streamlit | Web Application Framework |
| Google Gemini | AI Model |
| Supabase | Database & Storage |
| Google OAuth | Authentication |
| Pillow | Image Processing |

---

## 🚀 Live Demo

Try the application here:

👉 https://ft27bwpy74tzpzr8hqmkr5.streamlit.app/

---

## 💻 Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/nur3455/nurs-ai.git
```

### 2. Navigate to the Project

```bash
cd nurs-ai
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Secrets

Create `.streamlit/secrets.toml` and add your credentials:

```toml
SUPABASE_SECRET_KEY = "YOUR_SUPABASE_SECRET_KEY"
SUPABASE_URL = "YOUR_SUPABASE_URL"
SUPABASE_KEY = "YOUR_SUPABASE_KEY"
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"

[auth]
redirect_uri = "YOUR_REDIRECT_URI"
cookie_secret = "YOUR_RANDOM_COOKIE_SECRET"

[auth.google]
client_id = "YOUR_GOOGLE_CLIENT_ID"
client_secret = "YOUR_GOOGLE_CLIENT_SECRET"
server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"
```

⚠️ Never share or upload your API keys and secrets to GitHub.

### 5. Run the Application

```bash
streamlit run app.py
```

---

## 🗄️ Supabase Database

The application uses Supabase to store chat information and uploaded images.

### Required Tables

**chats**
- `id`
- `user_id`
- `title`
- `created_at`
- `updated_at`

**chat_messages**
- `id`
- `user_id`
- `chat_id`
- `role`
- `content`
- `image_path`
- `created_at`

### Storage

Create a private Supabase Storage bucket named:

```text
chat-images
```

---

## 📂 Project Structure

```text
nurs-ai/
│
├── app.py
├── requirements.txt
├── README.md
│
└── screenshots/
    ├── home-screen.png
    └── chat-interface.png
```

The `.streamlit/secrets.toml` file should remain private and must not be uploaded to GitHub.

---

## 🔐 Security

- Keep API keys and credentials private.
- Use server-side secrets.
- Apply appropriate database access controls.
- Store uploaded images in a private bucket.
- Never expose secret keys in frontend code.

---

## 👨‍💻 Developer

**Nur's AI Assistant**

Built with ❤️ using Python, Streamlit, Google Gemini, and Supabase.

---

## 📜 License

No open-source license has been specified yet. All rights are reserved by the project owner unless a license is added.

---

⭐ If you like this project, consider giving the repository a star!
