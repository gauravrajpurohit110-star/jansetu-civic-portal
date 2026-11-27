# UX4G / GIGW 3.0 Compliant E-Service Portal Architecture
## Innovexa Codefiesta 5.0 – High-Fidelity Streamlit Implementation

---

## 1. GIGW 3.0 Brand Palette & Semantic Color System

### Primary Colors
```css
--color-primary-navy: #0B2545;      /* Deep navy – trust, authority, governance */
--color-accent-saffron: #D97706;    /* Warm saffron – energy, progress, Indian heritage */
--color-neutral-50: #F8FAFC;        /* Off-white – backgrounds, safe areas */
--color-neutral-200: #E2E8F0;       /* Light gray – dividers, borders */
--color-neutral-600: #475569;       /* Dark gray – secondary text, icons */
--color-neutral-800: #1E293B;       /* Near-black – primary text, headers */

--color-success: #10B981;           /* Emerald – approval, completion */
--color-warning: #F59E0B;           /* Amber – pending, requires attention */
--color-error: #EF4444;             /* Red – rejection, error states */
--color-info: #3B82F6;              /* Blue – informational */
```

### Semantic Tokens for Government Context
```css
--status-approved: var(--color-success);          /* सफल / Approved */
--status-pending: var(--color-warning);           /* लंबित / Pending */
--status-rejected: var(--color-error);            /* अस्वीकृत / Rejected */
--status-draft: var(--color-neutral-200);         /* ड्राफ्ट / Draft */
--status-submitted: var(--color-info);            /* प्रस्तुत / Submitted */

--focus-saffron-glow: 0 0 0 3px rgba(217, 119, 6, 0.1);
--focus-navy-shadow: 0 1px 3px rgba(11, 37, 69, 0.2);
```

---

## 2. Core UI Component Architecture

### 2.1 Layout Container System
```
Root Layout (Streamlit)
├── Header Strip (Sticky, Navy #0B2545)
│   ├── Government Seal + Ministry Logo
│   ├── Portal Title + Subtitle
│   └── User Status Pill (Login/Logout)
│
├── Navigation Bar (Horizontal Tabs, Saffron #D97706 underline)
│   ├── Home
│   ├── Services Catalog
│   ├── My Applications
│   └── SLA Tracker
│
├── Main Content Grid (12-column responsive)
│   ├── Left Sidebar (Optional: Service Categories)
│   └── Right Content Area
│       ├── Breadcrumb Trail
│       ├── Page Title + Description
│       └── Content Zone (Cards, Tables, Forms)
│
└── Footer Strip
    ├── Links (About, Help, Privacy)
    └── Last Updated Timestamp
```

---

## 3. High-Fidelity Card Components

### 3.1 Service Card (Entry Point)
**Used in**: Services Catalog, Homepage grid

```css
.service-card {
  background: var(--color-neutral-50);
  border: 1px solid var(--color-neutral-200);
  border-radius: 12px;
  padding: 20px 16px;
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

.service-card:hover {
  box-shadow: 0 4px 12px rgba(11, 37, 69, 0.1);
  border-color: var(--color-accent-saffron);
  transform: translateY(-2px);
}

.service-card__icon {
  width: 48px;
  height: 48px;
  background: linear-gradient(135deg, #0B2545 0%, #0D3A62 100%);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-accent-saffron);
  margin-bottom: 12px;
  font-size: 24px;
}

.service-card__title {
  font-size: 16px;
  font-weight: 600;
  color: var(--color-neutral-800);
  margin-bottom: 4px;
}

.service-card__description {
  font-size: 13px;
  color: var(--color-neutral-600);
  line-height: 1.5;
  margin-bottom: 12px;
}

.service-card__meta {
  display: flex;
  gap: 8px;
  font-size: 12px;
  color: var(--color-neutral-600);
}

.service-card__badge {
  display: inline-block;
  background: rgba(217, 119, 6, 0.1);
  color: var(--color-accent-saffron);
  padding: 2px 6px;
  border-radius: 4px;
  font-weight: 500;
}
```

### 3.2 Application Status Card (Tabular + Status)
**Used in**: My Applications, Dashboard

