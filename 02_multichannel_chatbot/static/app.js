/**
 * Sends JSON data to an API endpoint and returns the parsed response.
 * @param {string} url - The target API URL
 * @param {Object} data - data that should be sent as json
 * @returns {Promise<Object>} The parsed JSON response
 */

async function postJSON(url, data) {
  const response = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  });
  return response.json();
}

/**
 * Adds a new message to the chat window.
 *
 * @param {string} role - The sender role, usually 'bot' or 'user'
 * @param {string} text - The message text to display
 * @returns {void}
 */

function addMessage(role, text) {
  const box = document.getElementById('messages');
  const div = document.createElement('div');
  div.className = `msg ${role}`;
  div.textContent = `${role === 'bot' ? 'Bot' : 'Sie'}: ${text}`;
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

document.getElementById('weather-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const city = document.getElementById('city').value;
  addMessage('user', `/wetter ${city}`);
  const data = await postJSON('/api/weather', { city });
  addMessage('bot', data.response);
});

document.getElementById('booking-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const date = document.getElementById('date').value;
  const time = document.getElementById('time').value;
  addMessage('user', `/termin ${date} ${time}`);
  const data = await postJSON('/api/booking', { date, time });
  addMessage('bot', data.response);
});

document.getElementById('chat-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const input = document.getElementById('chat-input');
  const text = input.value;
  addMessage('user', text);
  const data = await postJSON('/api/chat', { text });
  addMessage('bot', data.response);
  input.value = '';
});
