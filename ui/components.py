"""
Modern UI Components for Streamlit
Features: Reusable components, animations, responsive design, and accessibility
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Any, Dict, List, Optional, Callable, Union
from datetime import datetime, timedelta
import json
from pathlib import Path


class ModernCard:
    """Modern card component with animations and styling"""

    def __init__(self, title: str, content: Any, icon: str = "📋",
                 color: str = "blue", size: str = "medium"):
        self.title = title
        self.content = content
        self.icon = icon
        self.color = color
        self.size = size

    def render(self):
        """Render the card component"""
        size_classes = {
            "small": "height: 200px;",
            "medium": "height: 300px;",
            "large": "height: 400px;"
        }

        color_classes = {
            "blue": "border-left: 4px solid #1f77b4;",
            "green": "border-left: 4px solid #2ca02c;",
            "red": "border-left: 4px solid #d62728;",
            "orange": "border-left: 4px solid #ff7f0e;",
            "purple": "border-left: 4px solid #9467bd;"
        }

        card_style = f"""
        <div style="
            {size_classes.get(self.size, size_classes['medium'])}
            {color_classes.get(self.color, color_classes['blue'])}
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
            border-radius: 12px;
            padding: 20px;
            margin: 10px 0;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            transition: transform 0.2s ease-in-out;
        ">
            <div style="display: flex; align-items: center; margin-bottom: 15px;">
                <span style="font-size: 24px; margin-right: 10px;">{self.icon}</span>
                <h3 style="margin: 0; color: #2c3e50; font-weight: 600;">{self.title}</h3>
            </div>
            <div style="color: #34495e; line-height: 1.6;">
                {self.content}
            </div>
        </div>
        """

        st.markdown(card_style, unsafe_allow_html=True)


class AnimatedMetric:
    """Animated metric component with smooth transitions"""

    def __init__(self, label: str, value: Union[str, int, float],
                 delta: Optional[str] = None, delta_color: str = "normal"):
        self.label = label
        self.value = value
        self.delta = delta
        self.delta_color = delta_color

    def render(self):
        """Render animated metric"""
        delta_html = ""
        if self.delta:
            color = {
                "normal": "#1f77b4",
                "inverse": "#d62728",
                "off": "#7f7f7f"
            }.get(self.delta_color, "#1f77b4")

            delta_html = f"""
            <div style="
                color: {color};
                font-size: 14px;
                font-weight: 500;
                margin-top: 5px;
            ">
                {self.delta}
            </div>
            """

        metric_html = f"""
        <div style="
            background: white;
            border-radius: 8px;
            padding: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            text-align: center;
            transition: all 0.3s ease;
        ">
            <div style="
                font-size: 12px;
                color: #7f7f7f;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                margin-bottom: 8px;
            ">
                {self.label}
            </div>
            <div style="
                font-size: 32px;
                font-weight: 700;
                color: #2c3e50;
                margin-bottom: 5px;
            ">
                {self.value}
            </div>
            {delta_html}
        </div>
        """

        st.markdown(metric_html, unsafe_allow_html=True)


class DataTable:
    """Enhanced data table with sorting, filtering, and pagination"""

    def __init__(self, data: pd.DataFrame, title: str = "Data Table",
                 page_size: int = 10, show_search: bool = True):
        self.data = data
        self.title = title
        self.page_size = page_size
        self.show_search = show_search

    def render(self):
        """Render enhanced data table"""
        st.subheader(self.title)

        if self.show_search:
            search_term = st.text_input("🔍 Search", placeholder="Search in all columns...", key="datatable_search")
            if search_term:
                mask = self.data.astype(str).apply(
                    lambda x: x.str.contains(search_term, case=False, na=False)
                ).any(axis=1)
                self.data = self.data[mask]

        # Pagination
        total_pages = len(self.data) // self.page_size + (1 if len(self.data) % self.page_size > 0 else 0)
        if total_pages > 1:
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                page = st.selectbox("Page", range(1, total_pages + 1), key=f"page_{self.title}")
            start_idx = (page - 1) * self.page_size
            end_idx = start_idx + self.page_size
            display_data = self.data.iloc[start_idx:end_idx]
        else:
            display_data = self.data

        # Display table with custom styling
        st.dataframe(
            display_data,
            use_container_width=True,
            hide_index=True
        )

        # Table info
        st.caption(f"Showing {len(display_data)} of {len(self.data)} records")


class InteractiveChart:
    """Interactive chart component with multiple chart types"""

    def __init__(self, data: pd.DataFrame, chart_type: str = "line",
                 x_col: str = None, y_col: str = None, title: str = "Chart"):
        self.data = data
        self.chart_type = chart_type
        self.x_col = x_col
        self.y_col = y_col
        self.title = title

    def render(self):
        """Render interactive chart"""
        st.subheader(self.title)

        if self.chart_type == "line":
            fig = px.line(self.data, x=self.x_col, y=self.y_col,
                         title=self.title, template="plotly_white")
        elif self.chart_type == "bar":
            fig = px.bar(self.data, x=self.x_col, y=self.y_col,
                        title=self.title, template="plotly_white")
        elif self.chart_type == "pie":
            fig = px.pie(self.data, names=self.x_col, values=self.y_col,
                        title=self.title, template="plotly_white")
        elif self.chart_type == "scatter":
            fig = px.scatter(self.data, x=self.x_col, y=self.y_col,
                           title=self.title, template="plotly_white")
        else:
            fig = px.line(self.data, x=self.x_col, y=self.y_col,
                         title=self.title, template="plotly_white")

        fig.update_layout(
            font=dict(family="Arial", size=12),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
        )

        st.plotly_chart(fig, use_container_width=True)


class ProgressTracker:
    """Progress tracking component with steps"""

    def __init__(self, steps: List[str], current_step: int = 0):
        self.steps = steps
        self.current_step = current_step

    def render(self):
        """Render progress tracker"""
        progress_html = """
        <div style="
            background: white;
            border-radius: 8px;
            padding: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin: 20px 0;
        ">
            <div style="display: flex; justify-content: space-between; align-items: center;">
        """

        for i, step in enumerate(self.steps):
            status = "completed" if i < self.current_step else "current" if i == self.current_step else "pending"

            if status == "completed":
                icon = "✅"
                color = "#2ca02c"
            elif status == "current":
                icon = "🔄"
                color = "#1f77b4"
            else:
                icon = "⏳"
                color = "#7f7f7f"

            progress_html += f"""
            <div style="
                display: flex;
                flex-direction: column;
                align-items: center;
                flex: 1;
                position: relative;
            ">
                <div style="
                    width: 40px;
                    height: 40px;
                    border-radius: 50%;
                    background: {color};
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    color: white;
                    font-size: 18px;
                    margin-bottom: 8px;
                ">
                    {icon}
                </div>
                <span style="
                    font-size: 12px;
                    color: {color};
                    text-align: center;
                    font-weight: 500;
                ">
                    {step}
                </span>
            </div>
            """

            if i < len(self.steps) - 1:
                progress_html += """
                <div style="
                    flex: 1;
                    height: 2px;
                    background: #e9ecef;
                    margin: 0 10px;
                    margin-top: 20px;
                "></div>
                """

        progress_html += """
            </div>
        </div>
        """

        st.markdown(progress_html, unsafe_allow_html=True)


class NotificationBanner:
    """Notification banner component"""

    def __init__(self, message: str, type: str = "info", dismissible: bool = True):
        self.message = message
        self.type = type
        self.dismissible = dismissible

    def render(self):
        """Render notification banner"""
        colors = {
            "info": "#1f77b4",
            "success": "#2ca02c",
            "warning": "#ff7f0e",
            "error": "#d62728"
        }

        icons = {
            "info": "ℹ️",
            "success": "✅",
            "warning": "⚠️",
            "error": "❌"
        }

        color = colors.get(self.type, colors["info"])
        icon = icons.get(self.type, icons["info"])

        banner_html = f"""
        <div style="
            background: {color};
            color: white;
            padding: 15px 20px;
            border-radius: 8px;
            margin: 10px 0;
            display: flex;
            align-items: center;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        ">
            <span style="font-size: 18px; margin-right: 10px;">{icon}</span>
            <span style="flex: 1;">{self.message}</span>
        </div>
        """

        st.markdown(banner_html, unsafe_allow_html=True)


class ModernButton:
    """Modern button component with animations"""

    def __init__(self, label: str, key: str, variant: str = "primary",
                 size: str = "medium", icon: str = None):
        self.label = label
        self.key = key
        self.variant = variant
        self.size = size
        self.icon = icon

    def render(self) -> bool:
        """Render modern button and return click status"""
        button_html = f"""
        <style>
        .modern-button {{
            background: {'#1f77b4' if self.variant == 'primary' else '#6c757d'};
            color: white;
            border: none;
            padding: {'12px 24px' if self.size == 'large' else '8px 16px' if self.size == 'small' else '10px 20px'};
            border-radius: 6px;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s ease;
            display: inline-flex;
            align-items: center;
            gap: 8px;
        }}
        .modern-button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        }}
        </style>
        """

        st.markdown(button_html, unsafe_allow_html=True)

        icon_text = f"{self.icon} " if self.icon else ""
        return st.button(f"{icon_text}{self.label}", key=self.key)


class LoadingSpinner:
    """Loading spinner component"""

    def __init__(self, message: str = "Loading..."):
        self.message = message

    def render(self):
        """Render loading spinner"""
        spinner_html = f"""
        <div style="
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 40px;
        ">
            <div style="
                width: 40px;
                height: 40px;
                border: 4px solid #f3f3f3;
                border-top: 4px solid #1f77b4;
                border-radius: 50%;
                animation: spin 1s linear infinite;
                margin-bottom: 20px;
            "></div>
            <div style="
                color: #7f7f7f;
                font-size: 14px;
            ">
                {self.message}
            </div>
        </div>

        <style>
        @keyframes spin {{
            0% {{ transform: rotate(0deg); }}
            100% {{ transform: rotate(360deg); }}
        }}
        </style>
        """

        st.markdown(spinner_html, unsafe_allow_html=True)


# Utility functions for common UI patterns
def create_sidebar_navigation():
    """Create modern sidebar navigation"""
    st.sidebar.title("🎯 Navigation")

    pages = {
        "📋 Dashboard": "dashboard",
        "📄 Quotations": "quotations",
        "👥 Customers": "customers",
        "📊 Analytics": "analytics",
        "⚙️ Settings": "settings"
    }

    selected_page = st.sidebar.selectbox(
        "Select Page",
        list(pages.keys()),
        key="navigation"
    )

    return pages[selected_page]


def create_page_header(title: str, subtitle: str = None, icon: str = "📋"):
    """Create modern page header"""
    header_html = f"""
    <div style="
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 30px;
        border-radius: 12px;
        margin-bottom: 30px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    ">
        <div style="display: flex; align-items: center; margin-bottom: 10px;">
            <span style="font-size: 32px; margin-right: 15px;">{icon}</span>
            <h1 style="margin: 0; font-size: 28px; font-weight: 700;">{title}</h1>
        </div>
        {f'<p style="margin: 0; font-size: 16px; opacity: 0.9;">{subtitle}</p>' if subtitle else ''}
    </div>
    """

    st.markdown(header_html, unsafe_allow_html=True)
