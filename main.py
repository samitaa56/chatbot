# ===== SYSTEM IMPORTS =====
import os, logging, warnings
from dotenv import load_dotenv

# ===== Load environment variables from .env =====
load_dotenv()

# ===== FLASK CORE =====
from flask import Flask, render_template, request, jsonify

# ===== CHATBOT BLUEPRINT =====
from routes.chatbot import chatbot_bp  # Your chatbot logic

# ===== TRANSFORMER WARNING CONFIG =====
from transformers import logging as transformers_logging

warnings.filterwarnings("ignore", category=UserWarning)
transformers_logging.set_verbosity_error()
logging.getLogger("transformers").setLevel(logging.ERROR)

# ===== FLASK APP SETUP =====
app = Flask(__name__, template_folder="templates")
app.secret_key = os.getenv("SECRET_KEY", "fallback_secret_key")

# Ensure OpenAI key exists
app.config["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")
if not os.getenv("OPENAI_API_KEY"):
    raise RuntimeError("OPENAI_API_KEY missing in .env!")

# ===== REGISTER ONLY CHATBOT =====
app.register_blueprint(chatbot_bp)

# ===== ROUTE: Home Page redirects directly to chatbot =====
@app.route("/")
def home():
    return render_template("chatbot.html")  # Make sure this template exists

# ===== ROUTE: 404 Error Page =====
@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404

# ===== START SERVER =====
if __name__ == "__main__":
    print("Starting Flask chatbot server...")
    app.run(debug=True, use_reloader=False)