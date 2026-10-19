import { ARCHITECTURAL_PROJECT } from "../core/ArchitecturalSpecs.js";

/**
 * Photorealistic Room Tour Manager
 * Allows immersive room inspection using the high-resolution architectural renders.
 */
export class PanoramaTour {
  constructor(containerElement, onRoomSelectCallback) {
    this.container = containerElement;
    this.onRoomSelect = onRoomSelectCallback;
    this.currentRoom = null;
    this.isOpen = false;

    this.initDOM();
  }

  initDOM() {
    this.modal = document.createElement("div");
    this.modal.id = "roomTourModal";
    this.modal.className = "room-tour-modal hidden";
    this.modal.innerHTML = `
      <div class="tour-backdrop"></div>
      <div class="tour-content">
        <div class="tour-header">
          <div class="tour-title-wrap">
            <span class="tour-badge">PHOTO WALKTHROUGH</span>
            <h2 id="tourRoomTitle">Room Name</h2>
            <p id="tourRoomDimensions" class="tour-dims">10'0\" x 15'6\" (155 sq.ft)</p>
          </div>
          <button id="tourCloseBtn" class="tour-close-btn" title="Exit Tour">✕</button>
        </div>

        <div class="tour-viewport-container">
          <div class="tour-image-wrap" id="tourImageWrap">
            <img id="tourImage" src="" alt="Architectural Render" />
            <div class="tour-drag-hint">
              <span class="drag-icon">↔</span> Drag or swipe to inspect architectural details
            </div>
          </div>
        </div>

        <div class="tour-footer">
          <div class="tour-room-specs" id="tourRoomSpecs">
            <!-- Features populated dynamically -->
          </div>
          <div class="tour-nav-strip" id="tourNavStrip">
            <!-- Room thumbnails populated dynamically -->
          </div>
        </div>
      </div>
    `;

    document.body.appendChild(this.modal);

    document.getElementById("tourCloseBtn").addEventListener("click", () => this.close());
    this.modal.querySelector(".tour-backdrop").addEventListener("click", () => this.close());

    // Setup panoramic mouse drag for the photo
    const wrap = document.getElementById("tourImageWrap");
    let isDown = false;
    let startX = 0;
    let scrollLeft = 0;

    wrap.addEventListener("mousedown", (e) => {
      isDown = true;
      wrap.classList.add("dragging");
      startX = e.pageX - wrap.offsetLeft;
      scrollLeft = wrap.scrollLeft;
    });
    wrap.addEventListener("mouseleave", () => {
      isDown = false;
      wrap.classList.remove("dragging");
    });
    wrap.addEventListener("mouseup", () => {
      isDown = false;
      wrap.classList.remove("dragging");
    });
    wrap.addEventListener("mousemove", (e) => {
      if (!isDown) return;
      e.preventDefault();
      const x = e.pageX - wrap.offsetLeft;
      const walk = (x - startX) * 1.5;
      wrap.scrollLeft = scrollLeft - walk;
    });

    this.renderNavStrip();
  }

  renderNavStrip() {
    const strip = document.getElementById("tourNavStrip");
    strip.innerHTML = "";

    ARCHITECTURAL_PROJECT.rooms.forEach(room => {
      const btn = document.createElement("button");
      btn.className = "tour-strip-card";
      btn.innerHTML = `
        <img src="${room.photo}" alt="${room.name}" />
        <div class="strip-card-label">
          <span class="num">${room.number}</span>
          <span class="name">${room.name.split("/")[0]}</span>
        </div>
      `;
      btn.addEventListener("click", () => {
        this.openRoom(room);
        if (this.onRoomSelect) this.onRoomSelect(room);
      });
      strip.appendChild(btn);
    });
  }

  openRoom(room) {
    this.currentRoom = room;
    this.isOpen = true;
    this.modal.classList.remove("hidden");

    document.getElementById("tourRoomTitle").textContent = `${room.number}. ${room.name}`;
    document.getElementById("tourRoomDimensions").textContent = `${room.dimensionsFt} (${room.areaSqFt} sq.ft / ${(room.areaSqFt * 0.0929).toFixed(1)} m²)`;

    const img = document.getElementById("tourImage");
    img.src = room.photo;

    const specs = document.getElementById("tourRoomSpecs");
    specs.innerHTML = `
      <div class="spec-desc">${room.description}</div>
      <div class="spec-tags">
        ${room.features.map(f => `<span class="spec-tag">✓ ${f}</span>`).join("")}
      </div>
    `;

    // Center image scroll
    const wrap = document.getElementById("tourImageWrap");
    setTimeout(() => {
      wrap.scrollLeft = (img.naturalWidth - wrap.clientWidth) / 2;
    }, 50);
  }

  close() {
    this.isOpen = false;
    this.modal.classList.add("hidden");
  }
}