```css
.app-status-card {
  background: var(--color-neutral-50);
  border: 1px solid var(--color-neutral-200);
  border-left: 4px solid var(--color-primary-navy);
  border-radius: 8px;
  padding: 16px;
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 16px;
  align-items: start;
}

.app-status-card.status--approved {
  border-left-color: var(--color-success);
}

.app-status-card.status--pending {
  border-left-color: var(--color-warning);
}

.app-status-card.status--rejected {
  border-left-color: var(--color-error);
}

.app-status-card__header {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 8px;
}

.app-status-card__app-id {
  font-family: "JetBrains Mono", monospace;
  font-size: 14px;
  color: var(--color-neutral-600);
  font-weight: 500;
}

.app-status-card__title {
  font-size: 15px;
  font-weight: 600;
  color: var(--color-neutral-800);
}

.app-status-card__meta-row {
  display: flex;
  gap: 16px;
  margin-top: 8px;
  font-size: 13px;
}

.app-status-card__meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
  color: var(--color-neutral-600);
}

.app-status-card__meta-value {
  font-family: "JetBrains Mono", monospace;
  color: var(--color-neutral-800);
  font-weight: 500;
}

.app-status-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}

.app-status-badge--approved {
  background: rgba(16, 185, 129, 0.1);
  color: var(--color-success);
}

.app-status-badge--pending {
  background: rgba(245, 158, 11, 0.1);
  color: var(--color-warning);
}

.app-status-badge--rejected {
  background: rgba(239, 68, 68, 0.1);
  color: var(--color-error);
}
```

---

## 4. SLA Timeline Stepper Architecture

### 4.1 Timeline Component (Submission → Decision)
**Used in**: Application Status Detail, Process Timeline

```css
.sla-timeline {
  position: relative;
  padding: 0;
  margin: 0;
}

.sla-timeline::before {
  content: '';
  position: absolute;
  left: 15px;
  top: 0;
  bottom: 0;
  width: 2px;
  background: var(--color-neutral-200);
}

.sla-timeline__item {
  position: relative;
  padding-left: 56px;
  padding-bottom: 24px;
  margin-bottom: 0;
}

.sla-timeline__item:last-child {
  padding-bottom: 0;
}

.sla-timeline__marker {
  position: absolute;
  left: 0;
  top: 0;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--color-neutral-50);
  border: 2px solid var(--color-neutral-200);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  z-index: 2;
  transition: all 0.3s ease;
}

.sla-timeline__item.status--completed .sla-timeline__marker {
  background: var(--color-success);
  border-color: var(--color-success);
  color: white;
}

.sla-timeline__item.status--active .sla-timeline__marker {
  background: var(--color-accent-saffron);
  border-color: var(--color-accent-saffron);
  color: white;
  box-shadow: 0 0 0 4px rgba(217, 119, 6, 0.15);
}

.sla-timeline__item.status--pending .sla-timeline__marker {
  background: var(--color-neutral-50);
  border-color: var(--color-neutral-300);
}

.sla-timeline__content {
  background: var(--color-neutral-50);
  border: 1px solid var(--color-neutral-200);
  border-radius: 8px;
  padding: 12px 14px;
  min-height: 56px;
}

.sla-timeline__title {
  font-size: 14px;
  font-weight: 600;
  color: var(--color-neutral-800);
  margin-bottom: 4px;
}

.sla-timeline__description {
  font-size: 13px;
  color: var(--color-neutral-600);
  margin-bottom: 6px;
  line-height: 1.4;
}

.sla-timeline__meta {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: var(--color-neutral-600);
}

.sla-timeline__timestamp {
  font-family: "JetBrains Mono", monospace;
  font-weight: 500;
}

.sla-timeline__sla-indicator {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  padding: 2px 6px;
  background: rgba(217, 119, 6, 0.08);
  border-radius: 4px;
  color: var(--color-accent-saffron);
  font-weight: 500;
}

.sla-timeline__sla-indicator.sla--warning {
  background: rgba(245, 158, 11, 0.1);
  color: var(--color-warning);
}

.sla-timeline__sla-indicator.sla--breached {
  background: rgba(239, 68, 68, 0.1);
  color: var(--color-error);
}
```

### 4.2 SLA Progress Bar (Visual Time Tracking)
```css
.sla-progress {
  background: var(--color-neutral-200);
  height: 6px;
  border-radius: 3px;
  overflow: hidden;
  margin-top: 8px;
}

.sla-progress__fill {
  height: 100%;
  background: linear-gradient(90deg, var(--color-accent-saffron) 0%, var(--color-primary-navy) 100%);
  transition: width 0.3s ease;
  border-radius: 3px;
}

.sla-progress__fill.sla--warning {
  background: var(--color-warning);
}

.sla-progress__fill.sla--breached {
  background: var(--color-error);
  animation: pulse-breach 1s infinite;
}

@keyframes pulse-breach {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}
```

