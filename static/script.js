async function sendMessage(event) {
    event.preventDefault(); // Prevent form reload

    const input = document.getElementById("user-input");
    const chatBox = document.getElementById("chat-box");
    const userMessage = input.value.trim();

    if (!userMessage) return;

    // Display user's message
    chatBox.innerHTML += `<div class="user-message">${userMessage}</div>`;
    input.value = "";

    // Typing indicator
    const typingDiv = document.createElement("div");
    typingDiv.className = "bot-message typing";
    typingDiv.textContent = "Typing...";
    chatBox.appendChild(typingDiv);
    chatBox.scrollTop = chatBox.scrollHeight;

    try {
        // Send user message to Flask backend
        const response = await fetch("http://127.0.0.1:5000/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: userMessage })
        });

        const data = await response.json();

        typingDiv.remove();

        // ✅ FIXED: Display actual answer text instead of [object Object]
        if (data.response && data.response.answer) {
            chatBox.innerHTML += `
                <div class="bot-message">
                    ${data.response.answer}
                </div>
            `;
        } else if (data.response) {
            // fallback if backend returns a simple string
            chatBox.innerHTML += `<div class="bot-message">${data.response}</div>`;
        } else {
            chatBox.innerHTML += `<div class="bot-message">⚠️ Sorry, I couldn’t understand that.</div>`;
        }

        chatBox.scrollTop = chatBox.scrollHeight;

    } catch (error) {
        typingDiv.remove();
        chatBox.innerHTML += `<div class="bot-message">❌ Error contacting server. Make sure Flask is running.</div>`;
        chatBox.scrollTop = chatBox.scrollHeight;
    }
}

