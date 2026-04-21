const chatMessages = document.getElementById('chat-messages');
const chatInput = document.getElementById('chat-input');
const chatSend = document.getElementById('chat-send');
const cameraStatus = document.getElementById('camera-status');
const eventsList = document.getElementById('events-list');

let chatHistory = [];
let isProcessing = false;

// Função para adicionar mensagem no chat
function addMessage(role, content, isTyping = false) {
    const div = document.createElement('div');
    div.className = `message ${role}${isTyping ? ' typing' : ''}`;
    div.textContent = content;
    if (isTyping) div.id = 'typing-indicator';

    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    if (!isTyping) {
        chatHistory.push({ role, content });
    }
    return div;
}

function setChatLoading(loading) {
    isProcessing = loading;
    chatInput.disabled = loading;
    chatSend.disabled = loading;

    if (loading) {
        addMessage('agent', 'Agente está pensando...', true);
    } else {
        const indicator = document.getElementById('typing-indicator');
        if (indicator) indicator.remove();
    }
}

// Enviar mensagem para o agente
async function sendMessage() {
    if (isProcessing) return;

    const question = chatInput.value.trim();
    if (!question) return;

    addMessage('user', question);
    chatInput.value = '';

    setChatLoading(true);

    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question, history: chatHistory.slice(0, -1) })
        });

        const data = await response.json();
        setChatLoading(false);
        addMessage('agent', data.response);
    } catch (error) {
        setChatLoading(false);
        addMessage('agent', 'Erro ao conectar com o servidor.');
    }
}

// Atualizar status da câmera
async function updateCameraStatus() {
    try {
        const response = await fetch('/camera/status');
        const data = await response.json();
        
        if (data.online && data.connected) {
            cameraStatus.textContent = 'ONLINE';
            cameraStatus.className = 'online';
        } else {
            cameraStatus.textContent = 'OFFLINE';
            cameraStatus.className = 'offline';
        }
    } catch (error) {
        cameraStatus.textContent = 'ERRO';
        cameraStatus.className = 'offline';
    }
}

// Atualizar lista de eventos
async function updateEvents() {
    try {
        const response = await fetch('/events');
        const events = await response.json();
        
        // Simplesmente reconstrói a lista (pode ser otimizado)
        eventsList.innerHTML = events.map(event => `
            <div class="event-card">
                <img src="${event.image_path}" alt="${event.label}">
                <div class="event-info">
                    <strong>${event.label}</strong>
                    <span>Confiança: ${event.confidence.toFixed(2)}</span>
                    <small>${event.event_time}</small>
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('Erro ao buscar eventos:', error);
    }
}

// Event Listeners
chatSend.addEventListener('click', sendMessage);
chatInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') sendMessage();
});

// Polling
setInterval(updateCameraStatus, 5000);
setInterval(updateEvents, 10000);

// Inicialização
updateCameraStatus();
addMessage('agent', 'Olá! Sou o agente AgroVision. Como posso ajudar com o monitoramento hoje?');
