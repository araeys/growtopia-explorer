/**
 * Surgery Simulator: a practice table for Growtopia surgery.
 * The rules are a simplified version of the game, made for this app.
 */
(function(window) {
  'use strict';

  /* itemId is the real tool in the game, its sprite is used as the icon. */
  const SURGERY_TOOLS = [
    { id: 'sponge', name: 'Sponge', itemId: 1258, key: '1', desc: 'Nyerap darah' },
    { id: 'scalpel', name: 'Scalpel', itemId: 1260, key: '2', desc: 'Bikin sayatan' },
    { id: 'anesthetic', name: 'Anesthetic', itemId: 1262, key: '3', desc: 'Bikin pasien tidur' },
    { id: 'antibiotic', name: 'Antibiotics', itemId: 1266, key: '4', desc: 'Nurunin demam' },
    { id: 'stitches', name: 'Stitches', itemId: 1270, key: '5', desc: 'Nutup sayatan' },
    { id: 'defibrillator', name: 'Defibrillator', itemId: 4312, key: '6', desc: 'Nyalain jantung lagi' },
    { id: 'pins', name: 'Pins', itemId: 4308, key: '7', desc: 'Nyambung tulang' },
    { id: 'transfusion', name: 'Transfusion', itemId: 4310, key: '8', desc: 'Nenangin detak jantung' },
    { id: 'ultrasound', name: 'Ultrasound', itemId: 4316, key: '9', desc: 'Nyari sumber penyakit' },
    { id: 'clamp', name: 'Clamp', itemId: 4314, key: '0', desc: 'Nyetop darah total' },
    { id: 'labkit', name: 'Lab Kit', itemId: 4318, key: 'L', desc: 'Bikin antibiotik 2x manjur' }
  ];

  const SURGERY_DIAGNOSES = [
    {
      name: 'Usus buntu parah',
      requiredIncisions: 3,
      requiresFix: 'usus buntunya udah diangkat',
      startTemp: 102.1
    },
    {
      name: 'Tulang paha patah dua',
      requiredIncisions: 2,
      brokenBones: 2,
      requiresFix: 'tulangnya udah nyambung',
      startTemp: 99.1
    },
    {
      name: 'Serangan jantung',
      requiredIncisions: 4,
      requiresFix: 'jalur darahnya udah lancar lagi',
      startTemp: 99.1
    },
    {
      name: 'Parasit alien',
      requiredIncisions: 3,
      requiresScan: true,
      requiresFix: 'parasitnya udah dikeluarin',
      startTemp: 104.6
    },
    {
      name: 'Batu ginjal',
      requiredIncisions: 2,
      requiresFix: 'batunya udah diangkat',
      startTemp: 99.1
    }
  ];

  const PATIENT_NAMES = ['Budi', 'Sari', 'Growch', 'Joko', 'Mas Dirt', 'Bu Lava', 'Kak Pepper'];
  const ANESTHESIA_SECONDS = 18;
  const ARREST_SECONDS = 10;
  const NORMAL_TEMP = 98.6;
  const HIGH_FEVER = 102;
  const NEW_STATS = { completed: 0, failed: 0, skillLevel: 1, xp: 0 };

  const STATUS_LABELS = {
    'Awake': 'Sadar',
    'Anesthetized': 'Tidur',
    'Waking Up': 'Mau bangun',
    'Cardiac Arrest': 'Jantung berhenti'
  };

  class GTSurgerySimulator {
    constructor() {
      this.active = false;
      this.patient = null;
      this.result = null; // 'won' | 'lost' once the operation is over
      this.stats = { ...NEW_STATS };
      this.log = [];
      this.timer = null;
      this.view = null;
      this.loadStats();
    }

    loadStats() {
      try {
        this.stats = { ...NEW_STATS, ...JSON.parse(localStorage.getItem('gt_surge_stats')) };
      } catch (_) {
        this.stats = { ...NEW_STATS };
      }
    }

    saveStats() {
      try {
        localStorage.setItem('gt_surge_stats', JSON.stringify(this.stats));
      } catch (_) {}
    }

    startNewSurgery() {
      const diagnosis = SURGERY_DIAGNOSES[Math.floor(Math.random() * SURGERY_DIAGNOSES.length)];
      this.active = true;
      this.result = null;
      this.patient = {
        name: PATIENT_NAMES[Math.floor(Math.random() * PATIENT_NAMES.length)],
        diagnosis,
        pulse: 75,
        temp: diagnosis.startTemp,
        status: 'Awake',
        anesthesiaDuration: 0,
        arrestCountdown: 0,
        bleeding: 0, // 0 to 5
        incisions: 0,
        fixed: false,
        scanned: !diagnosis.requiresScan,
        labDone: false,
        brokenBones: diagnosis.brokenBones || 0,
        bonesFixed: 0,
        timeElapsed: 0
      };
      this.log = [];
      this.addLog(`${this.patient.name} masuk ruang operasi: ${diagnosis.name.toLowerCase()}.`);
      this.playSfx('switch', 1, 0.4);
      this.updateAdvisor();
      this.render();
      this.startLoop();
    }

    startLoop() {
      this.stopLoop();
      this.timer = setInterval(() => this.tick(), 1000);
      this.timer.unref?.(); // Node only: tests should be able to finish
    }

    stopLoop() {
      clearInterval(this.timer);
      this.timer = null;
    }

    /* The operation waits while another page is open. */
    leave() {
      this.stopLoop();
    }

    tick() {
      const p = this.patient;
      if (!this.active || !p) return;
      p.timeElapsed += 1;

      if (p.status === 'Cardiac Arrest') {
        p.arrestCountdown -= 1;
        if (p.arrestCountdown <= 0) {
          this.failSurgery('jantungnya kelamaan berhenti');
          return;
        }
      } else {
        this.tickAnesthesia(p);
        if (p.bleeding > 0) p.pulse += Math.ceil(p.bleeding * 1.5);
        if (p.temp > 104) p.pulse += 4;
        if (p.bleeding === 0 && p.temp <= HIGH_FEVER && p.pulse > 80) p.pulse -= 1;
        this.checkHeart(p);
      }
      this.updateAdvisor();
      this.refresh();
    }

    tickAnesthesia(p) {
      if (p.anesthesiaDuration === 0) return;
      p.anesthesiaDuration -= 1;
      if (p.anesthesiaDuration > 0) {
        if (p.anesthesiaDuration <= 4) p.status = 'Waking Up';
        return;
      }
      p.status = 'Awake';
      if (p.incisions > 0) {
        p.pulse += 25;
        this.addLog('Pasien kebangun pas badannya masih kebuka! Detaknya langsung naik.', 'bad');
      } else {
        this.addLog('Biusnya abis, pasien bangun.');
      }
    }

    checkHeart(p) {
      if (p.pulse <= 160 && p.pulse >= 40) return;
      p.pulse = 0;
      p.status = 'Cardiac Arrest';
      p.anesthesiaDuration = 0;
      p.arrestCountdown = ARREST_SECONDS;
      this.addLog('Jantungnya berhenti! Buruan pake Defibrillator.', 'bad');
      this.playSfx('ouch', 0.8, 0.8);
    }

    /* The problem gets fixed once everything needed to reach it is done. */
    checkFixed(p) {
      if (p.fixed || p.incisions < p.diagnosis.requiredIncisions) return;
      if (!p.scanned || p.bonesFixed < p.brokenBones) return;
      p.fixed = true;
      this.addLog(`Beres, ${p.diagnosis.requiresFix}. Tinggal ditutup.`, 'good');
    }

    useTool(toolId) {
      const p = this.patient;
      if (!this.active || !p) return;

      if (p.status === 'Cardiac Arrest' && toolId !== 'defibrillator') {
        this.addLog('Nggak ngaruh, jantungnya lagi berhenti. Defibrillator dulu.', 'bad');
      } else {
        this.applyTool(toolId, p);
        if (p.incisions === 0 && p.fixed) {
          this.winSurgery();
          return;
        }
        this.checkFixed(p);
        if (p.status !== 'Cardiac Arrest') this.checkHeart(p);
      }
      this.updateAdvisor();
      this.refresh();
    }

    applyTool(toolId, p) {
      switch (toolId) {
        case 'anesthetic':
          if (p.anesthesiaDuration > 10) {
            p.pulse -= 15;
            this.addLog('Kebanyakan bius, detaknya turun.', 'bad');
          } else {
            p.status = 'Anesthetized';
            p.anesthesiaDuration = ANESTHESIA_SECONDS;
            p.pulse = Math.max(60, p.pulse - 10);
            this.addLog('Pasien tidur nyenyak.');
            this.playSfx('squish', 1, 0.5);
          }
          break;

        case 'scalpel':
          if (p.status === 'Awake') {
            p.pulse += 35;
            p.bleeding = Math.min(5, p.bleeding + 2);
            this.addLog('Pasiennya masih sadar! Sakit banget itu.', 'bad');
            this.playSfx('ouch', 1, 0.7);
          } else if (p.fixed || p.incisions >= p.diagnosis.requiredIncisions) {
            p.bleeding = Math.min(5, p.bleeding + 2);
            this.addLog('Sayatannya udah cukup, malah nambah darah.', 'bad');
          } else {
            p.incisions += 1;
            p.bleeding = Math.min(5, p.bleeding + 1);
            this.addLog(`Sayatan ${p.incisions} dari ${p.diagnosis.requiredIncisions}.`);
            this.playSfx('pop', 1.2, 0.5);
          }
          break;

        case 'sponge':
          if (p.bleeding > 0) {
            p.bleeding = Math.max(0, p.bleeding - 2);
            this.addLog(p.bleeding > 0 ? 'Darahnya berkurang.' : 'Darahnya bersih.');
            this.playSfx('squish', 1.1, 0.5);
          } else {
            this.addLog('Udah bersih kok.');
          }
          break;

        case 'antibiotic':
          if (p.temp > NORMAL_TEMP) {
            p.temp = Math.max(NORMAL_TEMP, p.temp - (p.labDone ? 5.6 : 2.8));
            this.addLog(`Demamnya turun ke ${p.temp.toFixed(1)}°F.`);
            this.playSfx('pop', 0.9, 0.5);
          } else {
            this.addLog('Suhunya udah normal.');
          }
          break;

        case 'stitches':
          if (p.incisions > 0) {
            p.incisions -= 1;
            p.bleeding = Math.max(0, p.bleeding - 1);
            this.addLog(
              p.fixed
                ? `Jahit satu, sisa ${p.incisions}.`
                : 'Kejahit, padahal operasinya belum selesai. Nanti harus disayat lagi.',
              p.fixed ? '' : 'bad'
            );
            this.playSfx('pop', 1.4, 0.5);
          } else {
            this.addLog('Nggak ada sayatan yang kebuka.');
          }
          break;

        case 'defibrillator':
          if (p.status === 'Cardiac Arrest') {
            p.pulse = 72;
            p.status = 'Anesthetized';
            p.anesthesiaDuration = 10;
            p.bleeding = Math.min(p.bleeding, 2);
            this.addLog('Jantungnya nyala lagi!', 'good');
            this.playSfx('spark', 1.2, 0.8);
          } else {
            p.pulse += 30;
            this.addLog('Jantungnya masih jalan, malah kesetrum.', 'bad');
            this.playSfx('spark', 0.8, 0.6);
          }
          break;

        case 'pins':
          if (p.bonesFixed >= p.brokenBones) {
            this.addLog('Nggak ada tulang yang patah.');
          } else if (p.incisions < p.diagnosis.requiredIncisions) {
            this.addLog('Tulangnya belum keliatan, sayat dulu.', 'bad');
          } else {
            p.bonesFixed += 1;
            this.addLog(`Tulang ${p.bonesFixed} dari ${p.brokenBones} kepasang.`);
            this.playSfx('pop', 1.3, 0.6);
          }
          break;

        case 'transfusion':
          p.pulse = p.pulse > 95 ? Math.max(75, p.pulse - 30) : Math.max(75, p.pulse);
          this.addLog('Darah masuk, detaknya lebih tenang.');
          this.playSfx('squish', 0.9, 0.5);
          break;

        case 'ultrasound':
          this.addLog(p.scanned ? 'Hasil scan-nya sama aja.' : 'Ketemu sumber penyakitnya.');
          p.scanned = true;
          this.playSfx('pop', 0.8, 0.6);
          break;

        case 'clamp':
          if (p.bleeding > 0) {
            p.bleeding = 0;
            this.addLog('Pembuluhnya dijepit, darahnya berhenti.');
            this.playSfx('pop', 1.5, 0.5);
          } else {
            this.addLog('Nggak ada yang perlu dijepit.');
          }
          break;

        case 'labkit':
          this.addLog(p.labDone ? 'Hasil lab-nya udah ada.' : 'Hasil lab keluar, antibiotiknya jadi 2x manjur.');
          p.labDone = true;
          this.playSfx('pop', 1.1, 0.6);
          break;
      }
    }

    updateAdvisor() {
      const p = this.patient;
      if (!p) return;
      const { requiredIncisions } = p.diagnosis;
      const advise = (recTool, advice) => { this.currentAdvice = { recTool, advice }; };

      if (p.status === 'Cardiac Arrest') {
        advise('defibrillator', `Jantungnya berhenti! Pake Defibrillator, sisa ${p.arrestCountdown} detik.`);
      } else if (p.pulse > 125) {
        advise(...(p.bleeding > 0
          ? ['clamp', 'Detaknya kenceng banget gara-gara darahnya. Jepit pake Clamp.']
          : ['transfusion', 'Detaknya kenceng banget. Tenangin pake Transfusion.']));
      } else if (p.status === 'Awake') {
        advise('anesthetic', 'Pasiennya sadar. Bius dulu pake Anesthetic.');
      } else if (p.status === 'Waking Up') {
        advise('anesthetic', 'Biusnya mau abis, tambah Anesthetic.');
      } else if (p.bleeding >= 3) {
        advise('clamp', 'Darahnya deras. Jepit pake Clamp.');
      } else if (p.bleeding > 0) {
        advise('sponge', 'Ada darah, bersihin pake Sponge.');
      } else if (p.temp > HIGH_FEVER) {
        advise('antibiotic', 'Demamnya tinggi. Kasih Antibiotics.');
      } else if (p.fixed) {
        advise('stitches', `Tinggal nutup ${p.incisions} sayatan pake Stitches.`);
      } else if (!p.scanned) {
        advise('ultrasound', 'Sumber penyakitnya belum ketauan. Scan pake Ultrasound.');
      } else if (p.incisions < requiredIncisions) {
        advise('scalpel', `Sayat pake Scalpel, baru ${p.incisions} dari ${requiredIncisions}.`);
      } else {
        advise('pins', `Sambung tulangnya pake Pins, baru ${p.bonesFixed} dari ${p.brokenBones}.`);
      }
    }

    winSurgery() {
      this.finish('won');
      this.stats.completed += 1;
      this.stats.xp += 1000;
      this.stats.skillLevel = Math.floor(this.stats.xp / 3000) + 1;
      this.saveStats();
      this.addLog(`${this.patient.name} selamat dalam ${this.patient.timeElapsed} detik.`, 'good');
      this.playSfx('success', 1, 0.8);
      this.render();
    }

    failSurgery(reason) {
      this.finish('lost');
      this.stats.failed += 1;
      this.saveStats();
      this.addLog(`${this.patient.name} nggak ketolong, ${reason}.`, 'bad');
      this.playSfx('ouch', 0.8, 0.8);
      this.render();
    }

    finish(result) {
      this.active = false;
      this.result = result;
      this.stopLoop();
    }

    addLog(text, tone = '') {
      this.log.unshift({ text, tone, at: this.patient.timeElapsed });
      this.log.length = Math.min(this.log.length, 20);
    }

    playSfx(name, rate = 1.0, vol = 0.5) {
      try {
        const audio = new Audio(`audio/${name}.wav`);
        audio.playbackRate = rate;
        audio.volume = vol;
        audio.play().catch(() => {});
      } catch (_) {}
    }

    render(containerId = 'surgery-container') {
      if (typeof document === 'undefined') return;
      const container = document.getElementById(containerId);
      if (!container) return;
      const p = this.patient;
      const { completed, failed, skillLevel, xp } = this.stats;

      container.innerHTML = `
        <div class="panel surgery-bar">
          <dl class="stat-row">
            <div><dt>Level</dt><dd>${skillLevel}</dd></div>
            <div><dt>Selamat</dt><dd>${completed}</dd></div>
            <div><dt>Gagal</dt><dd>${failed}</dd></div>
            <div><dt>XP</dt><dd>${xp.toLocaleString('en-US')}</dd></div>
          </dl>
          <button class="sp-btn ${this.active ? '' : 'sp-btn--primary'}" data-surgery-start type="button">
            <i class="ico ico-${this.active ? 'reset' : 'pulse'}"></i>${p ? 'Pasien baru' : 'Mulai operasi'}
          </button>
        </div>
        ${p ? this.getRoomMarkup(p) : `
          <div class="empty-state">
            <canvas class="gt-sprite" data-item-id="1256" width="32" height="32"></canvas>
            <h3>Belum ada pasien</h3>
            <p>Pencet Mulai operasi. Nanti dikasih tau tool mana yang harus dipake.</p>
          </div>
        `}
      `;
      container.querySelector('[data-surgery-start]').addEventListener('click', () => this.startNewSurgery());
      container.querySelectorAll('[data-tool]').forEach(button => {
        button.addEventListener('click', () => this.useTool(button.dataset.tool));
      });
      window.paintItemSprites?.(container);

      this.view = container;
      this.bindKeyboard();
      this.refresh();
      if (this.active && !this.timer) this.startLoop();
    }

    getRoomMarkup(p) {
      const vital = (key, icon, label) => `
        <div class="vital" data-vital="${key}">
          <span class="vital-label"><i class="ico ico-${icon}"></i>${label}</span>
          <strong></strong>
          <small></small>
          ${key === 'pulse' ? '<span class="ecg"><i></i></span>' : ''}
        </div>`;
      const step = (key, label) => `<li data-step="${key}"><i class="ico ico-check"></i><span>${label}</span></li>`;

      return `
        <div class="surgery-room">
          <section class="panel surgery-patient">
            <header class="panel-head">
              <h3>${p.name}, ${p.diagnosis.name.toLowerCase()}</h3>
              <span class="muted" data-surgery-time></span>
            </header>
            <div class="vitals">
              ${vital('pulse', 'heart', 'Detak jantung')}
              ${vital('temp', 'thermometer', 'Suhu')}
              ${vital('sleep', 'moon', 'Bius')}
              ${vital('blood', 'droplet', 'Darah')}
            </div>
            <ol class="surgery-steps">
              ${p.diagnosis.requiresScan ? step('scan', 'Scan') : ''}
              ${step('cut', 'Sayat')}
              ${p.brokenBones ? step('bones', 'Sambung tulang') : ''}
              ${step('close', 'Jahit')}
            </ol>
            <h4>Catatan operasi</h4>
            <ul class="surgery-log"></ul>
          </section>
          <section class="panel surgery-tray">
            <p class="surgery-advice" role="status"></p>
            <div class="surgery-tools">
              ${SURGERY_TOOLS.map(tool => `
                <button class="surgery-tool" data-tool="${tool.id}" type="button">
                  <canvas class="gt-sprite" data-item-id="${tool.itemId}" width="32" height="32"></canvas>
                  <strong>${tool.name}</strong>
                  <small>${tool.desc}</small>
                  <kbd>${tool.key}</kbd>
                </button>
              `).join('')}
            </div>
          </section>
        </div>
      `;
    }

    /* Only what changed gets touched, so focus and hover survive every tick. */
    refresh() {
      const p = this.patient;
      if (!this.view || !p) return;
      const find = selector => this.view.querySelector(selector);
      const setVital = (key, level, value, note) => {
        const element = find(`[data-vital="${key}"]`);
        element.dataset.level = level;
        element.querySelector('strong').textContent = value;
        element.querySelector('small').textContent = note;
      };
      const isArrest = p.status === 'Cardiac Arrest';

      setVital(
        'pulse',
        isArrest || p.pulse > 125 ? 'bad' : p.pulse > 100 || p.pulse < 60 ? 'warn' : 'ok',
        p.pulse,
        isArrest ? 'berhenti' : 'bpm'
      );
      find('.ecg').style.setProperty('--beat', `${60 / Math.max(p.pulse, 40)}s`);
      find('.ecg').classList.toggle('is-flat', isArrest || !this.active);
      setVital(
        'temp',
        p.temp > 104 ? 'bad' : p.temp > HIGH_FEVER ? 'warn' : 'ok',
        `${p.temp.toFixed(1)}°F`,
        p.temp > HIGH_FEVER ? 'demam tinggi' : p.temp > 100 ? 'agak anget' : 'normal'
      );
      setVital(
        'sleep',
        isArrest ? 'bad' : p.status === 'Anesthetized' ? 'ok' : 'warn',
        STATUS_LABELS[p.status],
        p.anesthesiaDuration ? `sisa ${p.anesthesiaDuration} detik` : 'nggak dibius'
      );
      setVital(
        'blood',
        p.bleeding > 2 ? 'bad' : p.bleeding > 0 ? 'warn' : 'ok',
        p.bleeding ? `Level ${p.bleeding}` : 'Bersih',
        `${p.incisions} sayatan kebuka`
      );

      find('[data-surgery-time]').textContent = `${p.timeElapsed} detik`;
      const isWon = this.result === 'won';
      const steps = {
        scan: p.scanned,
        cut: p.fixed || p.incisions >= p.diagnosis.requiredIncisions,
        bones: p.bonesFixed >= p.brokenBones,
        close: isWon
      };
      this.view.querySelectorAll('[data-step]').forEach(element => {
        element.classList.toggle('is-done', steps[element.dataset.step]);
      });

      const advice = find('.surgery-advice');
      const adviceText = isWon
        ? `${p.name} selamat! Mau lanjut pasien berikutnya?`
        : this.result
          ? `${p.name} nggak ketolong. Coba pasien baru.`
          : this.currentAdvice.advice;
      if (advice.textContent !== adviceText) advice.textContent = adviceText;
      advice.dataset.tone = isWon ? 'good' : this.result || isArrest ? 'bad' : '';
      this.view.querySelectorAll('[data-tool]').forEach(button => {
        button.disabled = !this.active;
        button.classList.toggle(
          'is-suggested',
          this.active && button.dataset.tool === this.currentAdvice.recTool
        );
      });

      find('.surgery-log').replaceChildren(...this.log.map(({ text, tone, at }) => {
        const line = document.createElement('li');
        line.dataset.tone = tone;
        const time = document.createElement('span');
        time.textContent = `${at}s`;
        line.append(time, text);
        return line;
      }));
    }

    bindKeyboard() {
      if (this.isKeyboardBound) return;
      this.isKeyboardBound = true;
      document.addEventListener('keydown', event => {
        if (event.ctrlKey || event.metaKey || event.altKey || event.repeat) return;
        if (!this.active || !this.view.offsetParent) return;
        const tool = SURGERY_TOOLS.find(({ key }) => key === event.key.toUpperCase());
        if (tool) this.useTool(tool.id);
      });
    }
  }

  window.GTSurgerySimulator = new GTSurgerySimulator();
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { GTSurgerySimulator, SURGERY_TOOLS, SURGERY_DIAGNOSES };
  }
})(typeof window !== 'undefined' ? window : globalThis);
