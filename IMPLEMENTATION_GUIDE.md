# GIGW 3.0 E-Service Portal: Implementation Guide
## Innovexa Codefiesta 5.0 — Team Quick Start

---

## 📦 Quick Setup (5 minutes)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Portal
```bash
streamlit run app.py
```

Visit `http://localhost:8501` in your browser.

---

## 🎨 Key Design Components

### 1. **Color Palette (GIGW 3.0)**
```
Primary Navy:    #0B2545    (Trust, authority)
Accent Saffron:  #D97706    (Energy, progress)
Neutral 50:      #F8FAFC    (Backgrounds)
Neutral 800:     #1E293B    (Text)
Success:         #10B981    (Approved)
Warning:         #F59E0B    (Pending)
Error:           #EF4444    (Rejected)
Info:            #3B82F6    (Information)
```

### 2. **Typography System**
```
Headlines:    Roboto/Segoe UI, 600-700 weight
Body:         Roboto/Segoe UI, 400 weight
Data/IDs:     JetBrains Mono, 500 weight (for app IDs, timestamps)
```

### 3. **Spacing Grid (4px baseline)**
```
xs: 4px    | sm: 8px   | md: 16px  | lg: 24px  | xl: 32px
```

---

## 🏗️ Architecture Overview

### File Structure
```
e-service-portal/
├── app.py                          # Main Streamlit entry
├── components.py                   # Reusable UI components
├── requirements.txt                # Python dependencies
├── .streamlit/
│   └── config.toml                # Streamlit theme config
├── GIGW_3.0_ARCHITECTURE.md       # Design spec (this file parent)
└── IMPLEMENTATION_GUIDE.md        # This file
```

### Component Library (components.py)

**Available Functions:**

1. **`render_service_card(title, description, icon, processing_time, status, action_label, key)`**
   - Used in: Services Catalog, Homepage
   - Returns: Boolean (True if clicked)

2. **`render_app_status_card(app_id, service_name, status, submitted_date, current_stage, sla_total_days, days_elapsed, last_updated)`**
   - Used in: My Applications tab
   - Shows: Live SLA progress with visual bar

3. **`render_timeline_stepper(stages)`**
   - Used in: SLA Tracker tab
   - Stages format: `[{"name", "description", "timestamp", "status", "sla_hours"}, ...]`

4. **`render_application_table(applications)`**
   - Used in: Applications list view
   - Format: `[{"app_id", "service", "status", "submitted", "current_stage", "days_elapsed", "sla_total"}, ...]`

5. **`render_autofill_form(service_type, demo_mode)`**
   - Used in: Application forms
   - Supports: "property_tax", "birth_cert", "license_renewal"

6. **`render_metric_cards(metrics)`**
   - Used in: Dashboard metrics
   - Format: `[{"label", "value", "change", "icon"}, ...]`

7. **`render_info_box(title, content, type)`**
   - Types: "info", "warning", "success", "error"

---

## 🎭 Demo Mode Features for Judges

### Enable Demo Auto-Fill
```python
if st.session_state.demo_mode:
    form_data = render_autofill_form("property_tax", demo_mode=True)
    # Pre-populated with realistic government service data
```

### Auto-Fill Data by Service
```
property_tax:
  - Full name: Rajesh Kumar Sharma
  - Email: rajesh.sharma@example.gov.in
  - Property ID: MP-BPL-2024-00156-A

birth_cert:
  - Full name: Priya Desai
  - DOB: 15-03-1995
  - Father: Vikram Desai

license_renewal:
  - Full name: Anil Verma
  - License#: DL-2018-00234-A
  - Type: Light Motor Vehicle (LMV)
```

### Timeline Replay (for judges)
```python
st.button("⏭ Advance Stage", key="advance_stage")
# Updates SLA timeline for demo walkthrough
```

---

## 📝 Common Implementation Patterns

### Pattern 1: Service Catalog
```python
import streamlit as st
from components import render_service_card

services = [
    {
        "icon": "🏘️",
        "title": "Property Tax",
        "desc": "Assess & pay property tax online",
        "sla": "3-5 days",
        "key": "property_tax"
    }
]

for svc in services:
    if render_service_card(
        title=svc["title"],
        description=svc["desc"],
        icon=svc["icon"],
        processing_time=svc["sla"],
        key=f"apply_{svc['key']}"
    ):
        st.switch_page("pages/02_📝_My_Applications.py")
```

### Pattern 2: Application Status Display
```python
from components import render_app_status_card

render_app_status_card(
    app_id="APP-2024-00156",
    service_name="Property Tax Assessment",
    status="pending",
    submitted_date="2024-10-20",
    current_stage="Document Verification",
    sla_total_days=10,
    days_elapsed=4
)
```

### Pattern 3: SLA Timeline
```python
from components import render_timeline_stepper

stages = [
    {
        "name": "Application Submitted",
        "description": "Your application received",
        "timestamp": "2024-10-20 10:30 AM",
        "status": "completed"
    },
    {
        "name": "Document Verification",
        "description": "Documents under review",
        "timestamp": "2024-10-22 02:15 PM",
        "status": "active"
    },
    {
        "name": "Officer Review",
        "description": "Awaiting officer assessment",
        "timestamp": None,
        "status": "pending"
    }
]

render_timeline_stepper(stages)
```

---

## 🎯 CSS Class Reference

### Service Cards
```css
.service-card              /* Main card container */
.service-card:hover        /* Hover animation */
.service-card-icon         /* Navy gradient icon box */
.service-card-title        /* Service name (600wt) */
.service-card-description  /* Description text (light) */
.service-badge             /* SLA/Status badge */
```

