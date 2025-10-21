(() => {
  const apiEl = document.getElementById('api');
  const sysEl = document.getElementById('system');
  const promptEl = document.getElementById('prompt');
  const outEl = document.getElementById('out');
  const statusEl = document.getElementById('status');

  const saved = localStorage.getItem('claude_api');
  if (saved) apiEl.value = saved;

  document.getElementById('save').onclick = () => {
    localStorage.setItem('claude_api', apiEl.value.trim());
  };

  document.getElementById('send').onclick = async () => {
    const api = (apiEl.value || '').trim();
    if (!api) {
      alert('Primero guarda la API URL');
      return;
    }

    const payload = {
      prompt: promptEl.value || '',
      system: sysEl.value || undefined,
    };

    statusEl.textContent = 'Consultando…';
    outEl.textContent = '';

    try {
      const res = await fetch(api, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || res.statusText);
      outEl.textContent = data.answer || '';
    } catch (e) {
      outEl.textContent = 'Error: ' + e.message;
    } finally {
      statusEl.textContent = '';
    }
  };
})();
