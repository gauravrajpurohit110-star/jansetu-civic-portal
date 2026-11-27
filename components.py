"""
GIGW 3.0 Reusable Component Library
Streamlit components for high-fidelity government portal UI
"""

import streamlit as st
from datetime import datetime
from typing import Dict, List, Optional


# ============================================================================
# SERVICE CARD COMPONENT
# ============================================================================

def render_service_card(
    title: str,
    description: str,
    icon: str,
    processing_time: str,
    status: str = "online",
    action_label: str = "Apply Now",
    key: Optional[str] = None
) -> bool:
    """
    Renders a high-fidelity service card with GIGW 3.0 styling.
    
    Args:
        title: Service name (e.g., "Property Tax Assessment")
        description: Brief service description
        icon: Emoji or icon (e.g., "🏘️")
        processing_time: Expected SLA (e.g., "3-5 days")
        status: "online", "offline", "maintenance"
        action_label: CTA button text
        key: Unique identifier for Streamlit
    
    Returns:
        True if button clicked, False otherwise
    """
    status_emoji = {"online": "🟢", "offline": "🔴", "maintenance": "🟡"}[status]
    
    st.markdown(f"""
    <div class="service-card">
        <div class="service-card-icon">{icon}</div>
        <div class="service-card-title">{title}</div>
        <div class="service-card-description">{description}</div>
        <div style="display: flex; gap: 8px;">
            <span class="service-badge">⏱ {processing_time}</span>
            <span class="service-badge">{status_emoji} {status.capitalize()}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    clicked = st.button(action_label, key=key, use_container_width=True)
    return clicked


# ============================================================================
# APPLICATION STATUS CARD COMPONENT
# ============================================================================

def render_app_status_card(
    app_id: str,
    service_name: str,
    status: str,
    submitted_date: str,
    current_stage: str,
    sla_total_days: int = 10,
    days_elapsed: int = 4,
    last_updated: Optional[str] = None
) -> None:
    """
    Renders application status card with SLA progress.
    
    Args:
        app_id: Application reference number
        service_name: Name of applied service
        status: "approved", "pending", "rejected", "submitted"
        submitted_date: ISO format date (YYYY-MM-DD)
        current_stage: Current processing stage
        sla_total_days: Total SLA days
        days_elapsed: Days spent in processing
        last_updated: Last update timestamp
    """
    status_map = {
        "approved": ("✅ Approved", "approved"),
        "pending": ("⏳ Pending", "pending"),
        "rejected": ("❌ Rejected", "rejected"),
        "submitted": ("📤 Submitted", "submitted")
    }
    
    status_text, status_class = status_map.get(status, ("❓ Unknown", "pending"))
    progress_pct = (days_elapsed / sla_total_days * 100) if sla_total_days > 0 else 0
    
    st.markdown(f"""
    <div class="app-status-card {status_class}">
        <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 12px;">
            <div>
                <div class="service-card-title">{service_name}</div>
                <div class="app-id-monospace">Ref: {app_id}</div>
            </div>
            <div class="status-badge {status}" style="white-space: nowrap;">
                {status_text}
            </div>
        </div>
        
        <div style="display: flex; gap: 16px; font-size: 12px; margin-bottom: 10px; flex-wrap: wrap;">
            <div>📅 <span class="app-id-monospace">{submitted_date}</span></div>
            <div>📍 <strong>{current_stage}</strong></div>
            {f'<div>🕐 <span class="app-id-monospace">{last_updated}</span></div>' if last_updated else ''}
        </div>
        
        <div style="background: #E2E8F0; height: 6px; border-radius: 3px; overflow: hidden; margin-bottom: 8px;">
            <div style="background: linear-gradient(90deg, #D97706 0%, #0B2545 100%); height: 100%; width: {progress_pct}%; border-radius: 3px; transition: width 0.3s ease;"></div>
        </div>
        
        <div style="font-size: 11px; color: #475569;">
            SLA Progress: {days_elapsed}/{sla_total_days} days 
            <span class="sla-indicator">⏱ {max(0, sla_total_days - days_elapsed)} days remaining</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================================
# TIMELINE STEPPER COMPONENT
# ============================================================================

def render_timeline_stepper(stages: List[Dict]) -> None:
    """
    Renders SLA timeline stepper showing progression through stages.
    
    Args:
        stages: List of stage dicts with keys:
            - name: Stage name
            - description: Stage description
            - timestamp: Optional timestamp (ISO or readable)
            - status: "completed", "active", "pending"
            - sla_hours: Expected duration
    """
    marker_map = {"completed": "✓", "active": "●", "pending": "○"}
    
    for idx, stage in enumerate(stages):
        status = stage.get('status', 'pending')
        marker = marker_map.get(status, "○")
        
        col1, col2 = st.columns([0.6, 11.4])
        
        with col1:
            if status == "completed":
                st.success(marker)
            elif status == "active":
                st.warning(marker)
            else:
                st.info(marker)
        
        with col2:
            st.markdown(f"**{stage['name']}**")
            st.caption(stage.get('description', ''))
            
            if stage.get('timestamp'):
                st.caption(f"📅 {stage['timestamp']}")
            
            if status == "active" and stage.get('sla_hours'):
                st.info(f"⏱ SLA: {stage['sla_hours']} hours")
        
        if idx < len(stages) - 1:
            st.markdown("<div style='margin: 4px 0;'></div>", unsafe_allow_html=True)


# ============================================================================
# DATA TABLE COMPONENT
# ============================================================================

def render_application_table(applications: List[Dict]) -> None:
    """
    Renders applications in tabular format with status styling.
    
    Args:
        applications: List of application dicts with keys:
            - app_id: Application reference number
            - service: Service name
            - status: Status type
            - submitted: Submission date
            - current_stage: Current processing stage
            - days_elapsed: Days in process
            - sla_total: Total SLA days
    """
    table_html = """
    <table class="data-table">
        <thead>
            <tr>
                <th>Application ID</th>
                <th>Service</th>
                <th>Status</th>
                <th>Submitted</th>
                <th>Current Stage</th>
                <th>SLA Progress</th>
            </tr>
        </thead>
        <tbody>
    """
    
    for app in applications:
        status_class = app.get('status', 'pending')
        progress_pct = (app.get('days_elapsed', 0) / app.get('sla_total', 1) * 100) if app.get('sla_total') else 0
        
        status_emoji = {
            "approved": "✅",
            "pending": "⏳",
            "rejected": "❌",
            "submitted": "📤"
        }.get(status_class, "❓")
        
        table_html += f"""
        <tr>
            <td><span class="app-id-monospace">{app['app_id']}</span></td>
            <td>{app['service']}</td>
            <td>
                <span class="status-badge {status_class}">
                    {status_emoji} {status_class.capitalize()}
                </span>
            </td>
            <td><span class="app-id-monospace">{app['submitted']}</span></td>
            <td>{app.get('current_stage', 'Processing')}</td>
            <td>
                <div style="background: #E2E8F0; height: 4px; border-radius: 2px; width: 60px; overflow: hidden; display: inline-block; vertical-align: middle;">
                    <div style="background: linear-gradient(90deg, #D97706 0%, #0B2545 100%); height: 100%; width: {progress_pct}%;"></div>
                </div>
                <span style="font-size: 11px; margin-left: 6px; color: #475569;">
                    {app.get('days_elapsed', 0)}/{app.get('sla_total', 0)}d
                </span>
            </td>
        </tr>
        """
    
    table_html += """
        </tbody>
    </table>
    """
    
    st.markdown(table_html, unsafe_allow_html=True)


# ============================================================================
# FORM AUTOFILL COMPONENT
# ============================================================================

def render_autofill_form(service_type: str, demo_mode: bool = False) -> Dict:
    """
    Renders form with optional auto-fill for demo mode.
    
    Args:
        service_type: Type of service for contextual data
        demo_mode: Whether to enable auto-fill
    
    Returns:
        Dictionary of form field values
    """
    demo_data = {
        "property_tax": {
            "full_name": "Rajesh Kumar Sharma",
            "email": "rajesh.sharma@example.gov.in",
            "phone": "+91-9876543210",
            "property_id": "MP-BPL-2024-00156-A",
            "property_type": "Residential",
            "assessed_value": "₹45,50,000"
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
    
    data = demo_data.get(service_type, {})
    form_values = {}
    
    for key, value in data.items():
        label = key.replace('_', ' ').title()
        autofill_html = '<span class="autofill-badge">Auto-filled</span>' if demo_mode else ''
        
        if key == 'email':
            form_values[key] = st.text_input(
                f"{label} {autofill_html}",
                value=value if demo_mode else "",
                help="Your registered email"
            )
        elif 'date' in key.lower():
            form_values[key] = st.date_input(
                f"{label} {autofill_html}",
                help="Select date"
            )
        else:
            form_values[key] = st.text_input(
                f"{label} {autofill_html}",
                value=value if demo_mode else "",
                placeholder=value
            )
    
    return form_values


# ============================================================================
# METRIC CARD COMPONENT
# ============================================================================

def render_metric_cards(metrics: List[Dict]) -> None:
    """
    Renders a row of metric cards with consistency.
    
    Args:
        metrics: List of metric dicts with keys:
            - label: Metric name
            - value: Metric value
            - change: Change indicator (optional, e.g., "+3 this month")
            - icon: Icon emoji (optional)
    """
    cols = st.columns(len(metrics))
    
    for col, metric in zip(cols, metrics):
        with col:
            icon = metric.get('icon', '')
            label = metric['label']
            value = metric['value']
            change = metric.get('change', '')
            
            st.markdown(f"""
            <div style="background: white; border: 1px solid #E2E8F0; border-radius: 8px; padding: 16px; text-align: center;">
                <div style="font-size: 24px; margin-bottom: 8px;">{icon}</div>
                <div style="font-size: 14px; color: #475569; margin-bottom: 4px;">{label}</div>
                <div style="font-size: 24px; font-weight: 600; color: #0B2545;">{value}</div>
                <div style="font-size: 12px; color: #10B981; margin-top: 4px;">{change}</div>
            </div>
            """, unsafe_allow_html=True)


# ============================================================================
# INFO BOX COMPONENT
# ============================================================================

def render_info_box(title: str, content: str, type: str = "info") -> None:
    """
    Renders styled info/warning/success box.
    
    Args:
        title: Box title
        content: Box content
        type: "info", "warning", "success", "error"
    """
    icon_map = {"info": "ℹ", "warning": "⚠", "success": "✓", "error": "✕"}
    color_map = {
        "info": ("#3B82F6", "rgba(59, 130, 246, 0.08)"),
        "warning": ("#F59E0B", "rgba(245, 158, 11, 0.08)"),
        "success": ("#10B981", "rgba(16, 185, 129, 0.08)"),
        "error": ("#EF4444", "rgba(239, 68, 68, 0.08)")
    }
    
    color, bg = color_map.get(type, color_map["info"])
    icon = icon_map.get(type, "ℹ")
    
    st.markdown(f"""
    <div style="background: {bg}; border-left: 3px solid {color}; border-radius: 4px; padding: 12px; margin-bottom: 16px;">
        <div style="color: {color}; font-weight: 600; margin-bottom: 4px;">
            {icon} {title}
        </div>
        <div style="color: #1E293B; font-size: 13px; line-height: 1.5;">
            {content}
        </div>
    </div>
    """, unsafe_allow_html=True)