### App Status
```css
.app-status-card           /* Card with left border */
.app-status-card.status-approved    /* Green left border */
.app-status-card.status-pending     /* Amber left border */
.app-status-card.status-rejected    /* Red left border */
.app-id-monospace          /* Monospace font for IDs */
.status-badge              /* Status indicator */
```

### Timeline
```css
.timeline-item             /* Each stage container */
.timeline-marker           /* Status circle (✓, ●, ○) */
.timeline-marker.completed /* Green background */
.timeline-marker.active    /* Saffron background + glow */
.timeline-marker.pending   /* Gray background */
.timeline-content          /* Stage info box */
.timeline-timestamp        /* Monospace date/time */
```

### Tables
```css
.data-table                /* Table wrapper */
.data-table thead          /* Navy gradient header */
.data-table tbody tr:hover /* Saffron tint on hover */
.data-table__cell-app-id   /* Monospace app ID */
.data-table__cell-status   /* Status badge cell */
```

---

## 🔧 Customization Guide

### Change Brand Colors
Edit `app.py`, section "CUSTOM CSS INJECTION":
```python
--color-primary-navy: #0B2545;      # ← Change this
--color-accent-saffron: #D97706;    # ← Or this
```

### Add New Service Type
1. Add to `demo_data` in `components.py`:
```python
"your_service": {
    "full_name": "Demo Name",
    "email": "demo@gov.in",
    # ... more fields
}
```

2. Use in form:
```python
form_data = render_autofill_form("your_service", demo_mode=True)
```

### Modify SLA Timeline
Edit `stages` list in `app.py`:
```python
stages = [
    {"name": "Stage 1", "description": "...", "status": "completed"},
    {"name": "Stage 2", "description": "...", "status": "active"},
]
```

### Adjust Responsive Breakpoints
Edit CSS in `app.py`:
```css
@media (max-width: 768px) {  /* ← Tablet */
    /* Override styles here */
}

@media (max-width: 480px) {  /* ← Mobile */
    /* Override styles here */
}
```

---

## ✅ Pre-Judge Checklist

- [ ] **Visual Polish**
  - [ ] All colors match GIGW 3.0 palette
  - [ ] No placeholder text (use realistic data)
  - [ ] Consistent spacing (4px grid)
  - [ ] Shadows/rounded corners match spec

- [ ] **Functionality**
  - [ ] Demo mode toggles auto-fill
  - [ ] All tabs load without errors
  - [ ] SLA progress bars animate smoothly
  - [ ] Timeline updates correctly
  - [ ] Service cards are clickable

- [ ] **Mobile Responsiveness**
  - [ ] Test on phone-sized viewport
  - [ ] Tables don't overflow
  - [ ] Buttons are thumb-friendly
  - [ ] Text is readable

- [ ] **Accessibility**
  - [ ] High contrast (WCAG AA)
  - [ ] Tab navigation works
  - [ ] Alt text on images
  - [ ] No color-only indicators

- [ ] **Performance**
  - [ ] Initial load < 3 seconds
  - [ ] No console errors
  - [ ] Smooth scrolling
  - [ ] Demo data loads instantly

---

## 🚀 Running for Hackathon Judges

```bash
# Terminal
streamlit run app.py

# Browser
# Open http://localhost:8501

# Show judges:
1. Click "Demo Mode" toggle in sidebar
2. Go to "Services" tab → Click any service
3. Show auto-filled form
4. Switch to "My Applications" tab → Show SLA tracker
5. Go to "SLA Tracker" tab → Show timeline progression
```

**Total demo walkthrough: ~2 minutes**

---

## 📊 Success Metrics for Judging

| Metric | Target | Check |
|--------|--------|-------|
| Visual Fidelity | Court-grade gov UI | ✓ Navy + Saffron, clean cards |
| SLA Transparency | Real-time progress | ✓ Timeline + bars + timestamps |
| Mobile-First | Responsive grid | ✓ Works at 480px+ |
| Accessibility | WCAG AA | ✓ Contrast, keyboard nav |
| Demo UX | < 2 min walkthrough | ✓ One-click auto-fill |
| Code Quality | Modular + documented | ✓ Component library |

---

## 🐛 Troubleshooting

### Issue: Styles not applying
**Solution:** Clear Streamlit cache
```bash
streamlit cache clear
streamlit run app.py
```

### Issue: Demo mode not showing pre-filled data
**Solution:** Check `demo_mode` in `st.session_state`
```python
st.write(st.session_state.demo_mode)  # Should be True
```

### Issue: Timeline doesn't update
**Solution:** Use `st.rerun()` after stage change
```python
if st.button("Advance Stage"):
    stages[1]['status'] = 'completed'
    st.rerun()
```

### Issue: Table overflowing on mobile
**Solution:** Ensure responsive CSS is loaded
```python
# Verify in browser DevTools that @media queries apply
```

---

## 📚 Additional Resources

- **GIGW 3.0 Full Spec:** `GIGW_3.0_ARCHITECTURE.md`
- **Streamlit Docs:** https://docs.streamlit.io
- **UX4G Guidelines:** https://www.uiic.gov.in/ux4g
- **Government Portal Examples:** https://www.india.gov.in

---

## ✍️ Team Notes

**Built for:** Innovexa Codefiesta 5.0  
**Compliance:** GIGW 3.0 + UX4G Standards  
**Current Model:** Claude Haiku 4.5  
**Last Updated:** 2024-10-28  

**Ready to demo:** Run `streamlit run app.py` and show judges! 🎉