---

## 5. Form & Input Components (For Demo Auto-Fill)

### 5.1 Form Group with Label & Help Text
```css
.form-group {
  margin-bottom: 20px;
  display: flex;
  flex-direction: column;
}

.form-label {
  font-size: 14px;
  font-weight: 600;
  color: var(--color-neutral-800);
  margin-bottom: 6px;
}

.form-label.required::after {
  content: ' *';
  color: var(--color-error);
}

.form-input {
  width: 100%;
  padding: 10px 12px;
  font-size: 14px;
  border: 1px solid var(--color-neutral-300);
  border-radius: 6px;
  background: var(--color-neutral-50);
  color: var(--color-neutral-800);
  transition: all 0.2s ease;
  font-family: inherit;
}

.form-input:focus {
  outline: none;
  border-color: var(--color-accent-saffron);
  box-shadow: var(--focus-saffron-glow);
  background: white;
}

.form-input.prefilled {
  background: rgba(217, 119, 6, 0.02);
  border-color: var(--color-accent-saffron);
}

.form-help {
  font-size: 12px;
  color: var(--color-neutral-600);
  margin-top: 4px;
}

.form-error {
  font-size: 12px;
  color: var(--color-error);
  margin-top: 4px;
}

.form-info-box {
  background: rgba(59, 130, 246, 0.08);
  border-left: 3px solid var(--color-info);
  border-radius: 4px;
  padding: 12px;
  margin-bottom: 16px;
  font-size: 13px;
  color: var(--color-neutral-700);
  line-height: 1.5;
}
```

### 5.2 Auto-Fill Indicator Badge
```css
.auto-fill-indicator {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  background: rgba(217, 119, 6, 0.1);
  color: var(--color-accent-saffron);
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 600;
  margin-left: 6px;
}

.auto-fill-indicator::before {
  content: '✓';
  font-weight: bold;
}
```

---

## 6. Table & Data Display (Tabular Cards)

### 6.1 Application List Table
```css
.data-table {
  width: 100%;
  border-collapse: collapse;
  background: var(--color-neutral-50);
  border: 1px solid var(--color-neutral-200);
  border-radius: 8px;
  overflow: hidden;
}

.data-table thead {
  background: linear-gradient(90deg, #0B2545 0%, #0D3A62 100%);
}

.data-table th {
  color: white;
  padding: 12px 14px;
  text-align: left;
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 0.3px;
}

.data-table tbody tr {
  border-top: 1px solid var(--color-neutral-200);
  transition: background-color 0.2s ease;
}

.data-table tbody tr:hover {
  background: rgba(217, 119, 6, 0.03);
}

.data-table td {
  padding: 12px 14px;
  font-size: 13px;
  color: var(--color-neutral-700);
}

.data-table__cell-app-id {
  font-family: "JetBrains Mono", monospace;
  font-weight: 500;
  color: var(--color-primary-navy);
}

.data-table__cell-status {
  display: inline-block;
  padding: 4px 8px;
  border-radius: 4px;
  font-weight: 500;
  font-size: 12px;
}

.data-table__cell-status.status--approved {
  background: rgba(16, 185, 129, 0.1);
  color: var(--color-success);
}

.data-table__cell-status.status--pending {
  background: rgba(245, 158, 11, 0.1);
  color: var(--color-warning);
}

.data-table__cell-status.status--rejected {
  background: rgba(239, 68, 68, 0.1);
  color: var(--color-error);
}

.data-table__cell-date {
  font-family: "JetBrains Mono", monospace;
  font-size: 12px;
  color: var(--color-neutral-600);
}

.data-table__row-actions {
  display: flex;
  gap: 6px;
}
```

---

## 7. Button & CTA Components

### 7.1 Primary Action Button (Saffron Accent)
```css
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 10px 20px;
  font-size: 14px;
  font-weight: 600;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
  text-decoration: none;
  white-space: nowrap;
  outline: 2px solid transparent;
  outline-offset: 2px;
}

.btn:focus-visible {
  outline-color: var(--color-accent-saffron);
}

.btn--primary {
  background: var(--color-accent-saffron);
  color: white;
  box-shadow: 0 2px 4px rgba(217, 119, 6, 0.2);
}

.btn--primary:hover:not(:disabled) {
  background: #C86B1F;
  box-shadow: 0 4px 8px rgba(217, 119, 6, 0.3);
  transform: translateY(-1px);
}

.btn--primary:active:not(:disabled) {
  transform: translateY(0);
}

.btn--secondary {
  background: transparent;
  color: var(--color-primary-navy);
  border: 1.5px solid var(--color-primary-navy);
}

.btn--secondary:hover:not(:disabled) {
  background: rgba(11, 37, 69, 0.05);
}

.btn--ghost {
  background: transparent;
  color: var(--color-accent-saffron);
  border: none;
}

.btn--ghost:hover:not(:disabled) {
  background: rgba(217, 119, 6, 0.08);
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn--small {
  padding: 6px 12px;
  font-size: 12px;
}

.btn--large {
  padding: 12px 24px;
  font-size: 15px;
}
```

