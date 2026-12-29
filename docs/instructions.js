(function () {
  // Current audio is a generated stand-in voice.
  // To use Colton's own recording, replace docs/audio/instructions_voiceover.mp3
  // (or change src below) and update the start times below to match the recording.
  const INSTRUCTIONS = {
    src: "audio/instructions_voiceover.mp3",
    segments: [
      { start: 0.0, targets: [".brand"], text: "Hi, I'm Colton Sullivan. I built this Beethoven 8 simulator for my interview at Boom." },
      { start: 6.239, targets: [".engine-canvas"], text: "Air goes through five axial compressor stages, the combustor, turbine, and afterburner, then out the de Laval nozzle." },
      { start: 12.917, targets: ["#power-lever-panel"], text: "This pilot lever controls the main throttle and afterburner together. Raise it for throttle, then afterburner. Turn the pilot lever off to set them separately." },
      { start: 23.192, targets: [".nozzle-panel"], text: "Nozzle throat area adjusts automatically. Turn off the pilot lever to set it manually." },
      { start: 29.294, targets: [".flight-panel"], text: "Flight mode changes flight speed based on thrust and drag." },
      { start: 32.434, targets: [".startup-panel"], text: "Press Start Engine to ignite, ramp to full afterburner, and begin flight mode." },
      { start: 36.873, targets: [".bleed-panel"], text: "The bleed diverts up to twenty percent of the air after compressor stage two. It returns before the afterburner or dumps overboard." },
    ]
  };

  const button = document.getElementById("instructions");
  const music = document.getElementById("player");
  const voice = document.getElementById("instructions-player");
  const caption = document.getElementById("instructions-caption");
  const header = document.querySelector("header.sticky");
  let active = false;
  let session = 0;
  let current = -1;
  let timer = null;
  let musicWasPlaying = false;

  function syncVoiceSound() {
    voice.muted = document.getElementById("mute").getAttribute("aria-pressed") === "true" || Number(document.getElementById("volume").value) === 0;
    // Narration stays clearly audible even though music defaults to low volume.
    voice.volume = 1;
  }

  function clearHighlights() {
    document.querySelectorAll(".instructions-highlight").forEach(el => el.classList.remove("instructions-highlight"));
    current = -1;
  }

  function ensureVisible(el) {
    if (header.contains(el)) return;
    const rect = el.getBoundingClientRect();
    const top = header.getBoundingClientRect().bottom + 8;
    const bottom = window.innerHeight - 8;
    if (rect.top >= top && rect.bottom <= bottom) return;
    const available = Math.max(0, bottom - top);
    let delta;
    if (rect.height > available || rect.top < top) delta = rect.top - top;
    else delta = rect.bottom - bottom;
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    window.scrollBy({top: delta, behavior: reduced ? "auto" : "smooth"});
  }

  function updateHighlight() {
    if (!active) return;
    const t = voice.currentTime;
    let index = 0;
    for (let i = 0; i < INSTRUCTIONS.segments.length; i++) {
      if (t >= INSTRUCTIONS.segments[i].start) index = i;
    }
    if (index === current) return;
    clearHighlights();
    current = index;
    const segment = INSTRUCTIONS.segments[index];
    caption.textContent = segment.text;
    const els = segment.targets.map(sel => document.querySelector(sel)).filter(Boolean);
    els.forEach(el => el.classList.add("instructions-highlight"));
    if (els[0]) ensureVisible(els[0]);
  }

  function finish(failed = false) {
    if (!active) return;
    active = false;
    session++;
    clearInterval(timer);
    timer = null;
    voice.pause();
    try { voice.currentTime = 0; } catch (_) {}
    clearHighlights();
    button.textContent = failed ? "Retry instructions" : "Instructions";
    button.setAttribute("aria-pressed", "false");
    caption.textContent = failed ? "The instructions audio could not be played." : "";
    if (!failed || musicWasPlaying) {
      music.play().catch(() => {});
    }
  }

  function start() {
    musicWasPlaying = !music.paused && !music.ended;
    active = true;
    const id = ++session;
    music.pause();
    clearHighlights();
    button.textContent = "Stop instructions";
    button.setAttribute("aria-pressed", "true");
    if (!voice.getAttribute("src")) voice.src = INSTRUCTIONS.src;
    try { voice.currentTime = 0; } catch (_) {}
    syncVoiceSound();
    updateHighlight();
    timer = setInterval(updateHighlight, 80);
    const playing = voice.play();
    if (playing) playing.catch(err => {
      if (active && id === session) finish(true);
    });
  }

  button.addEventListener("click", () => {
    if (active) finish(false);
    else start();
  });
  voice.addEventListener("timeupdate", updateHighlight);
  voice.addEventListener("ended", () => finish(false));
  voice.addEventListener("error", () => finish(true));
  music.addEventListener("play", () => {
    if (active) music.pause();
  });
  document.getElementById("mute").addEventListener("click", syncVoiceSound);
  document.getElementById("volume").addEventListener("input", syncVoiceSound);
  window.addEventListener("pagehide", () => {
    if (!active) return;
    active = false;
    session++;
    clearInterval(timer);
    voice.pause();
    clearHighlights();
    button.textContent = "Instructions";
    button.setAttribute("aria-pressed", "false");
    caption.textContent = "";
  });
  window.simInstructionsActive = () => active;
  syncVoiceSound();
})();
