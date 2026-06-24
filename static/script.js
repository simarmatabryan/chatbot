document.addEventListener("DOMContentLoaded", function() {
    const chatBox = document.getElementById("chat-box");
    const chatForm = document.getElementById("chat-form");
    const userInput = document.getElementById("user-input");
    const quickBtns = document.querySelectorAll(".quick-btn");

    function appendMessage(sender, message) {
        const msgRow = document.createElement("div");
        msgRow.className = "msg-row" + (sender === "user" ? " user-row" : "");
        const avatar = document.createElement("img");
        avatar.className = "avatar";
        avatar.src = sender === "user"
            ? "https://img.icons8.com/color/48/000000/user-male-circle--v2.png"
            : "https://img.icons8.com/color/48/000000/chatbot.png";
        const bubble = document.createElement("div");
        bubble.className = `msg-bubble ${sender}`;
        bubble.textContent = message;
        if(sender === "user") {
            msgRow.appendChild(bubble);
            msgRow.appendChild(avatar);
        } else {
            msgRow.appendChild(avatar);
            msgRow.appendChild(bubble);
        }
        chatBox.appendChild(msgRow);
        chatBox.scrollTop = chatBox.scrollHeight;
    }

    chatForm.addEventListener("submit", function(e) {
        e.preventDefault();
        const message = userInput.value;
        appendMessage("user", message);
        userInput.value = "";

        fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message })
        })
        .then(res => res.json())
        .then(data => {
            appendMessage("bot", data.response);
        });
    });

    quickBtns.forEach(btn => {
        btn.addEventListener("click", function() {
            userInput.value = btn.textContent;
            chatForm.dispatchEvent(new Event("submit"));
        });
    });
});
