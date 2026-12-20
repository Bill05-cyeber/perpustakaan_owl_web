(() => {
  const slides = [...document.querySelectorAll(".slide")];
  const prev = document.getElementById("prevSlide");
  const next = document.getElementById("nextSlide");
  const counter = document.getElementById("slideCounter");
  const progress = document.getElementById("progressFill");
  const overview = document.getElementById("slideOverview");
  const overviewList = document.getElementById("overviewList");
  const frame = document.getElementById("presentationFrame");
  let current = 0;

  const pad = value => String(value).padStart(2, "0");

  function renderSlide(index) {
    current = Math.max(0, Math.min(slides.length - 1, index));
    slides.forEach((slide, i) => {
      slide.classList.toggle("active", i === current);
      slide.setAttribute("aria-hidden", i === current ? "false" : "true");
    });
    counter.textContent = `${pad(current + 1)} / ${pad(slides.length)}`;
    progress.style.width = `${((current + 1) / slides.length) * 100}%`;
    prev.disabled = current === 0;
    next.disabled = current === slides.length - 1;
    [...overviewList.children].forEach((item, i) => {
      item.classList.toggle("current", i === current);
      if (i === current) item.setAttribute("aria-current", "step");
      else item.removeAttribute("aria-current");
    });
  }

  slides.forEach((slide, index) => {
    const item = document.createElement("button");
    item.className = "overview-item";
    item.type = "button";
    item.innerHTML = `<span>${pad(index + 1)}</span>${slide.dataset.title || `Slide ${index + 1}`}`;
    item.addEventListener("click", () => {
      renderSlide(index);
      overview.hidden = true;
    });
    overviewList.appendChild(item);
  });

  prev.addEventListener("click", () => renderSlide(current - 1));
  next.addEventListener("click", () => renderSlide(current + 1));
  document.getElementById("overviewBtn").addEventListener("click", () => overview.hidden = !overview.hidden);
  document.getElementById("closeOverview").addEventListener("click", () => overview.hidden = true);

  async function toggleFullscreen() {
    try {
      if (!document.fullscreenElement) await frame.requestFullscreen();
      else await document.exitFullscreen();
    } catch (error) {
      console.warn("Fullscreen tidak tersedia pada browser ini.", error);
    }
  }
  document.getElementById("fullscreenBtn").addEventListener("click", toggleFullscreen);

  function startDeck() {
    document.getElementById("deck").scrollIntoView({ behavior: "smooth", block: "start" });
    renderSlide(0);
  }
  document.getElementById("startPresentation").addEventListener("click", startDeck);
  document.getElementById("heroStart").addEventListener("click", startDeck);

  document.addEventListener("keydown", event => {
    const tag = event.target?.tagName;
    if (["INPUT", "TEXTAREA", "SELECT"].includes(tag)) return;
    if (event.key === "ArrowRight" || event.key === "PageDown") {
      event.preventDefault(); renderSlide(current + 1);
    } else if (event.key === "ArrowLeft" || event.key === "PageUp") {
      event.preventDefault(); renderSlide(current - 1);
    } else if (event.key.toLowerCase() === "f") {
      event.preventDefault(); toggleFullscreen();
    } else if (event.key === "Escape") {
      overview.hidden = true;
    }
  });

  const menuToggle = document.getElementById("menuToggle");
  const mainNav = document.querySelector(".main-nav");
  menuToggle.addEventListener("click", () => mainNav.classList.toggle("open"));
  document.querySelectorAll(".nav-link").forEach(link => {
    link.addEventListener("click", () => mainNav.classList.remove("open"));
  });

  const sectionObserver = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        document.querySelectorAll(".nav-link").forEach(link => {
          link.classList.toggle("active", link.dataset.section === entry.target.id);
        });
      }
    });
  }, { rootMargin: "-35% 0px -55% 0px" });
  document.querySelectorAll("main > section[id]").forEach(section => sectionObserver.observe(section));

  renderSlide(0);
})();
