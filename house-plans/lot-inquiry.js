(() => {
  const query = new URLSearchParams(location.search);
  if (query.get('plan') !== 'custom-house-plan' || !['fentress', 'heron-reach'].includes(query.get('concept'))) return;
  const message = document.querySelector('textarea[name="message"]');
  if (message && !message.value) message.value = 'I would like to check Fentress on my lot. ';
})();
