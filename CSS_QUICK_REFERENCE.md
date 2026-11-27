# 🎨 CSS Class Quick Reference
## GIGW 3.0 E-Service Portal — Innovexa Codefiesta 5.0

---

## 📋 Quick Lookup by Component

### SERVICE CARD
```css
.service-card              /* Main container, white bg */
.service-card:hover        /* Lift + saffron border */
.service-card-icon         /* Navy gradient icon box 48x48 */
.service-card-title        /* Service name (600wt) */
.service-card-description  /* Description text (light) */
.service-badge             /* SLA/Status label */
```

### APP STATUS CARD
```css
.app-status-card           /* Container with left border */
.app-status-card.status-approved    /* Green left edge */
.app-status-card.status-pending     /* Amber left edge */
.app-status-card.status-rejected    /* Red left edge */
.app-id-monospace          /* Monospace ref (JetBrains Mono) */
.status-badge              /* Inline status label */
.status-badge.approved     /* Green badge */
.status-badge.pending      /* Amber badge */
.status-badge.rejected     /* Red badge */
```

### SLA PROGRESS BAR
```css
.sla-progress              /* Gray track 6px */
.sla-progress__fill        /* Gradient fill (saffron→navy) */
.sla-progress__fill.sla--warning  /* Amber if <25% time left */
.sla-progress__fill.sla--breached /* Red if past deadline */
```

### TIMELINE STEPPER
```css
.timeline-container        /* Wrapper */
.timeline-item             /* Each stage container */
.timeline-marker           /* Circle 32x32 */
.timeline-marker.completed /* Green ✓ */
.timeline-marker.active    /* Saffron ● with glow */
.timeline-marker.pending   /* Gray ○ */
.timeline-content          /* Stage info box */
.timeline-title            /* Stage name */
.timeline-description      /* Stage details */
.timeline-timestamp        /* Monospace date/time */
.sla-indicator             /* Days remaining label */
```

### DATA TABLE
```css
.data-table                /* Table wrapper */
.data-table thead          /* Navy gradient header row */
.data-table th             /* Header cells (white text) */
.data-table tbody tr        /* Data rows */
.data-table tbody tr:hover  /* Saffron tint on hover */
.data-table td             /* Data cells */
.data-table__cell-app-id   /* Monospace app reference */
.data-table__cell-status   /* Status badge cell */
.data-table__cell-date     /* Monospace date */
```

### BUTTONS
```css
.btn                       /* Base button styles */
.btn--primary              /* Saffron CTA button */
.btn--primary:hover        /* Darker saffron + lift */
.btn--secondary            /* Navy outline button */
.btn--secondary:hover      /* Navy fill */
.btn--ghost                /* Text-only button */
.btn--small                /* Compact button */
.btn--large                /* Large CTA button */
.btn:disabled              /* Disabled state (50% opacity) */
```

### FORMS
```css
.form-group                /* Container for label + input */
.form-label                /* Form label text */
.form-label.required::after /* Red asterisk for required */
.form-input                /* Text input field */
.form-input:focus          /* Saffron border + glow */
.form-input.prefilled      /* Light saffron bg for demo */
.form-help                 /* Helper text (light) */
.form-error                /* Error message (red) */
.form-info-box             /* Info box with blue border */
.autofill-badge            /* "✓ Auto-filled" indicator */
```

### INFO BOXES
```css
.info-box                  /* Container */
.info-box--info            /* Blue border, light bg */
.info-box--warning         /* Amber border, light bg */
.info-box--success         /* Green border, light bg */
.info-box--error           /* Red border, light bg */
```

### METRIC CARDS
```css
.metric-card               /* Card with centered layout */
.metric-card__icon         /* Large emoji/icon */
.metric-card__label        /* Metric name */
.metric-card__value        /* Large number */
.metric-card__change       /* +/- indicator */
```

---

## 🎨 Color Classes & Utilities

### Status Color Modifiers
```css
.status-approved           /* Green #10B981 */
.status-pending            /* Amber #F59E0B */
.status-rejected           /* Red #EF4444 */
.status-submitted          /* Blue #3B82F6 */
.status-draft              /* Gray #E2E8F0 */
```

### Background Colors
```css
.bg-navy                   /* #0B2545 */
.bg-saffron                /* #D97706 */
.bg-neutral-50             /* #F8FAFC */
.bg-neutral-200            /* #E2E8F0 */
```

### Text Colors
```css
.text-navy                 /* #0B2545 */
.text-saffron              /* #D97706 */
.text-neutral-600          /* #475569 */
.text-neutral-800          /* #1E293B */
.text-success              /* #10B981 */
.text-warning              /* #F59E0B */
.text-error                /* #EF4444 */
```

---

## 📏 Spacing & Typography Utilities

