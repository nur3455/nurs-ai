# Nur's AI Assistant 🤖

An AI-powered personal assistant built with **Python, Streamlit, Google Gemini, and Supabase**. Chat with AI, upload images, and access your saved conversations through a clean and user-friendly interface.

🌐 **Live Demo:** [Nur's AI Assistant](https://ft27bwpy74tzpzr8hqmkr5.streamlit.app/)

---

## ✨ Features

- 🤖 **AI Chat:** Get intelligent responses powered by Google Gemini.
- 🔐 **Google Authentication:** Sign in securely using your Google account.
- 💬 **Chat History:** Save and access previous conversations.
- 🖼️ **Image Upload:** Upload images and ask AI questions about them.
- ☁️ **Cloud Storage:** Store uploaded images using Supabase Storage.
- 👤 **Private User Data:** Keep chats and messages associated with individual users.
- ⚡ **Streaming Responses:** Receive AI responses progressively.
- 🎨 **Modern Interface:** Clean design with a purple-blue theme and light mode.
- 📱 **Responsive Experience:** Use the assistant from desktop or mobile browsers.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Web application interface |
| Google Gemini | AI-powered responses |
| Supabase | Database and image storage |
| Google OAuth | User authentication |
| Pillow | Image processing |

---

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/nur3455/nurs-ai.git
```

### 2. Open the Project Folder

```bash
cd nurs-ai
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Secrets

Create a file named `.streamlit/secrets.toml` and add your own credentials:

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

**Important:** Never upload your `secrets.toml` file or API keys to GitHub.

### 5. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

---

## 🗄️ Supabase Configuration

This project uses Supabase for storing chat data and uploaded images.

Required database tables:

### `chats`

- `id`
- `user_id`
- `title`
- `created_at`
- `updated_at`

### `chat_messages`

- `id`
- `user_id`
- `chat_id`
- `role`
- `content`
- `image_path`
- `created_at`

Create a private Supabase Storage bucket named:

```text
chat-images
```

Make sure your Supabase credentials and storage permissions are configured correctly.

---

## 🔑 Required API Services

You need these services to run the application:

- **Google AI Studio:** For a Gemini API key.
- **Supabase:** For database and image storage.
- **Google Cloud Console:** For Google OAuth authentication.

---

## 📂 Project Structure

```text
nurs-ai/
│
├── app.py
├── requirements.txt
├── README.md
│
└── .streamlit/
    ├── config.toml
    └── secrets.toml
```

*Note: `secrets.toml` should remain private and must not be committed to GitHub.*

---

## 🔒 Security

- Keep API keys and credentials private.
- Use server-side secrets for sensitive configuration.
- Apply proper user-level database access controls.
- Keep uploaded images in a private storage bucket.
- Never expose Supabase secret keys in frontend code.

---

## 👨‍💻 Developer

**Nur's AI Assistant**

Built with Python, Streamlit, Google Gemini, and Supabase.

---

## 📜 License

This project is currently available for personal and educational use. Add a formal open-source license if you decide to distribute it under specific license terms.

---

⭐ If you like this project, consider giving the repository a star!
