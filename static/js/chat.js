/* ============================================================================
   Accessible Chatbot Drawer: Keyboard support, CSRF, DOMPurify sanitization
   ============================================================================ */

function setChatOpen(open) {
    const cw = document.getElementById("chat-window");
    const fab = document.getElementById("chatbot-fab");
    const input = document.getElementById("chatText");
    if (!cw || !fab) return;

    if (open) {
        cw.classList.add("show");
        cw.setAttribute("aria-hidden", "false");
        fab.setAttribute("aria-expanded", "true");
        if (input) input.focus();
    } else {
        cw.classList.remove("show");
        cw.setAttribute("aria-hidden", "true");
        fab.setAttribute("aria-expanded", "false");
        fab.focus();
    }
}

function toggleChat() {
    const cw = document.getElementById("chat-window");
    if (!cw) return;
    setChatOpen(!cw.classList.contains("show"));
}

async function sendMessage() {
    const input = document.getElementById("chatText");
    const box = document.getElementById("chat-box");
    if (!input || !box) return;

    const text = input.value.trim();
    if (!text) return;

    const userMsg = document.createElement("div");
    userMsg.className = "message msg-user";
    userMsg.textContent = text;
    box.appendChild(userMsg);
    input.value = "";
    box.scrollTop = box.scrollHeight;

    const typing = document.createElement("div");
    typing.className = "message msg-bot text-muted-aa";
    typing.textContent = window.currentLang === "en" ? "Analyzing..." : "Analizando...";
    box.appendChild(typing);
    box.scrollTop = box.scrollHeight;

    const ctx = typeof window.contextData !== "undefined" ? window.contextData : {};
    const csrfMeta = document.querySelector('meta[name="csrf-token"]');
    const csrfToken = csrfMeta ? csrfMeta.getAttribute("content") : "";

    try {
        const res = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRF-Token": csrfToken || ""
            },
            body: JSON.stringify({ message: text, context: ctx })
        });
        const data = await res.json();
        typing.remove();

        const botMsg = document.createElement("div");
        botMsg.className = "message msg-bot";
        const rawText = String(data.response || data.error || "");

        if (typeof marked !== "undefined" && typeof DOMPurify !== "undefined") {
            botMsg.innerHTML = DOMPurify.sanitize(marked.parse(rawText));
        } else {
            botMsg.textContent = rawText;
        }
        box.appendChild(botMsg);
    } catch (_err) {
        typing.remove();
        const errMsg = document.createElement("div");
        errMsg.className = "message msg-bot status-underfitting";
        errMsg.textContent =
            window.currentLang === "en"
                ? "Connection error. Check the local server."
                : "Error de conexión. Verifica el servidor local.";
        box.appendChild(errMsg);
    }

    box.scrollTop = box.scrollHeight;
}

document.addEventListener("DOMContentLoaded", () => {
    const fab = document.getElementById("chatbot-fab");
    const closeBtn = document.getElementById("close-chat");
    const sendBtn = document.getElementById("send-chat");
    const input = document.getElementById("chatText");
    const cw = document.getElementById("chat-window");

    if (fab) fab.addEventListener("click", toggleChat);
    if (closeBtn) closeBtn.addEventListener("click", () => setChatOpen(false));
    if (sendBtn) sendBtn.addEventListener("click", sendMessage);
    if (input) {
        input.addEventListener("keydown", (e) => {
            if (e.key === "Enter") {
                e.preventDefault();
                sendMessage();
            }
        });
    }

    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && cw && cw.classList.contains("show")) {
            setChatOpen(false);
        }
    });
});
