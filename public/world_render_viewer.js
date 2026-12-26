/**
 * Render World: shows the photo a world gets when somebody types /renderworld in it.
 */
(function(window) {
  'use strict';

  const RENDER_ROOT = 'https://s3.amazonaws.com/world.growtopiagame.com/';
  const POPULAR_WORLDS = ['START', 'BUYGHC', 'SET', 'TRADE', 'GROWTOPIA', 'PARKOUR', 'HOSPITAL', 'SURGERY'];
  const ZOOM_STEPS = [0.1, 0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4];

  class GTWorldRenderViewer {
    constructor() {
      this.setWorld('start');
      this.zoom = null; // null fits the whole world in the frame
      this.state = 'idle'; // 'idle' | 'loading' | 'ready' | 'missing'
      this.loadToken = 0;
    }

    setWorld(name) {
      this.currentWorld = name.toUpperCase();
      this.imageUrl = `${RENDER_ROOT}${name}.png`;
    }

    loadWorld(worldName) {
      const name = String(worldName || '').toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 24);
      if (!name) return;
      this.setWorld(name);
      this.zoom = null;
      this.state = 'loading';
      this.refresh();
      if (typeof Image === 'undefined') return;

      const token = ++this.loadToken;
      const image = new Image();
      const settle = state => {
        if (token !== this.loadToken) return; // another world was picked meanwhile
        this.state = state;
        this.refresh();
      };
      image.alt = `Render world ${this.currentWorld}`;
      image.onload = () => settle('ready');
      image.onerror = () => settle('missing');
      image.src = this.imageUrl;
      this.image = image;
    }

    render(containerId = 'renderworld-container') {
      if (typeof document === 'undefined') return;
      const container = document.getElementById(containerId);
      if (!container) return;
      if (container === this.view) {
        this.applyZoom(); // the window may have changed size while this page was hidden
        return;
      }
      this.view = container;

      container.innerHTML = `
        <form class="browse-bar" data-render-form>
          <div class="browse-row">
            <div class="search-field">
              <i class="ico ico-search"></i>
              <input type="text" name="world" maxlength="24" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="Nama world, misal START" aria-label="Nama world">
            </div>
            <button class="sp-btn sp-btn--primary" type="submit">Liat world</button>
          </div>
          <div class="category-pills">
            ${POPULAR_WORLDS.map(world => `<button class="pill" type="button" data-world="${world}">${world}</button>`).join('')}
          </div>
        </form>
        <section class="panel render-stage">
          <header class="panel-head">
            <div>
              <h3 data-render-title></h3>
              <p class="muted" data-render-size></p>
            </div>
            <div class="zoom-controls-bar">
              <button class="icon-btn" type="button" data-zoom="-1" aria-label="Kecilin"><i class="ico ico-minus"></i></button>
              <button class="zoom-level" type="button" data-zoom="0" title="Paskan ke layar"></button>
              <button class="icon-btn" type="button" data-zoom="1" aria-label="Gedein"><i class="ico ico-plus"></i></button>
            </div>
          </header>
          <div class="render-viewport" tabindex="0" aria-label="Foto world"></div>
          <footer class="render-actions">
            <p class="muted">Ini foto terakhir pas ada yang ngetik <code>/renderworld</code>, jadi isinya bisa udah lama.</p>
            <button class="sp-btn" type="button" data-render-save><i class="ico ico-download"></i>Simpen PNG</button>
            <button class="sp-btn" type="button" data-render-plan><i class="ico ico-map"></i>Buka di World Planner</button>
          </footer>
        </section>
      `;

      const find = selector => container.querySelector(selector);
      find('form').addEventListener('submit', event => {
        event.preventDefault();
        this.loadWorld(event.target.elements.world.value);
      });
      container.querySelectorAll('[data-world]').forEach(pill => {
        pill.addEventListener('click', () => this.loadWorld(pill.dataset.world));
      });
      container.querySelectorAll('[data-zoom]').forEach(button => {
        button.addEventListener('click', () => this.stepZoom(Number(button.dataset.zoom)));
      });
      find('[data-render-save]').addEventListener('click', event => {
        window.runButtonTask(event.currentTarget, () => this.saveImage());
      });
      find('[data-render-plan]').addEventListener('click', () => this.importToWorldPlanner());
      window.addEventListener('resize', () => this.applyZoom());

      if (this.state === 'idle') this.loadWorld(this.currentWorld);
      else this.refresh();
    }

    refresh() {
      if (!this.view) return;
      const find = selector => this.view.querySelector(selector);
      const isReady = this.state === 'ready';
      const viewport = find('.render-viewport');

      find('input').value = this.currentWorld;
      find('[data-render-title]').textContent = this.currentWorld;
      find('[data-render-size]').textContent = isReady
        ? `${this.image.naturalWidth} × ${this.image.naturalHeight} px`
        : this.state === 'loading' ? 'Lagi diambil' : 'Belum ada foto';
      this.view.querySelectorAll('[data-world]').forEach(pill => {
        pill.setAttribute('aria-pressed', String(pill.dataset.world === this.currentWorld));
      });
      this.view.querySelectorAll('[data-zoom], [data-render-save], [data-render-plan]').forEach(button => {
        button.disabled = !isReady;
      });

      viewport.dataset.state = this.state;
      if (isReady) {
        viewport.replaceChildren(this.image);
      } else if (this.state === 'loading') {
        viewport.innerHTML = '<p class="render-loading" role="status">Ngambil foto world-nya</p>';
      } else {
        viewport.innerHTML = `
          <div class="empty-state" role="status">
            <canvas class="gt-sprite" data-item-id="3802" width="32" height="32"></canvas>
            <h3>${this.currentWorld} belum punya foto</h3>
            <p>Masuk ke world-nya di game, ketik <code>/renderworld</code>, terus coba lagi di sini.</p>
          </div>`;
        window.paintItemSprites?.(viewport);
      }
      this.applyZoom();
    }

    getFitZoom() {
      const { clientWidth, clientHeight } = this.view.querySelector('.render-viewport');
      const { naturalWidth, naturalHeight } = this.image;
      return Math.min(1, clientWidth / naturalWidth, clientHeight / naturalHeight);
    }

    stepZoom(direction) {
      const viewport = this.view.querySelector('.render-viewport');
      const current = this.zoom || this.getFitZoom();
      const center = {
        x: (viewport.scrollLeft + viewport.clientWidth / 2) / current,
        y: (viewport.scrollTop + viewport.clientHeight / 2) / current
      };
      if (direction === 0) this.zoom = null;
      if (direction > 0) this.zoom = ZOOM_STEPS.find(step => step > current + 0.001) || current;
      if (direction < 0) {
        const smaller = ZOOM_STEPS.filter(step => step < current - 0.001).pop();
        this.zoom = smaller && smaller > this.getFitZoom() ? smaller : null;
      }
      this.applyZoom();
      const zoom = this.zoom || this.getFitZoom();
      viewport.scrollTo(center.x * zoom - viewport.clientWidth / 2, center.y * zoom - viewport.clientHeight / 2);
    }

    applyZoom() {
      if (!this.view) return;
      const label = this.view.querySelector('.zoom-level');
      if (this.state !== 'ready' || !this.view.offsetParent) {
        if (this.state !== 'ready') label.textContent = 'Pas';
        return;
      }
      const zoom = this.zoom || this.getFitZoom();
      this.image.style.width = `${Math.floor(this.image.naturalWidth * zoom)}px`;
      this.image.style.imageRendering = zoom < 1 ? 'auto' : 'pixelated';
      label.textContent = this.zoom ? `${Math.round(zoom * 100)}%` : `Pas ${Math.round(zoom * 100)}%`;
    }

    /* The image server sends no CORS headers, so the file comes through our own proxy. */
    async saveImage() {
      const world = this.currentWorld.toLowerCase();
      try {
        const response = await fetch(`/api/render-proxy?world=${world}`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        window.saveBlob(await response.blob(), `${world}_render.png`);
      } catch (_) {
        window.open(this.imageUrl, '_blank', 'noopener');
        window.showAvatarToast('Nggak bisa disimpen langsung. Gambarnya aku buka di tab baru.', null, true);
      }
    }

    importToWorldPlanner() {
      try {
        localStorage.setItem('gt_planner_import_render', JSON.stringify({
          worldName: this.currentWorld,
          imageUrl: this.imageUrl,
          timestamp: Date.now()
        }));
      } catch (_) {}
      window.open(`world.html?import_world=${encodeURIComponent(this.currentWorld)}`, '_blank');
    }
  }

  window.GTWorldRenderViewer = new GTWorldRenderViewer();
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { GTWorldRenderViewer, POPULAR_WORLDS };
  }
})(typeof window !== 'undefined' ? window : globalThis);
