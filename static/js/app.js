function glassApp() {
  return {
    theme: localStorage.getItem('pulsegym-theme') || 'light',
    toggleTheme() {
      this.theme = this.theme === 'dark' ? 'light' : 'dark';
      localStorage.setItem('pulsegym-theme', this.theme);
    },
  };
}

function profilePreferences() {
  return {
    language: localStorage.getItem('pulsegym-language') || 'en',
    notifications: {
      workouts: localStorage.getItem('pulsegym-notify-workouts') !== 'false',
      classes: localStorage.getItem('pulsegym-notify-classes') !== 'false',
    },
    setLanguage(value) {
      this.language = value;
      localStorage.setItem('pulsegym-language', value);
    },
    toggleNotification(key) {
      this.notifications[key] = !this.notifications[key];
      localStorage.setItem(`pulsegym-notify-${key}`, this.notifications[key]);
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
