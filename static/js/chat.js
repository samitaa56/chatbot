// ===== Select DOM Elements =====
const chatBody = document.getElementById("chat-body");
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const typingIndicator = document.getElementById("typing-indicator");

// ===== Send message to backend =====
async function sendMessage(message, isPrompt=false) {
    if (!message || message.trim() === "") return;

    // Show user message in chat
    addMessage("user", message);
    userInput.value = "";

    // Show typing indicator
    typingIndicator.style.display = "block";

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message, is_prompt: isPrompt })
        });

        const data = await response.json();
        typingIndicator.style.display = "none";

        // Show bot response
        if (data.response) addMessage("bot", data.response);

        // Optionally show follow-up suggestion
        if (data.follow_up) addMessage("bot", data.follow_up, true);

    } catch (err) {
        typingIndicator.style.display = "none";
        addMessage("bot", "⚠️ Sorry, something went wrong.");
        console.error("Chat error:", err);
    }
}

// ===== Add message to chat =====
function addMessage(sender, text, isFollowUp=false) {
    const div = document.createElement("div");
    div.classList.add("chat-message", sender + "-message");
    if (isFollowUp) div.classList.add("follow-up");
    div.textContent = text;
    chatBody.appendChild(div);
    chatBody.scrollTop = chatBody.scrollHeight; // Auto-scroll
}

// ===== Button shortcut for predefined prompts =====
function sendPrompt(promptText, isPrompt=true) {
    sendMessage(promptText, isPrompt);
}

// ===== Send button click =====
sendBtn.addEventListener("click", () => {
    sendMessage(userInput.value);
});

// ===== Enter key press =====
userInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") sendMessage(userInput.value);
});

// ===== Guided flow button =====
function startGuidedFlow() {
    sendMessage("Let's start a guided health check!");
}

// ===== Optional: allow clickable follow-up questions =====
chatBody.addEventListener("click", (e) => {
    if (e.target.classList.contains("follow-up")) {
        sendMessage(e.target.textContent);
    }
});