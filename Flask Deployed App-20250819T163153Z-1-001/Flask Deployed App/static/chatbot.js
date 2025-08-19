document.addEventListener("DOMContentLoaded", function () {
    let chatWidget = document.createElement("div");
    chatWidget.innerHTML = `
        <style>
            #chatbot-container {
                position: fixed;
                bottom: 70px; /* Adjusted to move the container up */
                right: 20px;
                z-index: 1000;
                width: 350px;
                height: 400px; /* Reduced height */
                background: white;
                border-radius: 10px;
                box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
                display: none;
                flex-direction: column;
                overflow: hidden;
            }

            #chat-header {
                background: #4CAF50;
                color: white;
                padding: 10px;
                text-align: center;
                cursor: pointer;
            }

            #chat-messages {
                flex: 1;
                padding: 10px;
                overflow-y: auto;
                max-height: 300px; /* Keeps chat messages from pushing input down */
            }

            .chat-message {
                padding: 5px;
                margin: 5px 0;
                border-radius: 5px;
            }

            .user-message {
                background: #4CAF50;
                color: white;
                text-align: right;
            }

            .bot-message {
                background: #e0e0e0;
                color: black;
                text-align: left;
            }

            #chat-input {
                display: flex;
                align-items: center;
                padding: 10px;
                border-top: 1px solid #ddd;
                background: white;
            }

            #chat-input input {
                flex: 1;
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 5px;
                font-size: 14px;
            }

            #chat-input button {
                padding: 8px;
                margin-left: 5px;
                background: #4CAF50;
                color: white;
                border: none;
                cursor: pointer;
                font-size: 14px;
                border-radius: 5px;
            }

            #chat-toggle {
                position: fixed;
                bottom: 20px;
                right: 20px;
                background: #4CAF50;
                color: white;
                width: 60px;
                height: 60px;
                border-radius: 50%;
                text-align: center;
                font-size: 24px;
                line-height: 60px;
                cursor: pointer;
                z-index: 1001;
            }
        </style>
        <div id="chat-toggle">💬</div>
        <div id="chatbot-container">
            <div id="chat-header">Chatbot (Click to Close)</div>
            <div id="chat-messages"></div>
            <div id="chat-input">
                <input type="text" id="user-input" placeholder="Type a message..." autocomplete="off">
                <button id="sendButton">Send</button>
            </div>
        </div>
    `;

    document.body.appendChild(chatWidget);

    let chatContainer = document.getElementById("chatbot-container");
    let chatToggle = document.getElementById("chat-toggle");

    chatToggle.addEventListener("click", function () {
        chatContainer.style.display = chatContainer.style.display === "none" ? "flex" : "none";
    });

    document.getElementById("chat-header").addEventListener("click", function () {
        chatContainer.style.display = "none";
    });

    document.getElementById("sendButton").addEventListener("click", function() {
        sendMessage();
    });

    function sendMessage() {
        let userInput = document.getElementById("user-input").value.trim();
        if (!userInput) return;

        let chatMessages = document.getElementById("chat-messages");

        // Display user's message
        let userMessageDiv = document.createElement("div");
        userMessageDiv.className = "chat-message user-message";
        userMessageDiv.textContent = userInput;
        chatMessages.appendChild(userMessageDiv);

        // Display "bot is typing" message
        let botTypingMessageDiv = document.createElement("div");
        botTypingMessageDiv.className = "chat-message bot-message";
        botTypingMessageDiv.textContent = "Bot is typing...";
        chatMessages.appendChild(botTypingMessageDiv);

        chatMessages.scrollTop = chatMessages.scrollHeight;

        // Send user input to the backend
        fetch("/chatbot", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: userInput })
        })
        .then(response => response.json())
        .then(data => {
            // Remove "bot is typing" message and display the response
            chatMessages.removeChild(botTypingMessageDiv);

            let botMessageDiv = document.createElement("div");
            botMessageDiv.className = "chat-message bot-message";
            botMessageDiv.textContent = data.response;
            chatMessages.appendChild(botMessageDiv);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        })
        .catch(error => {
            // Remove "bot is typing" message and show error message
            chatMessages.removeChild(botTypingMessageDiv);
            let errorMessageDiv = document.createElement("div");
            errorMessageDiv.className = "chat-message bot-message";
            errorMessageDiv.textContent = "Error: Try again.";
            chatMessages.appendChild(errorMessageDiv);
        });

        document.getElementById("user-input").value = "";
    }
});
