// Keep normal links for new tabs, no-script readers and external source access.
(() => {
  let citation;
  let active;

  function autoplay(src, enabled) {
    const url = new URL(src);
    if (enabled) url.searchParams.set("autoplay", "1");
    else url.searchParams.delete("autoplay");
    return url.href;
  }

  function show(player) {
    if (active && active !== player && active.isConnected) {
      if (active.tagName === "VIDEO") active.pause();
      else active.src = autoplay(active.src, false);
    }
    active = player;
    player.scrollIntoView({block: "center"});
    player.focus({preventScroll: true});
    if (player.tagName === "VIDEO") {
      // The native controls remain usable if the browser declines play().
      player.play().catch(() => {});
    } else {
      const src = autoplay(player.src, true);
      if (player.src !== src) player.src = src;
    }
  }

  // A list of claims can contain hundreds of timestamps. Load only the one
  // the reader selects and leave the original URL available in the caption.
  function passage(link) {
    const figure = document.createElement("figure");
    figure.className = "player";
    const frame = document.createElement("iframe");
    frame.src = autoplay(link.dataset.youtube, true);
    frame.title = "Video for " + link.textContent.trim();
    frame.allow = "autoplay; fullscreen; picture-in-picture";
    frame.referrerPolicy = "strict-origin-when-cross-origin";
    const caption = document.createElement("figcaption");
    const source = document.createElement("a");
    source.href = link.href;
    source.textContent = "Watch on YouTube";
    const close = document.createElement("button");
    close.type = "button";
    close.textContent = "Close video";
    close.onclick = () => {
      citation.remove();
      citation = active = null;
      link.focus();
    };
    caption.append(source, " · ", close);
    figure.append(frame, caption);
    const row = link.closest("tr");
    if (row) {
      citation = document.createElement("tr");
      const cell = citation.insertCell();
      cell.colSpan = Array.from(row.cells).reduce((n, c) => n + c.colSpan, 0);
      cell.append(figure);
      row.after(citation);
    } else {
      citation = figure;
      (link.closest("p, li, h2, h3, h4, blockquote") || link).after(figure);
    }
    return frame;
  }

  document.addEventListener("click", event => {
    const link = event.target.closest("a[data-play], a[data-youtube]");
    if (!link || event.defaultPrevented || event.button !== 0 || event.metaKey ||
        event.ctrlKey || event.shiftKey || event.altKey) return;

    const player = link.dataset.play && document.getElementById(link.dataset.play)?.querySelector("video, iframe");
    if (!player && !link.dataset.youtube) return;
    // file: pages cannot supply the HTTP referrer YouTube requires.
    if (location.protocol === "file:" && player?.tagName !== "VIDEO") {
      const source = player?.closest("figure").querySelector("a[href*='youtube.com/']");
      if (source) {
        event.preventDefault();
        source.click();
      }
      return;
    }
    event.preventDefault();
    citation?.remove();
    citation = null;
    show(player || passage(link));
  });
})();
