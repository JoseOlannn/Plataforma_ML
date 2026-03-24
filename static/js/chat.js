function toggleChat() {
    const cw = document.getElementById('chat-window');
    if (cw.classList.contains('show')) {
        cw.classList.remove('show');
        setTimeout(() => cw.style.display = 'none', 300);
    } else {
        cw.style.display = 'flex';
        setTimeout(() => cw.classList.add('show'), 10);
        document.getElementById('chatText').focus();
    }
}

function handleEnter(e) {
    if(e.key === 'Enter') sendMessage();
}

async function sendMessage() {
    const input = document.getElementById('chatText');
    const text = input.value.trim();
    if(!text) return;

    const box = document.getElementById('chat-box');
    box.innerHTML += `<div class="message msg-user">${text}</div>`;
    input.value = '';
    box.scrollTop = box.scrollHeight;
    
    const typingId = 'typing-' + Date.now();
    box.innerHTML += `<div class="message msg-bot" id="${typingId}">
        <span style="opacity: 0.6;">Analizando...</span>
    </div>`;
    box.scrollTop = box.scrollHeight;

    // Use window.contextData which will be set correctly by index vs results templates
    const ctx = (typeof window.contextData !== 'undefined') ? window.contextData : {};

    try {
        const res = await fetch('/chat', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ message: text, context: ctx })
        });
        const data = await res.json();
        document.getElementById(typingId).remove();
        
        let botText = data.response;
        try { 
            if (typeof marked !== 'undefined') {
                botText = marked.parse(botText); 
            }
        } catch(e) {}

        box.innerHTML += `<div class="message msg-bot">${botText}</div>`;
    } catch(e) {
        if(document.getElementById(typingId)) { document.getElementById(typingId).remove(); }
        box.innerHTML += `<div class="message msg-bot text-danger" style="color:red;">Error de API. Verifica la red o el servidor.</div>`;
    }
    box.scrollTop = box.scrollHeight;
}
