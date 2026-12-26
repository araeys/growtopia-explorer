/**
 * Daily Tracker: three practice missions a day and the events with a fixed date.
 * The missions are made by this app, they are not official Growtopia quests.
 */
(function(window) {
  'use strict';

  const CHALLENGE_POOL = [
    { title: 'Ancurin Laser Grid', itemId: 5666, targetAmount: 500, unit: 'blok', description: 'Farming santai, sekalian ngumpulin gems.' },
    { title: 'Splice Portcullis', itemId: 60, targetAmount: 150, unit: 'pohon', description: 'Siapin seed-nya dulu, baru gas satu world.' },
    { title: 'Selametin pasien', itemId: 1256, targetAmount: 5, unit: 'pasien', description: 'Mau latihan dulu? Ada di tab Surgery.' },
    { title: 'Panen Chandelier', itemId: 340, targetAmount: 200, unit: 'pohon', description: 'Abis panen langsung tanam lagi biar muter terus.' },
    { title: 'Kalahin villain', itemId: 2344, targetAmount: 3, unit: 'villain', description: 'Cari world yang lagi kena Crime Wave.' },
    { title: 'Tambang Obsidian', itemId: 5042, targetAmount: 400, unit: 'blok', description: 'Bawa pickaxe biar nggak pegel.' },
    { title: 'Mancing', itemId: 3000, targetAmount: 10, unit: 'ikan', description: 'Ikan apa aja boleh, yang penting dapet.' }
  ];

  /* startDay + days repeats every month, start + end happens once (month is 0-based).
     An event with neither has no date that can be worked out. */
  const CLASH_EVENTS = [
    {
      name: 'WinterFest 2026',
      itemId: 16582,
      start: [2026, 11, 17],
      end: [2026, 11, 31, 3],
      note: 'Kasih Winter Gift ke Growch buat ngebuka item WinterFest.'
    },
    {
      name: 'Night of the Comet',
      itemId: 2034,
      startDay: 28,
      days: 1,
      note: 'Cuma sehari tiap bulan. Komet jatuh, Comet Dust-nya rebutan.'
    },
    {
      name: 'The Grand Tournament',
      itemId: 4238,
      startDay: 7,
      days: 5,
      note: 'Daftarnya sehari sebelumnya, tanggal 6.'
    },
    {
      name: 'Carnival',
      itemId: 1906,
      note: 'Sekali tiap bulan, tapi tanggalnya pindah-pindah.'
    }
  ];

  const DAY_MS = 86400000;
  const EVENT_CALENDAR_URL = 'https://growtopiawiki.com/';

  class GTDailyChallenge {
    constructor() {
      this.timerInterval = null;
      this.savedProgress = {};
      this.loadProgress();
    }

    /* A Date whose local fields read as the time in New York, which is GT time. */
    getGrowtopiaTime() {
      return new Date(new Date().toLocaleString('en-US', { timeZone: 'America/New_York' }));
    }

    getTimeUntilReset() {
      const now = this.getGrowtopiaTime();
      const totalSec = 86400 - (now.getHours() * 3600 + now.getMinutes() * 60 + now.getSeconds());
      const pad = value => String(value).padStart(2, '0');
      return {
        hours: pad(Math.floor(totalSec / 3600)),
        minutes: pad(Math.floor(totalSec / 60) % 60),
        seconds: pad(totalSec % 60),
        totalSec
      };
    }

    getTodaysChallenges() {
      const now = this.getGrowtopiaTime();
      const dateKey = `${now.getFullYear()}-${now.getMonth() + 1}-${now.getDate()}`;
      const seed = now.getFullYear() * 1000 + (now.getMonth() + 1) * 50 + now.getDate();
      const challenges = [0, 1, 2].map(i => {
        const index = (seed + i * 2) % CHALLENGE_POOL.length;
        const challenge = CHALLENGE_POOL[index];
        const id = `${dateKey}_${index}`;
        const progress = Math.min(challenge.targetAmount, this.savedProgress[id] || 0);
        return { ...challenge, id, progress, isCompleted: progress >= challenge.targetAmount };
      });
      return { dateKey, challenges };
    }

    /* The next (or current) run of an event, or null once a one-time event is over. */
    getEventWindow(event, now = this.getGrowtopiaTime()) {
      if (event.start) {
        const end = new Date(...event.end);
        return now < end ? { start: new Date(...event.start), end } : null;
      }
      if (!event.startDay) return { start: null, end: null };
      const runIn = month => ({
        start: new Date(now.getFullYear(), month, event.startDay),
        end: new Date(now.getFullYear(), month, event.startDay + event.days)
      });
      const thisMonth = runIn(now.getMonth());
      return now < thisMonth.end ? thisMonth : runIn(now.getMonth() + 1);
    }

    loadProgress() {
      try {
        this.savedProgress = JSON.parse(localStorage.getItem('gt_dc_progress')) || {};
      } catch (_) {
        this.savedProgress = {};
      }
    }

    saveProgress(id, value) {
      const today = `${id.split('_')[0]}_`;
      this.savedProgress = Object.fromEntries(
        Object.entries(this.savedProgress).filter(([key]) => key.startsWith(today))
      );
      this.savedProgress[id] = value;
      try {
        localStorage.setItem('gt_dc_progress', JSON.stringify(this.savedProgress));
      } catch (_) {}
    }

    render(containerId = 'daily-challenge-container') {
      if (typeof document === 'undefined') return;
      const container = document.getElementById(containerId);
      if (!container) return;

      const { dateKey, challenges } = this.getTodaysChallenges();
      this.view = container;
      this.renderedDate = dateKey;
      const dayLabel = this.getGrowtopiaTime().toLocaleDateString('id-ID', { weekday: 'long', day: 'numeric', month: 'long' });

      container.innerHTML = `
        <section class="daily-block">
          <header class="section-head">
            <div>
              <h3>Misi ${dayLabel}</h3>
              <p class="muted">Dibikin app ini buat latihan, bukan quest resmi Growtopia.</p>
            </div>
            <p class="daily-reset">Ganti misi <strong data-countdown></strong> lagi</p>
          </header>
          <div class="mission-grid">${challenges.map(challenge => this.getMissionMarkup(challenge)).join('')}</div>
        </section>
        <section class="daily-block">
          <header class="section-head">
            <div>
              <h3>Event yang ketauan tanggalnya</h3>
              <p class="muted">Pake jam Growtopia, bukan jam di HP kamu.</p>
            </div>
            <a class="sp-btn sp-btn--quiet" href="${EVENT_CALENDAR_URL}" target="_blank" rel="noopener">
              Jadwal lengkap di wiki<i class="ico ico-external"></i>
            </a>
          </header>
          <ul class="event-list">${this.getEventsMarkup()}</ul>
        </section>
      `;
      window.paintItemSprites?.(container);
      container.querySelectorAll('.mission-card').forEach(card => this.bindMission(card));
      this.startCountdownTimer();
    }

    getMissionMarkup({ id, title, description, itemId, targetAmount, unit, progress }) {
      const step = Math.max(1, Math.round(targetAmount / 10));
      return `
        <article class="panel mission-card" data-id="${id}" data-unit="${unit}">
          <div class="mission-top">
            <canvas class="gt-sprite" data-item-id="${itemId}" width="32" height="32"></canvas>
            <div>
              <h4>${title}</h4>
              <p>${description}</p>
            </div>
          </div>
          <p class="mission-count"><strong></strong> <span></span></p>
          <div class="mission-controls">
            <button class="icon-btn" type="button" data-step="-${step}" aria-label="Kurangin ${step}"><i class="ico ico-minus"></i></button>
            <input type="range" min="0" max="${targetAmount}" value="${progress}" aria-label="Progress ${title}">
            <button class="icon-btn" type="button" data-step="${step}" aria-label="Tambah ${step}"><i class="ico ico-plus"></i></button>
          </div>
        </article>
      `;
    }

    getEventsMarkup() {
      const now = this.getGrowtopiaTime();
      const formatDay = date => date.toLocaleDateString('id-ID', { day: 'numeric', month: 'short' });
      return CLASH_EVENTS
        .map(event => ({ ...event, window: this.getEventWindow(event, now) }))
        .filter(event => event.window)
        .sort((a, b) => (a.window.start || Infinity) - (b.window.start || Infinity))
        .map(({ name, itemId, note, window: { start, end } }) => {
          const isActive = start && now >= start;
          const lastDay = end && new Date(end - 1);
          const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
          const daysLeft = start && Math.round((start - today) / DAY_MS);
          const dates = !start
            ? 'Cek jadwal'
            : formatDay(start) === formatDay(lastDay) ? formatDay(start) : `${formatDay(start)} sampe ${formatDay(lastDay)}`;
          const status = !start ? 'Tanggalnya berubah' : isActive ? 'Lagi jalan' : daysLeft === 1 ? 'Besok' : `${daysLeft} hari lagi`;
          return `
            <li class="event-row ${isActive ? 'is-active' : ''}">
              <canvas class="gt-sprite" data-item-id="${itemId}" width="32" height="32"></canvas>
              <div class="event-text"><h4>${name}</h4><p>${note}</p></div>
              <p class="event-when"><strong>${dates}</strong><span>${status}</span></p>
            </li>
          `;
        })
        .join('');
    }

    bindMission(card) {
      const slider = card.querySelector('input');
      const save = value => {
        slider.value = value; // the slider keeps it between 0 and the target
        this.saveProgress(card.dataset.id, Number(slider.value));
        this.paintMission(card);
      };
      slider.addEventListener('input', () => save(slider.value));
      card.querySelectorAll('[data-step]').forEach(button => {
        button.addEventListener('click', () => save(Number(slider.value) + Number(button.dataset.step)));
      });
      this.paintMission(card);
    }

    paintMission(card) {
      const slider = card.querySelector('input');
      const isDone = slider.value === slider.max;
      card.classList.toggle('is-done', isDone);
      card.querySelector('.mission-count strong').textContent = Number(slider.value).toLocaleString('id-ID');
      card.querySelector('.mission-count span').textContent = isDone
        ? `${card.dataset.unit}, beres!`
        : `dari ${Number(slider.max).toLocaleString('id-ID')} ${card.dataset.unit}`;
      const [minus, plus] = card.querySelectorAll('[data-step]');
      minus.disabled = slider.value === '0';
      plus.disabled = isDone;
    }

    startCountdownTimer() {
      this.leave();
      const update = () => {
        if (this.getTodaysChallenges().dateKey !== this.renderedDate) {
          this.render(this.view.id); // a new Growtopia day started
          return;
        }
        const { hours, minutes, seconds } = this.getTimeUntilReset();
        this.view.querySelector('[data-countdown]').textContent = `${hours}:${minutes}:${seconds}`;
      };
      this.timerInterval = setInterval(update, 1000);
      update();
    }

    leave() {
      clearInterval(this.timerInterval);
      this.timerInterval = null;
    }
  }

  window.GTDailyChallenge = new GTDailyChallenge();
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { GTDailyChallenge, CHALLENGE_POOL, CLASH_EVENTS };
  }
})(typeof window !== 'undefined' ? window : globalThis);
