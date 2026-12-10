(() => {
  const query = new URLSearchParams(location.search);
  if (query.get('plan') !== 'custom-house-plan' || query.get('concept') !== 'heron-reach') return;
  const message = document.querySelector('textarea[name="message"]');
  if (message && !message.value) message.value = 'I would like to check Heron Reach on my lot. ';
})();