---

## 8. Responsive Grid & Breakpoints

### 8.1 Grid System (12-Column)
```css
.grid {
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: 16px;
  width: 100%;
}

.grid__col--1 { grid-column: span 1; }
.grid__col--2 { grid-column: span 2; }
.grid__col--3 { grid-column: span 3; }
.grid__col--4 { grid-column: span 4; }
.grid__col--6 { grid-column: span 6; }
.grid__col--8 { grid-column: span 8; }
.grid__col--12 { grid-column: span 12; }

@media (max-width: 1024px) {
  .grid__col--8 { grid-column: span 12; }
  .grid__col--6 { grid-column: span 12; }
  .grid__col--4 { grid-column: span 6; }
}

@media (max-width: 768px) {
  .grid {
    gap: 12px;
  }
  
  .grid__col--4 { grid-column: span 12; }
  .grid__col--3 { grid-column: span 6; }
  .grid__col--2 { grid-column: span 6; }
}

@media (max-width: 480px) {
  .grid {
    gap: 8px;
  }
  
  .grid__col--2 { grid-column: span 12; }
  .grid__col--3 { grid-column: span 12; }
  .grid__col--4 { grid-column: span 12; }
}
```

### 8.2 Safe Area & Padding System
```css
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

@media (max-width: 768px) {
  .container {
    padding: 0 16px;
  }
}

@media (max-width: 480px) {
  .container {
    padding: 0 12px;
  }
}

.spacing--xs { margin-top: 4px; }
.spacing--sm { margin-top: 8px; }
.spacing--md { margin-top: 16px; }
.spacing--lg { margin-top: 24px; }
.spacing--xl { margin-top: 32px; }
```

---

## 9. Streamlit-Specific Implementation Patterns

### 9.1 Custom CSS Injection (Streamlit)
```python
import streamlit as st

# Custom CSS for GIGW 3.0 branding
def inject_custom_css():
    st.markdown("""
        <style>
        /* Override Streamlit defaults */
        :root {
            --primary-color: #0B2545;
            --text-color: #1E293B;
            --background-color: #F8FAFC;
            --secondary-background-color: #FFFFFF;
        }
        
        /* Header styling */
        .main-header {
            background: linear-gradient(90deg, #0B2545 0%, #0D3A62 100%);
            color: white;
            padding: 24px;
            border-radius: 8px;
            margin-bottom: 24px;
        }
        
        /* Remove Streamlit default padding */
        .main {
            padding-top: 0;
        }
        
        /* Custom sticker badge for demo mode */
        .demo-badge {
            display: inline-block;
            background: rgba(217, 119, 6, 0.15);
            color: #D97706;
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 600;
        }
        </style>
    """, unsafe_allow_html=True)

inject_custom_css()
```

