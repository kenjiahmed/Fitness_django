function glassApp() {
  return {
    theme: localStorage.getItem('pulsegym-theme') || 'light',
    toggleTheme() {
      this.theme = this.theme === 'dark' ? 'light' : 'dark';
      localStorage.setItem('pulsegym-theme', this.theme);
    },
  };
}

document.addEventListener('pointermove', (event) => {
  document.querySelectorAll('.glass').forEach((surface) => {
    const rect = surface.getBoundingClientRect();
    surface.style.setProperty('--mx', `${event.clientX - rect.left}px`);
    surface.style.setProperty('--my', `${event.clientY - rect.top}px`);
  });
});
