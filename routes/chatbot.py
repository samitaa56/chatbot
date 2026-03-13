# ========== IMPORTS ==========
import re, random, json
from threading import Thread
from flask import Blueprint, request, jsonify, render_template
from models.biobert import BioBERT
from models.clinicalbert import ClinicalBERT
from models.drugbank import DrugBank
from models.medquad import MedQuAD
from models.t5_summarizer import T5Simplifier
from models.openAI import OpenAIAssistant
from models.bart_classifier import BARTClassifier

# ========== LOAD ALL MODELS ==========
t5_simplifier = T5Simplifier()
medquad = MedQuAD()
biobert = BioBERT()
clinicalbert = ClinicalBERT()
drugbank = DrugBank(simplifier=t5_simplifier)
bart_classifier = BARTClassifier()
openai_assistant = OpenAIAssistant()

# ========== BLUEPRINT ==========
chatbot_bp = Blueprint("chatbot", __name__, template_folder="templates")

# ========== LOAD PROMPTS & MENTAL HEALTH DATA ==========
with open("data/mental_health.json", "r", encoding="utf-8") as file:
    mental_health_data = json.load(file)

with open("data/prompt_responses.json", "r", encoding="utf-8") as f:
    prompt_responses = json.load(f)

# ========== HELPERS ==========
def extract_drug_name(text):
    patterns = [
        r"what is (.+)",
        r"tell me about (.+)",
        r"purpose of (.+)",
        r"use of (.+)",
        r"side effects of (.+)",
        r"dosage for (.+)",
        r"how to take (.+)",
        r"(.*)"
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return text.split()[-1]

def check_mental_health_query(user_message):
    user_message = user_message.lower()
    for entry in mental_health_data:
        if any(keyword in user_message for keyword in entry["keywords"]):
            return entry["response"]
    return None

def check_static_prompts(user_message):
    user_message = user_message.lower().strip()
    for item in prompt_responses:
        if user_message == item["prompt"]:
            return item["response"]
    return None

def is_follow_up_like(msg):
    msg = msg.lower().strip()
    word_count = len(msg.split())
    vague_starters = ["yes","no","maybe","i have","me too","same","what about","how about","and","not really","a bit","a lot"]
    if word_count <= 4:
        return any(msg.startswith(w) or msg == w for w in vague_starters)
    return False

def is_new_medical_topic(msg):
    msg = msg.strip().lower()
    keywords = ["what is","how to","i have","i feel","why","tell me about","symptoms","side effects","cause","can","should","pain","fever","headache"]
    return any(msg.startswith(k) for k in keywords) or len(msg.split()) > 4

def format_empathetic_response(raw):
    if not raw or len(raw.strip()) < 10:
        return raw
    intro_phrases = [
        "Here's what I found for you:",
        "You're not alone — this is quite common.",
        "Let me help explain this for you:",
        "This might help you understand things better:",
        "Take a moment — here's a simplified explanation:"
    ]
    closing_phrases = [
        "Would you like to know more about symptoms, treatment, or causes?",
        "Feel free to ask if you want a simpler version.",
        "Let me know if you'd like related advice.",
        "I'm here to support you — just ask anything else.",
        "You're doing great. Ask anything you're unsure about."
    ]
    intro = random.choice(intro_phrases)
    closing = random.choice(closing_phrases)
    return f"{intro}\n\n{raw.strip()}\n\n{closing}"

def generate_dynamic_follow_up(user_message, bot_response=None):
    prompt = f"""You are a medical assistant chatbot. Based on the user's message and your previous answer, generate a single, relevant follow-up question to continue the conversation. 
    User's message: "{user_message}"
    Your previous answer: "{bot_response if bot_response else ''}"
    Follow-up question:"""
    try:
        response = openai_assistant.get_safe_response(prompt)
        return response.strip().split('\n')[0]
    except:
        return "Would you like to know more about symptoms, treatment, or causes?"

# ========== CHAT ROUTE ==========
@chatbot_bp.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "").strip()
    is_prompt = request.json.get("is_prompt", False)

    try:
        # Static prompt check
        if is_prompt:
            static_response = check_static_prompts(user_message)
            if static_response:
                return jsonify({"response": static_response, "follow_up": None})

        is_follow_up = is_follow_up_like(user_message)

        combined_message = user_message

        response = None

        # DrugBank
        drug_name = extract_drug_name(combined_message)
        response = drugbank.get_drug_details(drug_name)

        # MedQuAD fallback
        if not response:
            response = medquad.search_medquad(combined_message)

        # Mental health
        if not response:
            response = check_mental_health_query(combined_message)

        # ClinicalBERT / BioBERT fallback
        if not response:
            response = clinicalbert.analyze_symptoms(combined_message)
        if not response:
            response = biobert.answer_question(combined_message)

        # OpenAI final fallback
        if not response:
            response = openai_assistant.get_safe_response(combined_message)
            response = format_empathetic_response(response)

        follow_up = generate_dynamic_follow_up(combined_message, response)

        return jsonify({
            "response": response,
            "follow_up": follow_up
        })

    except Exception as e:
        print(f"Error in chat route: {str(e)}")
        return jsonify({
            "response": "Sorry, something went wrong. Please try again later.",
            "follow_up": None
        })

# ========== CHATBOT PAGE ==========
@chatbot_bp.route("/chatbot")
def chatbot_page():
    return render_template("chatbot.html")