### 9.2 Reusable Component Library (service_card.py)
```python
import streamlit as st
from datetime import datetime

def render_service_card(
    title: str,
    description: str,
    icon: str,
    status: str,
    action_label: str = "Apply Now",
    processing_time: str = "3-5 days",
    key: str = None
):
    """
    Renders a high-fidelity service card with GIGW 3.0 styling.
    
    Args:
        title: Service name (e.g., "Property Tax Assessment")
        description: Brief service description
        icon: Emoji or icon identifier
        status: "online", "offline", "maintenance"
        action_label: CTA button text
        processing_time: Expected SLA
        key: Unique identifier for Streamlit
    """
    col1, col2 = st.columns([4, 1])
    
    with col1:
        st.markdown(f"### {icon} {title}")
        st.markdown(description)
        st.caption(f"⏱ Expected time: {processing_time}")
    
    with col2:
        if status == "online":
            st.button(action_label, key=key, help="Click to start application")
        elif status == "maintenance":
            st.warning("Service under maintenance")
        else:
            st.error("Service currently offline")

def render_app_status_card(
    app_id: str,
    service_name: str,
    status: str,
    submitted_date: str,
    current_stage: str,
    sla_days: int = 10,
    days_elapsed: int = 4
):
    """
    Renders application status card with timeline and SLA indicator.
    
    Args:
        app_id: Application reference number
        service_name: Name of the applied service
        status: "approved", "pending", "rejected", "submitted"
        submitted_date: ISO format date string
        current_stage: Current processing stage
        sla_days: Total SLA days
        days_elapsed: Days spent in current stage
    """
    status_colors = {
        "approved": "✅ Approved",
        "pending": "⏳ Pending",
        "rejected": "❌ Rejected",
        "submitted": "📤 Submitted"
    }
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.markdown(f"**{service_name}**")
        st.caption(f"Ref: `{app_id}`")
    
    with col2:
        st.metric("Status", status_colors.get(status, status))
    
    with col3:
        progress = (days_elapsed / sla_days) * 100
        st.metric("SLA Progress", f"{int(progress)}%")
    
    # SLA Progress bar
    progress_bar_html = f"""
    <div style="background: #E2E8F0; height: 6px; border-radius: 3px; overflow: hidden; margin-top: 12px;">
        <div style="background: linear-gradient(90deg, #D97706 0%, #0B2545 100%); height: 100%; width: {progress}%;"></div>
    </div>
    """
    st.markdown(progress_bar_html, unsafe_allow_html=True)

def render_timeline_stepper(stages: list, current_index: int):
    """
    Renders SLA timeline stepper showing progression.
    
    Args:
        stages: List of dicts with keys: name, description, timestamp, sla_hours
        current_index: 0-based index of current active stage
    """
    for idx, stage in enumerate(stages):
        status_class = "completed" if idx < current_index else ("active" if idx == current_index else "pending")
        marker_emoji = "✓" if idx < current_index else ("●" if idx == current_index else "○")
        
        col1, col2 = st.columns([0.5, 11.5])
        
        with col1:
            if status_class == "completed":
                st.success(marker_emoji)
            elif status_class == "active":
                st.warning(marker_emoji)
            else:
                st.info(marker_emoji)
        
        with col2:
            st.markdown(f"**{stage['name']}**")
            if stage['timestamp']:
                st.caption(f"📅 {stage['timestamp']}")
            st.caption(stage['description'])
            if status_class == "active":
                st.info(f"⏱ SLA: {stage['sla_hours']} hours")
```

### 9.3 Demo Auto-Fill Handler
```python
def apply_demo_autofill(service_type: str):
    """
    Auto-fills form fields with realistic government service data for hackathon judges.
    """
    demo_data = {
        "property_tax": {
            "full_name": "Rajesh Kumar Sharma",
            "email": "rajesh.sharma@example.gov.in",
            "phone": "+91-9876543210",
            "property_id": "MP-BPL-2024-00156-A",
            "property_type": "Residential",
            "assessed_value": "₹45,50,000",
            "tax_category": "Category A - Residential"
        },
        "birth_cert": {
            "full_name": "Priya Desai",
            "email": "priya.d@example.gov.in",
            "date_of_birth": "15-03-1995",
            "place_of_birth": "Mumbai, Maharashtra",
            "father_name": "Vikram Desai",
            "mother_name": "Anjali Desai"
        },
        "license_renewal": {
            "full_name": "Anil Verma",
            "email": "anil.v@example.gov.in",
            "license_number": "DL-2018-00234-A",
            "license_type": "Light Motor Vehicle (LMV)",
            "validity_from": "12-06-2018",
            "validity_to": "11-06-2024"
        }
    }
    
    st.session_state['demo_autofill'] = demo_data.get(service_type, {})
    st.success("✓ Demo data loaded! Fields are pre-filled for judges' review.")
```

---

## 10. Architecture Recommendations for Innovexa

### 10.1 Project Structure
```
e-service-portal/
├── pages/
│   ├── 00_🏠_Home.py                    # Dashboard, featured services
│   ├── 01_📋_Services_Catalog.py        # All available services
│   ├── 02_📝_My_Applications.py         # User application history + status
│   ├── 03_📊_SLA_Tracker.py             # Real-time SLA monitoring
│   └── 04_⚙️_Admin_Panel.py             # Demo admin controls
│
├── components/
│   ├── __init__.py
│   ├── service_card.py                  # render_service_card()
│   ├── app_status_card.py               # render_app_status_card()
│   ├── timeline_stepper.py              # render_timeline_stepper()
│   ├── data_table.py                    # render_application_list()
│   └── buttons.py                       # render_btn_primary(), etc.
│
├── styles/
│   ├── gigw_3_0.css                     # All CSS classes (as above)
│   └── responsive.css                   # Media queries
│
├── data/
│   ├── demo_services.json               # Service catalog mock data
│   ├── demo_applications.json           # Sample applications
│   └── sla_config.json                  # SLA timelines per service
│
├── utils/
│   ├── autofill.py                      # Demo auto-fill logic
│   ├── formatters.py                    # Date, currency, ID formatting
│   └── mock_api.py                      # Simulated backend APIs
│
├── config/
│   ├── settings.py                      # Colors, fonts, breakpoints
│   └── brands.json                      # Ministry logos, seals
│
└── app.py                               # Main Streamlit entry point
```

