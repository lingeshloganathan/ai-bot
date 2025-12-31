(function () {
    // ---- PREVENT DOUBLE INJECTION (SAFE WAY) ----
    if (document.getElementById("llm-chat-widget")) {
        console.log("Chat widget already exists");
        return;
    }

    console.log("Injecting LLM chat widget");

    // ---------- PAGE CONTEXT READER ----------
    function readPageContext() {
        const text = document.body.innerText
            .replace(/\s+/g, " ")
            .slice(0, 3000); // keep safe for free models

        const elements = Array.from(
            document.querySelectorAll("input, button, select, textarea, a")
        )
            .map(el => ({
                tag: el.tagName.toLowerCase(),
                type: el.type || null,
                name: el.name || null,
                id: el.id || null,
                placeholder: el.placeholder || null,
                text: el.innerText?.slice(0, 50)
            }))
            .slice(0, 30);

        return {
            url: location.href,
            title: document.title,
            visibleText: text,
            elements
        };
    }

    // ---- WAIT FOR BODY ----
    function initChatWidget() {
        if (!document.body) {
            setTimeout(initChatWidget, 100);
            return;
        }

        /* ---------- STYLES ---------- */
        const style = document.createElement("style");
        style.textContent = `
#llm-chat-widget {
  position: fixed;
  bottom: 24px;
  right: 24px;
  z-index: 2147483647;
  font-family: Arial, sans-serif;
}

#llm-chat-toggle {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: #ff5722;
  color: #fff;
  border: none;
  font-size: 28px;
  cursor: pointer;
  box-shadow: 0 4px 14px rgba(0,0,0,0.35);
}

#llm-chat-box {
  width: 360px;
  height: 480px;
  background: #ffffff;
  border-radius: 12px;
  box-shadow: 0 8px 28px rgba(0,0,0,0.35);
  display: none;
  flex-direction: column;
  overflow: hidden;
  margin-bottom: 12px;
}

#llm-chat-header {
  padding: 12px;
  background: #ff5722;
  color: #ffffff;
  font-size: 15px;
  font-weight: bold;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

#llm-chat-controls button {
  background: transparent;
  border: none;
  color: white;
  font-size: 14px;
  margin-left: 6px;
  cursor: pointer;
}

#llm-chat-messages {
  flex: 1;
  padding: 12px;
  overflow-y: auto;
  background: #fafafa;
}

#llm-chat-input {
  display: flex;
  border-top: 1px solid #ddd;
}

#llm-chat-input input {
  flex: 1;
  border: none;
  padding: 12px;
  outline: none;
  font-size: 14px;
}

#llm-chat-input button {
  background: #ff5722;
  color: white;
  border: none;
  padding: 0 16px;
  cursor: pointer;
  font-size: 14px;
}
`;
        document.head.appendChild(style);

        /* ---------- HTML ---------- */
        const widget = document.createElement("div");
        widget.id = "llm-chat-widget";
        widget.innerHTML = `
<div id="llm-chat-box">
  <div id="llm-chat-header">
    <span>AI Assistant</span>
    <div id="llm-chat-controls">
      <button id="llm-minimize" title="Minimize">➖</button>
      <button id="llm-close" title="Close">✖</button>
    </div>
  </div>

  <div id="llm-chat-messages"></div>

  <div id="llm-chat-input">
    <input type="text" placeholder="Ask something..." />
    <button>Send</button>
  </div>
</div>

<button id="llm-chat-toggle" title="Open AI Chat">🤖</button>
`;
        document.body.appendChild(widget);

        /* ---------- ELEMENTS ---------- */
        const toggleBtn = document.getElementById("llm-chat-toggle");
        const chatBox = document.getElementById("llm-chat-box");
        const messages = document.getElementById("llm-chat-messages");
        const input = widget.querySelector("input");
        const sendBtn = widget.querySelector("#llm-chat-input button");
        const minimizeBtn = document.getElementById("llm-minimize");
        const closeBtn = document.getElementById("llm-close");

        /* ---------- TOGGLE ---------- */
        toggleBtn.onclick = () => {
            chatBox.style.display =
                chatBox.style.display === "flex" ? "none" : "flex";
            if (chatBox.style.display === "flex") {
                setTimeout(() => input.focus(), 100);
            }
        };

        minimizeBtn.onclick = () => {
            chatBox.style.display = "none";
        };

        closeBtn.onclick = () => {
            chatBox.style.display = "none";
        };

        /* ---------- KEYBOARD SHORTCUT ---------- */
        document.addEventListener("keydown", (e) => {
            const isMac = navigator.platform.toUpperCase().includes("MAC");
            const ctrlOrCmd = isMac ? e.metaKey : e.ctrlKey;

            if (ctrlOrCmd && e.shiftKey && e.key.toLowerCase() === "b") {
                e.preventDefault();
                chatBox.style.display =
                    chatBox.style.display === "flex" ? "none" : "flex";
                if (chatBox.style.display === "flex") {
                    setTimeout(() => input.focus(), 100);
                }
            }
        });

        /* ---------- MESSAGE RENDER ---------- */
        function addMessage(text, sender) {
            const div = document.createElement("div");

            div.style.marginBottom = "10px";
            div.style.padding = "10px 12px";
            div.style.borderRadius = "8px";
            div.style.maxWidth = "80%";
            div.style.whiteSpace = "pre-wrap";
            div.style.wordBreak = "break-word";
            div.style.fontSize = "14px";
            div.style.lineHeight = "1.5";

            if (sender === "user") {
                div.style.marginLeft = "auto";
                div.style.background = "#e0f2ff";
            } else {
                div.style.marginRight = "auto";
                div.style.background = "#ffffff";
                div.style.border = "1px solid #eee";
            }

            div.innerText = text || "[EMPTY RESPONSE]";
            messages.appendChild(div);
            messages.scrollTop = messages.scrollHeight;
        }

        /* ---------- SEND MESSAGE ---------- */
        let isSending = false;

        async function sendMessage() {
            if (isSending) return;
            isSending = true;

            const text = input.value.trim();
            if (!text) {
                isSending = false;
                return;
            }

            addMessage(text, "user");
            input.value = "";

            try {
                const res = await fetch("http://127.0.0.1:8170/query", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        query: text,
                        context: readPageContext()
                    })
                });

                const data = await res.json();
                addMessage(
                    data.response || "⚠️ No response from server",
                    "bot"
                );

            } catch (err) {
                console.error(err);
                addMessage("⚠️ Server error. Please try again.", "bot");
            }

            isSending = false;
        }

        sendBtn.onclick = sendMessage;
        input.addEventListener("keydown", e => {
            if (e.key === "Enter") sendMessage();
        });
    }

    initChatWidget();
})();
