/**
 * JanSetu Core Enterprise Government Library (jansetu_core.js)
 * Compliant with GIGW 3.0 (Guidelines for Indian Government Websites) & WCAG 2.1 AA
 * Government of Rajasthan - Non-Syllabus Project (NSP)
 */

(function (window) {
  'use strict';

  // 1. SECURITY & INPUT SANITIZATION (OWASP Top 10 Compliance)
  const Security = {
    escapeHTML: function (str) {
      if (!str) return '';
      return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
    },

    validatePhone: function (phone) {
      const clean = String(phone).replace(/[\s\-\+]/g, '');
      const num = clean.startsWith('91') && clean.length === 12 ? clean.slice(2) : clean;
      return /^[6-9]\d{9}$/.test(num);
    },

    maskAadhaar: function (aadhaar) {
      if (!aadhaar) return '';
      const clean = String(aadhaar).replace(/[\s\-]/g, '');
      if (clean.length === 12) {
        return 'XXXX-XXXX-' + clean.slice(8);
      }
      return clean;
    },

    generatePIN: function () {
      return Math.floor(1000 + Math.random() * 9000).toString();
    }
  };

  // 2. UNIFIED CITIZEN GRIEVANCE PERSISTENCE (Cross-Portal Sync)
  const STORAGE_KEY = 'JANSETU_GRIEVANCES_V2';

  const defaultGrievances = [
    {
      id: 'RAJ-2026-1024',
      deptKey: 'electricity',
      department: 'Jaipur Vidyut Vitran Nigam Ltd (JVVNL)',
      category: 'Electricity',
      title: 'Commercial Shop Layout & Fire Clearance',
      location: 'Plot 42, Malviya Nagar Industrial Area, Jaipur',
      officer: 'Er. Rajesh Sharma (EE)',
      officerPhone: '+91 141 2208111',
      pin: '4912',
      status: 'WORKING',
      filedAt: '2026-10-28 14:32',
      slaHours: 72,
      timeline: [
        { title: 'Grievance Registered', time: '2026-10-28 14:32', done: true },
        { title: 'Assigned to Feeder Engineer', time: '2026-10-28 16:10', done: true },
        { title: 'Field Inspection Scheduled', time: '2026-10-29 11:00', done: true },
        { title: 'Citizen PIN Verification', time: 'Pending', done: false }
      ]
    },
    {
      id: 'RAJ-2026-1980',
      deptKey: 'pwd_roads',
      department: 'Public Works Department (PWD)',
      category: 'Potholes & Roads',
      title: 'Subway Waterlogging & Drain Choke',
      location: 'Civil Lines Underpass, Jaipur',
      officer: 'Er. Vikramaditya Rathore (SE)',
      officerPhone: '+91 141 2227189',
      pin: '9102',
      status: 'RESOLVED',
      filedAt: '2026-10-27 09:15',
      slaHours: 48,
      timeline: [
        { title: 'Pothole Reported via GPS', time: '2026-10-27 09:15', done: true },
        { title: 'Hotmix Contractor Assigned', time: '2026-10-27 12:30', done: true },
        { title: 'Asphalt Patch Completed', time: '2026-10-28 17:00', done: true },
        { title: 'Citizen PIN 9102 Confirmed', time: '2026-10-28 18:20', done: true }
      ]
    },
    {
      id: 'RAJ-2026-3412',
      deptKey: 'cyber_crime',
      department: 'Rajasthan Cyber Crime Police Cell',
      category: 'Cyber Crime',
      title: 'Unauthorized UPI Fraud & Golden Hour Freeze',
      location: 'Sodala Thana Jurisdiction, Jaipur',
      officer: 'SP Ananya Sen, IPS',
      officerPhone: '1930 / +91 141 2744000',
      pin: '6381',
      status: 'UNDER INVESTIGATION',
      filedAt: '2026-10-29 18:40',
      slaHours: 24,
      timeline: [
        { title: '1930 Emergency Ticket Logged', time: '2026-10-29 18:40', done: true },
        { title: 'Bank Nodal Alert Dispatched', time: '2026-10-29 18:55', done: true },
        { title: 'Beneficiary Account Frozen', time: '2026-10-29 19:30', done: true },
        { title: 'Court Escrow & PIN Clearance', time: 'Pending', done: false }
      ]
    }
  ];

  const Storage = {
    getAll: function () {
      try {
        const raw = localStorage.getItem(STORAGE_KEY);
        if (!raw) {
          localStorage.setItem(STORAGE_KEY, JSON.stringify(defaultGrievances));
          return defaultGrievances;
        }
        return JSON.parse(raw);
      } catch (e) {
        return defaultGrievances;
      }
    },

    save: function (item) {
      const list = this.getAll();
      if (!item.id) {
        const deptCode = (item.category || 'GEN').slice(0, 4).toUpperCase();
        const rand = Math.floor(1000 + Math.random() * 9000);
        item.id = `RAJ-2026-${deptCode}-${rand}`;
      }
      if (!item.pin) {
        item.pin = Security.generatePIN();
      }
      if (!item.status) {
        item.status = 'UNDER INVESTIGATION';
      }
      if (!item.filedAt) {
        const now = new Date();
        item.filedAt = now.toISOString().replace('T', ' ').slice(0, 16);
      }

      list.unshift(item);
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
      } catch (e) {
        console.warn(e);
      }
      return item;
    },

    findByIdOrPhone: function (query) {
      if (!query) return null;
      const q = String(query).trim().toLowerCase();
      const list = this.getAll();
      return list.find(c => {
        const matchId = c.id.toLowerCase().includes(q) || c.id.replace(/[^a-zA-Z0-9]/g, '').toLowerCase().includes(q.replace(/[^a-zA-Z0-9]/g, ''));
        const matchPhone = c.citizenPhone && c.citizenPhone.includes(q);
        const matchPin = c.pin === q;
        return matchId || matchPhone || matchPin;
      }) || null;
    },

    verifyPinClose: function (complaintId, pin) {
      const list = this.getAll();
      const target = list.find(c => c.id.toLowerCase() === complaintId.toLowerCase());
      if (!target) return { success: false, message: 'Complaint ID not found in Rajasthan Civic Registry.' };
      if (target.pin !== pin.trim()) return { success: false, message: 'Invalid 4-digit PIN. Only the filing citizen can close this grievance.' };
      
      target.status = 'RESOLVED';
      target.closedAt = new Date().toISOString().replace('T', ' ').slice(0, 16);
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
      } catch (e) {
        console.warn(e);
      }
      return { success: true, message: `Grievance #${target.id} successfully verified and closed with citizen PIN.` };
    }
  };

  // 3. GIGW 3.0 ACCESSIBILITY SUITE (WCAG 2.1 AA)
  const Accessibility = {
    currentScale: 1.0,
    isHighContrast: false,

    init: function () {
      const savedScale = localStorage.getItem('JANSETU_FONT_SCALE');
      if (savedScale) {
        this.setFontScale(parseFloat(savedScale));
      }
      const savedContrast = localStorage.getItem('JANSETU_HIGH_CONTRAST');
      if (savedContrast === 'true') {
        this.toggleHighContrast(true);
      }
    },

    setFontScale: function (scale) {
      this.currentScale = Math.min(1.25, Math.max(0.85, scale));
      document.documentElement.style.setProperty('--font-scale', `${this.currentScale}rem`);
      document.documentElement.style.fontSize = `${this.currentScale * 100}%`;
      localStorage.setItem('JANSETU_FONT_SCALE', this.currentScale);
      this.announce(`Font size adjusted to ${Math.round(this.currentScale * 100)} percent`);
    },

    changeFont: function (delta) {
      if (delta === 0) {
        this.setFontScale(0.95);
      } else {
        this.setFontScale(this.currentScale + delta);
      }
    },

    toggleHighContrast: function (forceState) {
      this.isHighContrast = forceState !== undefined ? forceState : !this.isHighContrast;
      if (this.isHighContrast) {
        document.body.classList.add('high-contrast-mode');
      } else {
        document.body.classList.remove('high-contrast-mode');
      }
      localStorage.setItem('JANSETU_HIGH_CONTRAST', this.isHighContrast);
      this.announce(this.isHighContrast ? 'High contrast mode enabled' : 'High contrast mode disabled');
    },

    announce: function (message) {
      let liveRegion = document.getElementById('jansetu-aria-live');
      if (!liveRegion) {
        liveRegion = document.createElement('div');
        liveRegion.id = 'jansetu-aria-live';
        liveRegion.setAttribute('aria-live', 'polite');
        liveRegion.setAttribute('aria-atomic', 'true');
        liveRegion.className = 'sr-only';
        document.body.appendChild(liveRegion);
      }
      liveRegion.textContent = '';
      setTimeout(() => {
        liveRegion.textContent = message;
      }, 50);
    }
  };

  // 4. BILINGUAL SUPPORT (Hindi + English)
  const Lang = {
    current: 'en',
    dict: {
      en: {
        portalTitle: 'National Civic Services & Resolution Portal',
        stateName: 'Government of Rajasthan • Urban Local Bodies',
        trackComplaint: 'Track Complaint',
        pinClose: 'PIN Close',
        activeGrievances: 'Your Active Grievances',
        deptDirectory: 'Official Department Directory',
        file: 'Quick File',
        portal: 'Portal',
        backHub: '← Back to JanSetu Hub',
        officer: 'Nodal Officer',
        helpline: '24/7 Helpline',
        statusWorking: 'WORKING',
        statusResolved: 'RESOLVED',
        statusInvestigating: 'UNDER INVESTIGATION'
      },
      hi: {
        portalTitle: 'राष्ट्रीय नागरिक सेवा एवं निवारण पोर्टल',
        stateName: 'राजस्थान सरकार • स्वायत्त शासन विभाग (ULB)',
        trackComplaint: 'शिकायत ट्रैक करें',
        pinClose: 'पिन से बंद करें',
        activeGrievances: 'आपकी सक्रिय शिकायतें',
        deptDirectory: 'आधिकारिक विभाग डायरेक्टरी',
        file: 'त्वरित दर्ज',
        portal: 'पोर्टल',
        backHub: '← जनसेतु मुख्य पृष्ठ पर लौटें',
        officer: 'नोडल अधिकारी',
        helpline: '24/7 हेल्पलाइन',
        statusWorking: 'प्रक्रियाधीन',
        statusResolved: 'निस्तारित',
        statusInvestigating: 'जांच जारी'
      }
    },

    setLang: function (lang) {
      this.current = lang === 'hi' ? 'hi' : 'en';
      localStorage.setItem('JANSETU_LANG', this.current);
      document.documentElement.lang = this.current;
      this.apply();
      Accessibility.announce(this.current === 'hi' ? 'भाषा हिंदी में बदली गई' : 'Language set to English');
    },

    toggle: function () {
      this.setLang(this.current === 'en' ? 'hi' : 'en');
    },

    apply: function () {
      const d = this.dict[this.current] || this.dict.en;
      document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        if (d[key]) {
          el.textContent = d[key];
        }
      });
      const btnToggle = document.getElementById('lang-toggle-btn');
      if (btnToggle) {
        btnToggle.textContent = this.current === 'en' ? 'हिंदी' : 'English';
      }
    }
  };

  // 5. GEOLOCATION & MAPPING (Browser Geolocation API + OpenStreetMap)
  const Geo = {
    currentCoords: null,

    getCurrentLocation: function (onSuccess, onError) {
      if (!navigator.geolocation) {
        if (onError) onError('Geolocation is not supported by your browser.');
        return;
      }
      navigator.geolocation.getCurrentPosition(
        function (pos) {
          const lat = pos.coords.latitude;
          const lng = pos.coords.longitude;
          const accuracy = Math.round(pos.coords.accuracy);
          Geo.currentCoords = { lat: lat, lng: lng, accuracy: accuracy };
          const coordsStr = `${lat.toFixed(4)}° N, ${lng.toFixed(4)}° E (±${accuracy}m)`;
          const mapUrl = `https://www.openstreetmap.org/?mlat=${lat}&mlon=${lng}#map=16/${lat}/${lng}`;
          if (onSuccess) onSuccess({ lat, lng, accuracy, coordsStr, mapUrl });
        },
        function (err) {
          let msg = 'Unable to retrieve location.';
          if (err.code === 1) msg = 'Location access permission denied.';
          else if (err.code === 2) msg = 'Position unavailable.';
          else if (err.code === 3) msg = 'Location request timed out.';
          if (onError) onError(msg);
        },
        { enableHighAccuracy: true, timeout: 10000, maximumAge: 60000 }
      );
    }
  };

  // 6. MEDIA EVIDENCE & WATERMARKING (Client-side Canvas Compression)
  const Media = {
    processPhoto: function (file, meta, callback) {
      if (!file || !file.type.startsWith('image/')) {
        if (callback) callback(null, 'Invalid image file.');
        return;
      }
      const reader = new FileReader();
      reader.onload = function (e) {
        const img = new Image();
        img.onload = function () {
          const maxDim = 1200;
          let w = img.width;
          let h = img.height;
          if (w > maxDim || h > maxDim) {
            if (w > h) {
              h = Math.round((h * maxDim) / w);
              w = maxDim;
            } else {
              w = Math.round((w * maxDim) / h);
              h = maxDim;
            }
          }
          const canvas = document.createElement('canvas');
          canvas.width = w;
          canvas.height = h;
          const ctx = canvas.getContext('2d');
          ctx.drawImage(img, 0, 0, w, h);

          // Apply official JanSetu Evidence watermark banner at bottom
          const bannerHeight = Math.max(36, Math.round(h * 0.08));
          ctx.fillStyle = 'rgba(12, 21, 39, 0.85)';
          ctx.fillRect(0, h - bannerHeight, w, bannerHeight);

          // Watermark text styling
          ctx.fillStyle = '#FFFFFF';
          const fontSize = Math.max(12, Math.round(bannerHeight * 0.38));
          ctx.font = `bold ${fontSize}px sans-serif`;
          ctx.textAlign = 'left';

          const now = new Date();
          const timestamp = now.toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' });
          const locText = meta && meta.location ? ` | ${meta.location}` : '';
          const line1 = `JanSetu Official Proof • ${timestamp}${locText}`;
          ctx.fillText(line1, 12, h - Math.round(bannerHeight * 0.5));

          const line2 = meta && meta.coords ? `GPS: ${meta.coords}` : 'Govt of Rajasthan • GIGW 3.0 Verified';
          ctx.fillStyle = '#FFD700';
          ctx.font = `${Math.round(fontSize * 0.85)}px monospace`;
          ctx.fillText(line2, 12, h - Math.round(bannerHeight * 0.18));

          // Export compressed JPEG (~80-120KB)
          const compressedDataUrl = canvas.toDataURL('image/jpeg', 0.75);
          if (callback) callback(compressedDataUrl, null);
        };
        img.src = e.target.result;
      };
      reader.readAsDataURL(file);
    }
  };

  // 7. OFFLINE RESILIENCE & BACKGROUND SYNC QUEUE
  const QUEUE_KEY = 'JANSETU_OFFLINE_QUEUE_V1';

  const Sync = {
    isOnline: function () {
      return navigator.onLine;
    },

    getQueue: function () {
      try {
        const raw = localStorage.getItem(QUEUE_KEY);
        return raw ? JSON.parse(raw) : [];
      } catch (e) {
        return [];
      }
    },

    addToQueue: function (grievance) {
      const q = this.getQueue();
      q.push({ item: grievance, queuedAt: new Date().toISOString() });
      localStorage.setItem(QUEUE_KEY, JSON.stringify(q));
      Accessibility.announce('Grievance queued locally. Will sync automatically when connection restores.');
    },

    syncNow: function (onComplete) {
      const q = this.getQueue();
      if (!q.length) {
        if (onComplete) onComplete({ synced: 0, total: 0 });
        return;
      }

      // Try pushing each to native REST server /api/requests
      let syncedCount = 0;
      const promises = q.map(entry => {
        return fetch('/api/requests', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(entry.item)
        })
          .then(res => res.json())
          .then(data => {
            if (data.success || data.id) syncedCount++;
          })
          .catch(err => {
            console.warn('Sync item failed:', err);
          });
      });

      Promise.all(promises).then(() => {
        if (syncedCount > 0) {
          localStorage.removeItem(QUEUE_KEY);
          Accessibility.announce(`${syncedCount} queued grievances successfully synced to Rajasthan Central Registry.`);
        }
        if (onComplete) onComplete({ synced: syncedCount, total: q.length });
      });
    },

    init: function () {
      window.addEventListener('online', () => {
        this.updateOnlineBadge(true);
        this.syncNow();
      });
      window.addEventListener('offline', () => {
        this.updateOnlineBadge(false);
      });
      this.updateOnlineBadge(this.isOnline());
    },

    updateOnlineBadge: function (online) {
      const badge = document.getElementById('jansetu-online-status');
      if (!badge) return;
      if (online) {
        badge.innerHTML = '<span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span><span>Live Sync</span>';
        badge.className = 'hidden sm:flex items-center gap-1.5 px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200 text-[10px] font-bold';
      } else {
        badge.innerHTML = '<span class="w-1.5 h-1.5 rounded-full bg-amber-500"></span><span>Offline Mode</span>';
        badge.className = 'hidden sm:flex items-center gap-1.5 px-2 py-0.5 rounded-full bg-amber-50 text-amber-800 border border-amber-200 text-[10px] font-bold';
      }
    }
  };

  // Expose to window
  window.JanSetu = {
    Security: Security,
    Storage: Storage,
    Accessibility: Accessibility,
    Lang: Lang,
    Geo: Geo,
    Media: Media,
    Sync: Sync
  };

  document.addEventListener('DOMContentLoaded', function () {
    Accessibility.init();
    Sync.init();
    const savedLang = localStorage.getItem('JANSETU_LANG');
    if (savedLang) {
      Lang.setLang(savedLang);
    }
  });

})(window);

