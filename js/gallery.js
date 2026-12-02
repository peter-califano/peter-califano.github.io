(function () {
  "use strict";

  var galleryEl = document.getElementById("gallery");
  var statusEl = document.querySelector(".gallery-status");
  var lightbox = document.getElementById("lightbox");
  var lightboxImage = document.getElementById("lightbox-image");
  var lightboxTitle = document.getElementById("lightbox-title");
  var lightboxMeta = document.getElementById("lightbox-meta");
  var lightboxDescription = document.getElementById("lightbox-description");
  var closeBtn = lightbox.querySelector(".lightbox-close");
  var prevBtn = lightbox.querySelector(".lightbox-nav.prev");
  var nextBtn = lightbox.querySelector(".lightbox-nav.next");

  var artworks = [];
  var currentIndex = -1;
  var lastFocusedThumb = null;
  var touchStartX = null;

  function metaLine(artwork) {
    var parts = [artwork.year, artwork.medium, artwork.size].filter(function (p) {
      return p && String(p).trim().length > 0;
    });
    return parts.join(" · ");
  }

  function renderGallery(data) {
    galleryEl.innerHTML = "";
    data.forEach(function (artwork, index) {
      var fig = document.createElement("figure");
      fig.className = "artwork";
      fig.setAttribute("role", "listitem");
      fig.setAttribute("tabindex", "0");
      fig.setAttribute("data-index", String(index));
      var displayTitle = artwork.title || "Untitled";
      fig.setAttribute("aria-label", "View details for " + displayTitle);

      var img = document.createElement("img");
      img.src = artwork.thumb;
      img.alt = artwork.alt || artwork.title || "Untitled artwork";
      img.loading = "lazy";
      img.decoding = "async";

      var caption = document.createElement("figcaption");
      var titleSpan = document.createElement("span");
      titleSpan.className = "artwork-title";
      titleSpan.textContent = displayTitle;
      caption.appendChild(titleSpan);
      if (artwork.year) {
        caption.appendChild(document.createTextNode(", " + artwork.year));
      }

      fig.appendChild(img);
      fig.appendChild(caption);

      fig.addEventListener("click", function () {
        openLightbox(index, fig);
      });
      fig.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          openLightbox(index, fig);
        }
      });

      galleryEl.appendChild(fig);
    });
  }

  function openLightbox(index, triggerEl) {
    currentIndex = index;
    lastFocusedThumb = triggerEl || null;
    updateLightboxContent();
    lightbox.hidden = false;
    document.body.style.overflow = "hidden";
    closeBtn.focus();
    document.addEventListener("keydown", onKeydown);
  }

  function closeLightbox() {
    lightbox.hidden = true;
    document.body.style.overflow = "";
    document.removeEventListener("keydown", onKeydown);
    if (lastFocusedThumb) {
      lastFocusedThumb.focus();
    }
  }

  function updateLightboxContent() {
    var artwork = artworks[currentIndex];
    if (!artwork) return;
    lightboxImage.src = artwork.image;
    lightboxImage.alt = artwork.alt || artwork.title || "Untitled artwork";
    lightboxTitle.textContent = artwork.title || "Untitled";
    lightboxMeta.textContent = metaLine(artwork);
    lightboxDescription.textContent = artwork.description || "";
    prevBtn.disabled = artworks.length <= 1;
    nextBtn.disabled = artworks.length <= 1;
  }

  function showPrev() {
    if (artworks.length === 0) return;
    currentIndex = (currentIndex - 1 + artworks.length) % artworks.length;
    updateLightboxContent();
  }

  function showNext() {
    if (artworks.length === 0) return;
    currentIndex = (currentIndex + 1) % artworks.length;
    updateLightboxContent();
  }

  function onKeydown(e) {
    if (e.key === "Escape") {
      closeLightbox();
    } else if (e.key === "ArrowLeft") {
      showPrev();
    } else if (e.key === "ArrowRight") {
      showNext();
    } else if (e.key === "Tab") {
      trapFocus(e);
    }
  }

  function trapFocus(e) {
    var focusable = lightbox.querySelectorAll("button:not(:disabled)");
    if (focusable.length === 0) return;
    var first = focusable[0];
    var last = focusable[focusable.length - 1];

    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  }

  closeBtn.addEventListener("click", closeLightbox);
  prevBtn.addEventListener("click", showPrev);
  nextBtn.addEventListener("click", showNext);

  lightbox.addEventListener("click", function (e) {
    if (e.target === lightbox) {
      closeLightbox();
    }
  });

  lightbox.addEventListener("touchstart", function (e) {
    touchStartX = e.changedTouches[0].clientX;
  }, { passive: true });

  lightbox.addEventListener("touchend", function (e) {
    if (touchStartX === null) return;
    var deltaX = e.changedTouches[0].clientX - touchStartX;
    var threshold = 40;
    if (deltaX > threshold) {
      showPrev();
    } else if (deltaX < -threshold) {
      showNext();
    }
    touchStartX = null;
  }, { passive: true });

  fetch("artworks.json")
    .then(function (res) {
      if (!res.ok) throw new Error("Failed to load artworks.json");
      return res.json();
    })
    .then(function (data) {
      artworks = Array.isArray(data) ? data : [];
      if (artworks.length === 0) {
        statusEl.textContent = "No artwork yet — add entries to artworks.json to populate the gallery.";
        return;
      }
      renderGallery(artworks);
    })
    .catch(function (err) {
      statusEl.textContent = "Could not load the gallery. Please try again later.";
      console.error(err);
    });
})();
