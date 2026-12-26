/**
 * News & Status: players online, World of the Day, the Growtopia clock and news.
 * Only shows what the official status page answers, never a made-up number.
 */
(function(window) {
  'use strict';

  const STATUS_URL = 'https://www.growtopiagame.com/detail';
  const STATUS_ENDPOINTS = [
    '/api/gt-detail',
    'https://growtopia-explorer.vercel.app/api/gt-detail',
    `https://api.allorigins.win/get?url=${encodeURIComponent(STATUS_URL)}`
  ];
  const POLL_MS = 30000;
  const MAX_POLL_MS = 300000;

  const NEWS = [
    {
      title: 'WinterFest 2026',
      badge: 'Event',
      date: '17 Des 2026',
      text: 'Kasih Winter Gift ke Growch di GROWCH1 atau GROWCH2 buat ngebuka item dan resep yang cuma ada pas WinterFest.',
      source: 'Growtopia Wiki',
      url: 'https://growtopiawiki.com/w/Update:WinterFest'
    },
    {
      title: 'Growtopia udah nggak ada di Steam',
      badge: 'Penting',
      date: '1 Des 2026',
      text: 'Ubisoft Connect juga ikut ditutup. Di PC, mainnya sekarang lewat aplikasi dari situs resminya.',
      source: 'Delisted Games',
      url: 'https://delistedgames.com/after-leaving-consoles-in-2020-ubisofts-growtopia-will-be-delisted-from-pc-storefronts-on-december-1st/'
    },
    {
      title: 'Grow Pass Desember: Majestic Wings',
      badge: 'Item',
      date: '1 Des 2026',
      text: 'Item of the Season-nya Majestic Wings, versi Royal-nya Royal Majestic Wings.',
      source: 'Growtopia di X',
      url: 'https://x.com/growtopiagame/status/2127825061440573633'
    }
  ];

  /* Shown until the status page sends a newer list. */
  const VIDEOS = [
    { id: 'TkMVmdA2CIw', title: 'Halloween Special featuring 3volv3 & Pharaohboi!', published: '2025-10-30' },
    { id: 'hxN3DkJqdvY', title: 'PAW Special Livestream Hosted by Miu!', published: '2025-09-25' },
    { id: 'fTKShfSgSkE', title: 'Pet Battle Royale Finals 2025', published: '2025-08-22' },
    { id: 'OvVK9MWsHHY', title: 'Pet Battle Royale 2025 Championships', published: '2025-07-19' }
  ];

  const STAFF = [
    { name: '@Seth', role: 'Pembuat Growtopia' },
    { name: '@Hamumu', role: 'Pembuat Growtopia' },
    { name: '@Misthero', role: 'Developer' },
    { name: '@Meow', role: 'Developer' },
    { name: '@Solorlz', role: 'Community Manager' },
    { name: '@JackBowe', role: 'Community Manager' },
    { name: '@Zodiac', role: 'Moderator' },
    { name: '@Cuckers', role: 'Moderator' },
    { name: '@Airplaneguy', role: 'Guardian' },
    { name: '@TechnoGamer', role: 'Guardian' }
  ];

  const escapeText = value => String(value).replace(/[&<>"']/g, char => `&#${char.charCodeAt(0)};`);
  const formatDate = value => new Date(value).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' });
  const pad = value => String(value).padStart(2, '0');

  class GTNewsStatus {
    constructor() {
      this.onlineUsers = null;
      this.statusState = 'connecting'; // 'connecting' | 'online' | 'unknown'
      this.wotd = null; // { name, image }
      this.newsList = NEWS;
      this.videos = VIDEOS;
      this.staffList = STAFF;
      this.lastSyncTime = null;
      this.failureCount = 0;
      this.pollTimer = null;
      this.clockInterval = null;
      this.isSyncing = false;
    }

    getGTTimeData() {
      const now = new Date(new Date().toLocaleString('en-US', { timeZone: 'America/New_York' }));
      const passed = now.getHours() * 3600 + now.getMinutes() * 60 + now.getSeconds();
      const left = 86400 - passed;
      return {
        timeString: [now.getHours(), now.getMinutes(), now.getSeconds()].map(pad).join(':'),
        dateString: now.toLocaleDateString('id-ID', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }),
        countdownString: `${Math.floor(left / 3600)} jam ${Math.floor(left / 60) % 60} menit`,
        dayProgress: passed / 86400
      };
    }

    async requestStatus(endpoint) {
      const response = await fetch(endpoint, { cache: 'no-store', signal: AbortSignal.timeout(8000) });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const body = await response.json();
      const data = typeof body.contents === 'string' ? JSON.parse(body.contents) : body; // allorigins wraps it
      if (!Number(data.online_user) && !data.world_day_images) throw new Error('Empty status');
      return data;
    }

    async fetchStatus() {
      if (this.isSyncing) return null;
      this.isSyncing = true;
      let data = null;
      for (const endpoint of STATUS_ENDPOINTS) {
        data = await this.requestStatus(endpoint).catch(() => null);
        if (data) break;
      }
      this.isSyncing = false;

      if (data) {
        this.failureCount = 0;
        this.lastSyncTime = new Date();
        this.readStatus(data);
      } else {
        this.failureCount += 1;
      }
      if (!Number(data?.online_user)) {
        this.onlineUsers = null;
        this.statusState = 'unknown';
      }
      this.updateUI();
      return data;
    }

    readStatus(data) {
      if (Number(data.online_user)) {
        this.onlineUsers = Number(data.online_user);
        this.statusState = 'online';
      }
      const image = data.world_day_images?.full_size || '';
      const [, name] = image.match(/^https:\/\/www\.growtopiagame\.com\/worlds\/([a-z0-9]+)\.png$/i) || [];
      if (name) this.wotd = { name: name.toUpperCase(), image };
      const videos = (data.latest_videos || []).filter(({ id }) => /^[\w-]{11}$/.test(id));
      if (videos.length) this.videos = videos.slice(0, 4);
    }

    render(containerId = 'gt-news-container') {
      if (typeof document === 'undefined') return;
      const container = document.getElementById(containerId);
      if (!container) return;
      if (container === this.view) {
        this.updateUI();
        return;
      }
      this.view = container;

      container.innerHTML = `
        <div class="news-top">
          <section class="panel wotd">
            <header class="panel-head">
              <h3>World of the Day</h3>
              <button class="sp-btn sp-btn--small" type="button" data-wotd-open hidden><i class="ico ico-map"></i>Buka di Render World</button>
            </header>
            <div class="wotd-frame"></div>
          </section>
          <section class="panel news-live">
            <div data-server>
              <h3>Server</h3>
              <p class="news-number" data-online></p>
              <p class="muted" data-online-note></p>
              <button class="sp-btn sp-btn--small" type="button" data-status-refresh><i class="ico ico-reset"></i>Cek lagi</button>
            </div>
            <div>
              <h3>Jam Growtopia</h3>
              <p class="news-number" data-clock></p>
              <p class="muted" data-clock-date></p>
              <div class="day-bar"><i></i></div>
              <p class="muted">Ganti hari <strong data-clock-left></strong> lagi</p>
            </div>
          </section>
          <section class="panel news-latest">
            <h3>Kabar terakhir</h3>
            ${this.newsList.map(({ title, badge, date, text, source, url }) => `
              <article class="news-item">
                <p class="news-meta"><strong>${badge}</strong>${date}</p>
                <h4>${title}</h4>
                <p>${text} <a href="${url}" target="_blank" rel="noopener">${source}</a></p>
              </article>
            `).join('')}
          </section>
        </div>

        <section class="news-block">
          <header class="section-head">
            <div>
              <h3>Video resmi</h3>
              <p class="muted">Mau ikut Video of the Week? Durasinya 1 sampe 30 menit, kirimnya lewat Discord resmi. Hadiahnya Growie Award sama 20 Growtoken.</p>
            </div>
            <a class="sp-btn sp-btn--quiet" href="https://ubisoft-mobile.helpshift.com/hc/en/26-growtopia/faq/932-video-of-the-week-for-growtopia/" target="_blank" rel="noopener">Aturan VOTW<i class="ico ico-external"></i></a>
          </header>
          <div class="video-grid"></div>
        </section>

        <section class="news-block">
          <header class="section-head">
            <div>
              <h3>Staff yang dikenal</h3>
              <p class="muted">Catatan manual, belum dicek ke sumber resmi. Yang paling bener ketik <code>/mods</code> di dalem game.</p>
            </div>
          </header>
          <ul class="staff-list">
            ${this.staffList.map(({ name, role }) => `<li><strong>${name}</strong><span>${role}</span></li>`).join('')}
          </ul>
        </section>
      `;

      container.querySelector('[data-status-refresh]').addEventListener('click', () => this.refreshNow());
      container.querySelector('[data-wotd-open]').addEventListener('click', () => {
        window.GTWorldRenderViewer.loadWorld(this.wotd.name);
        window.switchTab('renderworld');
      });
      container.querySelector('.video-grid').addEventListener('click', event => {
        const button = event.target.closest('[data-video]');
        if (button) this.playVideo(button);
      });
      this.updateUI();
    }

    updateUI() {
      if (typeof document === 'undefined') return;
      const count = this.onlineUsers?.toLocaleString('en-US');
      const syncedAt = this.lastSyncTime?.toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' });

      const badge = document.getElementById('gt-live-online-badge');
      if (badge) {
        badge.dataset.state = this.statusState;
        badge.querySelector('strong').textContent = {
          online: `${count} online`,
          connecting: 'Nyambungin',
          unknown: 'Status nggak kebaca'
        }[this.statusState];
        badge.title = 'Klik buat cek lagi';
      }
      this.updateClockUI();
      if (!this.view) return;

      const find = selector => this.view.querySelector(selector);
      find('[data-server]').dataset.state = this.statusState;
      find('[data-online]').textContent = { online: count, connecting: 'Nyambungin', unknown: 'Nggak kebaca' }[this.statusState];
      find('[data-online-note]').textContent = {
        online: `pemain lagi online, dicek jam ${syncedAt}`,
        connecting: 'Lagi nanya ke situs resminya.',
        unknown: 'Situs resminya nolak dibaca dari sini. Belum tentu servernya mati, coba cek langsung di game.'
      }[this.statusState];
      this.paintWotd();
      this.paintVideos();
    }

    paintWotd() {
      const frame = this.view.querySelector('.wotd-frame');
      this.view.querySelector('[data-wotd-open]').hidden = !this.wotd;
      if (!this.wotd) {
        frame.dataset.world = '';
        frame.innerHTML = `<p class="render-loading">${this.statusState === 'connecting' ? 'Ngambil world hari ini' : 'World hari ini belum bisa diambil'}</p>`;
        return;
      }
      if (frame.dataset.world === this.wotd.name) return;
      frame.dataset.world = this.wotd.name;
      frame.innerHTML = `
        <img src="${this.wotd.image}" alt="World ${this.wotd.name}">
        <p>${this.wotd.name}</p>`;
    }

    paintVideos() {
      const grid = this.view.querySelector('.video-grid');
      const key = this.videos.map(({ id }) => id).join();
      if (grid.dataset.videos === key) return; // keeps a playing video alive
      grid.dataset.videos = key;
      grid.innerHTML = this.videos.map(({ id, title, published }) => `
        <article class="video-card">
          <button class="video-frame" type="button" data-video="${id}" aria-label="Puter ${escapeText(title)}">
            <img src="https://i.ytimg.com/vi/${id}/mqdefault.jpg" alt="" width="320" height="180" loading="lazy">
            <span><i class="ico ico-play"></i></span>
          </button>
          <h4>${escapeText(title)}</h4>
          <p class="muted">${published ? formatDate(published) : 'Growtopia Official'}</p>
        </article>
      `).join('');
    }

    /* YouTube only loads after a click, four players at once are heavy. */
    playVideo(button) {
      const player = document.createElement('iframe');
      player.className = 'video-frame';
      player.src = `https://www.youtube-nocookie.com/embed/${button.dataset.video}?autoplay=1&rel=0`;
      player.title = button.getAttribute('aria-label');
      player.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
      button.replaceWith(player);
    }

    /* A playing video would keep talking on the next page. */
    leave() {
      const grid = this.view?.querySelector('.video-grid');
      if (grid?.querySelector('iframe')) {
        grid.dataset.videos = '';
        this.paintVideos();
      }
    }

    updateClockUI() {
      const { timeString, dateString, countdownString, dayProgress } = this.getGTTimeData();
      const headerClock = document.getElementById('gt-header-time-val');
      if (headerClock) headerClock.textContent = timeString;
      if (!this.view?.offsetParent) return;
      const find = selector => this.view.querySelector(selector);
      find('[data-clock]').textContent = timeString;
      find('[data-clock-date]').textContent = dateString;
      find('[data-clock-left]').textContent = countdownString;
      find('.day-bar i').style.transform = `scaleX(${dayProgress})`;
    }

    refreshNow() {
      this.statusState = 'connecting';
      this.updateUI();
      this.failureCount = 0;
      this.poll();
    }

    /* Asks every 30 seconds, slower while it keeps failing, and never in a hidden tab. */
    async poll() {
      clearTimeout(this.pollTimer);
      if (!document.hidden) await this.fetchStatus();
      clearTimeout(this.pollTimer);
      this.pollTimer = setTimeout(() => this.poll(), Math.min(MAX_POLL_MS, POLL_MS * 2 ** this.failureCount));
    }

    startLivePolling() {
      if (typeof document === 'undefined') return;
      clearInterval(this.clockInterval);
      this.clockInterval = setInterval(() => this.updateClockUI(), 1000);
      this.updateUI();
      document.getElementById('gt-live-online-badge')?.addEventListener('click', () => this.refreshNow());
      document.addEventListener('visibilitychange', () => {
        if (!document.hidden) this.poll();
      });
      this.poll();
    }
  }

  window.GTNewsStatus = new GTNewsStatus();
  window.GTNewsStatus.startLivePolling();
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { GTNewsStatus };
  }
})(typeof window !== 'undefined' ? window : globalThis);
