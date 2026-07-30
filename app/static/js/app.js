(function () {
    'use strict';

    const chat = document.getElementById('chat');
    const chatForm = document.getElementById('chat-form');
    const messageInput = document.getElementById('message-input');
    const sendButton = document.getElementById('send-button');
    const passportToggle = document.getElementById('passport-toggle');
    const passportStatus = document.getElementById('passport-status');
    const themeBtn = document.getElementById('theme-btn');

    const API_URL = '/api/chat';
    let isLoading = false;

    const GREETING_TEXT = 'Здравствуйте! Я ассистент службы заселения. Помогу вам пройти процесс бронирования — задайте любой вопрос.';

    function setLoading(state) {
        isLoading = state;
        sendButton.disabled = state;
        messageInput.disabled = state;

        if (state) {
            sendButton.textContent = 'Загрузка...';
        } else {
            sendButton.textContent = 'Получить ответ ИИ';
            messageInput.focus();
        }
    }

    function scrollToBottom() {
        chat.scrollTop = chat.scrollHeight;
    }

    function addMessage(role, text) {
        var div = document.createElement('div');
        div.classList.add('message', role);

        var linkedText = text.replace(
            /(https?:\/\/[^\s]+)/g,
            '<a href="$1" target="_blank" rel="noopener noreferrer">$1</a>'
        );
        div.innerHTML = linkedText;

        chat.appendChild(div);
        scrollToBottom();
    }

    function addTypingIndicator() {
        var div = document.createElement('div');
        div.classList.add('typing-indicator');
        div.id = 'typing-indicator';

        for (var i = 0; i < 3; i++) {
            var span = document.createElement('span');
            div.appendChild(span);
        }

        chat.appendChild(div);
        scrollToBottom();
    }

    function removeTypingIndicator() {
        var indicator = document.getElementById('typing-indicator');
        if (indicator) {
            indicator.remove();
        }
    }

    function addErrorMessage(text) {
        var div = document.createElement('div');
        div.classList.add('message', 'error');
        div.textContent = text;
        chat.appendChild(div);
        scrollToBottom();
    }

    function getMessages() {
        var messageElements = chat.querySelectorAll('.message.user, .message.assistant');
        var messages = [];
        messageElements.forEach(function (el) {
            messages.push({
                role: el.classList.contains('user') ? 'user' : 'assistant',
                content: el.textContent.trim(),
            });
        });
        return messages;
    }

    function updatePassportLabel() {
        if (passportToggle.checked) {
            passportStatus.textContent = 'Паспорт получен';
            passportStatus.classList.add('received');
        } else {
            passportStatus.textContent = 'Паспорт не получен';
            passportStatus.classList.remove('received');
        }
    }

    function loadTheme() {
        var saved = localStorage.getItem('theme');
        if (saved === 'dark') {
            document.documentElement.setAttribute('data-theme', 'dark');
        } else {
            document.documentElement.removeAttribute('data-theme');
        }
    }

    function toggleTheme() {
        var current = document.documentElement.getAttribute('data-theme');
        if (current === 'dark') {
            document.documentElement.removeAttribute('data-theme');
            localStorage.setItem('theme', 'light');
        } else {
            document.documentElement.setAttribute('data-theme', 'dark');
            localStorage.setItem('theme', 'dark');
        }
    }

    function showGreeting() {
        addMessage('assistant', GREETING_TEXT);
    }

    themeBtn.addEventListener('click', toggleTheme);
    passportToggle.addEventListener('change', updatePassportLabel);

    chatForm.addEventListener('submit', function (event) {
        event.preventDefault();

        var text = messageInput.value.trim();
        if (!text || isLoading) return;

        addMessage('user', text);
        messageInput.value = '';
        setLoading(true);
        addTypingIndicator();

        var messages = getMessages();

        fetch(API_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                passport_received: passportToggle.checked,
                messages: messages,
            }),
        })
            .then(function (response) {
                if (!response.ok) throw new Error('Server error');
                return response.json();
            })
            .then(function (data) {
                removeTypingIndicator();
                addMessage('assistant', data.response);
            })
            .catch(function () {
                removeTypingIndicator();
                addErrorMessage(
                    'Не удалось получить ответ. Проверьте соединение и попробуйте снова.'
                );
            })
            .finally(function () {
                setLoading(false);
            });
    });

    messageInput.addEventListener('keydown', function (event) {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            chatForm.dispatchEvent(new Event('submit'));
        }
    });

    loadTheme();
    showGreeting();
})();