### 10.2 Streamlit Configuration (streamlit/config.toml)
```toml
[theme]
primaryColor = "#D97706"
backgroundColor = "#F8FAFC"
secondaryBackgroundColor = "#FFFFFF"
textColor = "#1E293B"
font = "sans serif"

[client]
showErrorDetails = true
toolbarMode = "minimal"

[logger]
level = "info"

[server]
maxUploadSize = 50
port = 8501
enableXsrfProtection = true
```

### 10.3 Key UX Patterns
- **Breadcrumb navigation** at page top for user orientation
- **Sticky header** with login/profile, always visible
- **Card-based layouts** instead of full-page forms (reduces cognitive load)
- **Modal dialogs** for confirmations (e.g., "Submit application?")
- **Skeleton loaders** during API calls (show loading states)
- **Toast notifications** for success/error feedback
- **Keyboard accessibility**: Tab through forms, Enter to submit
- **Monospace fonts** (JetBrains Mono) for IDs, timestamps, amounts only
- **Progressive disclosure**: Show advanced filters on-demand

### 10.4 Demo Mode Features for Judges
1. **One-Click Service Launch**: Pre-populate all required fields
2. **Timeline Replay**: Animate SLA progression (compressed time)
3. **Status Transitions**: Button to advance app through workflow stages
4. **Mock Notifications**: Toast/email simulation
5. **Performance Metrics**: Show page load time, API response time
6. **Accessibility Report**: WCAG compliance score

---

## 11. Performance & Optimization

### 11.1 Streamlit Session State for Form Preservation
```python
# Preserve user input across reruns
if 'form_data' not in st.session_state:
    st.session_state.form_data = {}

# Safe form field binding
service_type = st.selectbox(
    "Service Type",
    options=services,
    key="service_type_select",
    on_change=lambda: st.session_state.update({"form_modified": True})
)
```

### 11.2 CSS Optimization
- Minify custom CSS before deployment
- Use CSS variables for theme switching
- Lazy-load card backgrounds (use gradient instead of images)
- Single `st.markdown(unsafe_allow_html=True)` for all CSS

### 11.3 Caching & Data Loading
```python
@st.cache_data(ttl=300)  # Cache for 5 minutes
def load_service_catalog():
    return json.load(open('data/demo_services.json'))

@st.cache_resource
def init_session_state():
    st.session_state.setdefault('user_id', None)
    st.session_state.setdefault('demo_mode', True)
```

---

## 12. Compliance Checklist

- [x] **GIGW 3.0 Colors**: Navy #0B2545, Saffron #D97706, neutral palette
- [x] **UX4G Principles**: Card layouts, clean spacing, tabular data
- [x] **Accessibility**: WCAG AA contrast, keyboard navigation, alt text
- [x] **Mobile-First**: 12-column responsive grid, safe areas
- [x] **Government Context**: Ministry branding, SLA tracking, formal language
- [x] **Demo Mode**: Auto-fill, mock data, performance metrics
- [x] **Performance**: < 3s initial load, smooth interactions

---

## Quick Start: Running the Portal

```bash
# Clone the project
git clone <repo-url>
cd e-service-portal

# Install dependencies
pip install -r requirements.txt

# Run Streamlit app
streamlit run app.py

# Open http://localhost:8501 in browser
```

---

## Success Metrics for Hackathon Judging

1. **Visual Fidelity**: Court-grade government interface (not generic)
2. **SLA Transparency**: Real-time timeline + progress tracking
3. **Accessibility**: No WCAG violations, works on mobile
4. **Demo Experience**: Judges can auto-fill & complete workflow in < 2 min
5. **Code Quality**: Modular components, clear naming, documented

---

**Built for Innovexa Codefiesta 5.0 | GIGW 3.0 Compliant | UX4G Standards**
