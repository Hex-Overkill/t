document.addEventListener("DOMContentLoaded", () => {

  // Fade-in animation
  document.querySelectorAll(".fade-in").forEach(el => {
    el.style.opacity = 0;
    setTimeout(() => {
      el.style.transition = "opacity 1s";
      el.style.opacity = 1;
    }, 100);
  });

  // Like button animation
  document.querySelectorAll(".like-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      btn.classList.toggle("bg-indigo-600");
      btn.textContent = "❤️ Liked";
    });
  });

});
