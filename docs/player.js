(function () {
  var audio = document.getElementById("symphony");
  var button = document.getElementById("play");
  var label = document.getElementById("play-label");
  var status = document.getElementById("status");
  var firstGestureUsed = false;

  var mute = document.getElementById("mute");
  var volume = document.getElementById("volume");
  audio.volume = Number(volume.value) / 100;

  function setMuteUi() {
    var muted = audio.muted || audio.volume === 0;
    mute.setAttribute("aria-pressed", muted ? "true" : "false");
    mute.textContent = muted ? "Unmute" : "Mute";
  }

  mute.addEventListener("click", function (event) {
    event.stopPropagation();
    firstGestureUsed = true;
    if (audio.muted || audio.volume === 0) {
      audio.muted = false;
      if (audio.volume === 0) {
        audio.volume = 0.8;
        volume.value = "80";
      }
    } else {
      audio.muted = true;
    }
    setMuteUi();
  });

  volume.addEventListener("input", function (event) {
    event.stopPropagation();
    audio.volume = Number(volume.value) / 100;
    if (audio.volume > 0) audio.muted = false;
    setMuteUi();
  });
  volume.addEventListener("pointerdown", function (event) {
    event.stopPropagation();
  });
  setMuteUi();

  function setUi(playing, message) {
    button.setAttribute("aria-pressed", playing ? "true" : "false");
    label.textContent = playing ? "Pause Symphony No. 8" : "Play Symphony No. 8";
    if (message) status.textContent = message;
  }

  function play() {
    var attempt = audio.play();
    if (attempt && typeof attempt.then === "function") {
      return attempt.then(function () {
        setUi(true, "Playing Beethoven, Symphony No. 8, first movement.");
      }).catch(function () {
        setUi(false, "Playback did not start. Click Play Symphony No. 8, or click anywhere on this page.");
      });
    }
    setUi(!audio.paused, audio.paused ? "Playback did not start." : "Playing Beethoven, Symphony No. 8, first movement.");
    return Promise.resolve();
  }

  function pause() {
    audio.pause();
    setUi(false, "Paused.");
  }

  button.addEventListener("click", function (event) {
    event.stopPropagation();
    firstGestureUsed = true;
    if (audio.paused) play();
    else pause();
  });

  audio.addEventListener("play", function () {
    setUi(true, "Playing Beethoven, Symphony No. 8, first movement.");
  });
  audio.addEventListener("pause", function () {
    if (!audio.ended) setUi(false, "Paused.");
  });
  audio.addEventListener("ended", function () {
    setUi(false, "Finished. Click Play Symphony No. 8 to hear it again.");
  });

  function onFirstGesture(event) {
    if (firstGestureUsed) return;
    if (event.target.closest("a, button, audio, input, textarea, select, label")) return;
    firstGestureUsed = true;
    if (audio.paused) play();
  }

  document.addEventListener("pointerdown", onFirstGesture);
  document.addEventListener("keydown", function (event) {
    if (event.key !== "Enter" && event.key !== " ") return;
    if (event.target.closest("a, button, audio, input, textarea, select, label")) return;
    onFirstGesture(event);
  });

  // Try to start with sound. Browsers normally reject this until a user gesture.
  var autoplay = audio.play();
  if (autoplay && typeof autoplay.then === "function") {
    autoplay.then(function () {
      firstGestureUsed = true;
      setUi(true, "Playing Beethoven, Symphony No. 8, first movement.");
    }).catch(function () {
      setUi(false, "Browsers do not start sound until you click. Use the button, or click anywhere on this page.");
    });
  }
})();