### Spacing (4px Grid)
```css
.spacing--xs               /* 4px margin-top */
.spacing--sm               /* 8px margin-top */
.spacing--md               /* 16px margin-top */
.spacing--lg               /* 24px margin-top */
.spacing--xl               /* 32px margin-top */

.px-4                      /* 16px horizontal padding */
.py-3                      /* 12px vertical padding */
.gap-2                     /* 8px gap in flexbox/grid */
```

### Responsive Container
```css
.container                 /* Max-width 1200px, centered */
                           /* Padding: 20px (desktop) */
                           /* Padding: 16px (tablet) */
                           /* Padding: 12px (mobile) */
```

### Responsive Grid
```css
.grid                      /* 12-column grid */
.grid__col--1              /* Span 1 column */
.grid__col--2              /* Span 2 columns */
.grid__col--3              /* Span 3 columns */
.grid__col--4              /* Span 4 columns */
.grid__col--6              /* Span 6 columns */
.grid__col--8              /* Span 8 columns */
.grid__col--12             /* Span 12 columns (full) */
```

---

## 🎯 Responsive Breakpoints

### Media Query Reference
```css
/* Desktop (1024px+) */
/* No media query needed */

/* Tablet (768px - 1024px) */
@media (max-width: 1024px) { ... }

/* Mobile (480px - 768px) */
@media (max-width: 768px) { ... }

/* Compact (<480px) */
@media (max-width: 480px) { ... }
```

---

## 💡 Common Patterns

### Pattern 1: Service Card Grid
```html
<div class="grid">
  <div class="grid__col--4">
    <div class="service-card">
      <div class="service-card-icon">🏘️</div>
      <div class="service-card-title">Property Tax</div>
      <div class="service-card-description">Assessment & payment</div>
      <span class="service-badge">⏱ 3-5 days</span>
    </div>
  </div>
</div>
```

### Pattern 2: Status Display
```html
<div class="app-status-card status-pending">
  <div class="service-card-title">Property Tax</div>
  <div class="app-id-monospace">APP-2024-00156</div>
  <div class="status-badge pending">⏳ Pending</div>
  <div class="sla-progress">
    <div class="sla-progress__fill" style="width: 40%;"></div>
  </div>
</div>
```

### Pattern 3: Timeline
```html
<div class="timeline-item">
  <div class="timeline-marker active">●</div>
  <div class="timeline-content">
    <div class="timeline-title">Document Verification</div>
    <div class="timeline-description">In progress</div>
    <div class="timeline-timestamp">2024-10-22 02:15 PM</div>
  </div>
</div>
```

### Pattern 4: Button Group
```html
<button class="btn btn--primary">Submit Application</button>
<button class="btn btn--secondary">Save Draft</button>
<button class="btn btn--ghost">Cancel</button>
```

### Pattern 5: Info Box
```html
<div class="form-info-box">
  <strong>📌 Demo Mode Active</strong>
  <p>Fields are pre-filled with sample data for judges.</p>
</div>
```

---

## ⚡ Performance Tips

### GPU-Accelerated Animations
```css
/* Fast (GPU) */
.service-card:hover {
  transform: translateY(-2px);  ✓ GPU
  opacity: 0.95;                ✓ GPU
}

/* Slow (CPU) */
.service-card:hover {
  left: 2px;                    ✗ CPU (reflow)
  width: 102%;                  ✗ CPU (reflow)
  box-shadow: ...;              ✓ GPU (acceptable)
}
```

### CSS Variable Performance
```css
:root {
  --color-primary: #0B2545;
  --color-accent: #D97706;
}

/* Use variables for consistency & maintenance */
.btn--primary {
  background: var(--color-accent);
}
```

---

## 🔍 Debugging Checklist

- [ ] Colors match GIGW 3.0 palette exactly
- [ ] Monospace fonts applied to IDs/timestamps
- [ ] Status badges have correct color + background
- [ ] SLA progress bars smooth on hover/animation
- [ ] Timeline markers glow correctly on active state
- [ ] Cards lift on hover (not jumpy)
- [ ] Responsive breakpoints work at 480px, 768px, 1024px
- [ ] No console errors in DevTools
- [ ] Contrast ratios meet WCAG AA (≥7:1)
- [ ] Focus indicators visible on keyboard nav

---

## 📚 Additional Resources

**Full Documentation:**
- `GIGW_3.0_ARCHITECTURE.md` — Complete CSS spec with code samples
- `ARCHITECTURE_ANALYSIS.md` — Deep dive into design decisions

**Quick Reference:**
- `IMPLEMENTATION_GUIDE.md` — Component usage examples
- `components.py` — Python function implementations

---

**Built for production use. Copy-paste ready! 🚀**
