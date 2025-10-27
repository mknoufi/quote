"""
Modern UI Components for Streamlit
Provides beautiful, consistent UI elements
"""
import streamlit as st
from typing import Optional


class ModernUI:
    """Modern UI component manager"""
    
    @staticmethod
    def get_modern_css() -> str:
        """
        Get modern CSS styling for Streamlit app
        
        Returns:
            CSS style string
        """
        return """
        <style>
        /* Main App Styling */
        .stApp {
            background: #ffffff;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        
        /* Button Styling */
        .stButton > button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            padding: 0.6rem 1.5rem;
            font-weight: 600;
            transition: all 0.3s ease;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 12px rgba(0,0,0,0.15);
        }
        
        /* Primary Button */
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }
        
        /* Metric Cards */
        .metric-card {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 1.5rem;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin: 0.5rem 0;
        }
        
        /* Info Cards */
        .info-card {
            background: linear-gradient(135deg, #e0f7fa 0%, #b2ebf2 100%);
            padding: 1rem;
            border-radius: 8px;
            border-left: 4px solid #00acc1;
            margin: 1rem 0;
        }
        
        .success-card {
            background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%);
            padding: 1rem;
            border-radius: 8px;
            border-left: 4px solid #4caf50;
            margin: 1rem 0;
        }
        
        .warning-card {
            background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%);
            padding: 1rem;
            border-radius: 8px;
            border-left: 4px solid #ff9800;
            margin: 1rem 0;
        }
        
        .error-card {
            background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%);
            padding: 1rem;
            border-radius: 8px;
            border-left: 4px solid #f44336;
            margin: 1rem 0;
        }
        
        /* Input Fields */
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea,
        .stNumberInput > div > div > input {
            border-radius: 6px;
            border: 1px solid #e0e0e0;
            transition: border-color 0.3s ease;
        }
        
        .stTextInput > div > div > input:focus,
        .stTextArea > div > div > textarea:focus,
        .stNumberInput > div > div > input:focus {
            border-color: #667eea;
            box-shadow: 0 0 0 1px #667eea;
        }
        
        /* DataFrames */
        .dataframe {
            border-radius: 8px;
            overflow: hidden;
        }
        
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
        }
        
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px 8px 0 0;
            padding: 10px 20px;
            font-weight: 500;
        }
        
        /* Sidebar */
        .css-1d391kg {
            background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
        }
        
        /* Headers */
        h1, h2, h3 {
            color: #2c3e50;
            font-weight: 700;
        }
        
        h1 {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        </style>
        """
    
    @staticmethod
    def create_modern_header(title: str, subtitle: str = "") -> None:
        """
        Create a modern styled header
        
        Args:
            title: Main title text
            subtitle: Subtitle text (optional)
        """
        subtitle_html = f"<p style='color: #666; font-size: 1.1rem; margin-top: 0.5rem;'>{subtitle}</p>" if subtitle else ""
        
        st.markdown(f"""
        <div style='text-align: center; padding: 2rem 0 1rem 0;'>
            <h1 style='color: #667eea; font-weight: 700; margin-bottom: 0;'>{title}</h1>
            {subtitle_html}
        </div>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def create_metric_card(
        label: str, 
        value: str, 
        color: str = "primary",
        delta: Optional[str] = None
    ) -> None:
        """
        Create a metric card with gradient background
        
        Args:
            label: Metric label
            value: Metric value
            color: Color theme (primary, success, warning, danger)
            delta: Optional delta value
        """
        colors = {
            "primary": {"bg": "#667eea", "gradient": "linear-gradient(135deg, #667eea15 0%, #764ba215 100%)"},
            "success": {"bg": "#48bb78", "gradient": "linear-gradient(135deg, #48bb7815 0%, #38a16915 100%)"},
            "warning": {"bg": "#ed8936", "gradient": "linear-gradient(135deg, #ed893615 0%, #dd6b2015 100%)"},
            "danger": {"bg": "#f56565", "gradient": "linear-gradient(135deg, #f5656515 0%, #e5353515 100%)"}
        }
        
        theme = colors.get(color, colors["primary"])
        delta_html = f"<p style='margin: 0.25rem 0 0 0; color: {theme['bg']}; font-size: 0.85rem;'>{delta}</p>" if delta else ""
        
        st.markdown(f"""
        <div style='background: {theme["gradient"]}; padding: 1.5rem; border-radius: 10px; 
                    border-left: 4px solid {theme["bg"]}; box-shadow: 0 2px 4px rgba(0,0,0,0.05);'>
            <p style='margin: 0; color: #666; font-size: 0.9rem; font-weight: 500;'>{label}</p>
            <h2 style='margin: 0.5rem 0 0 0; color: {theme["bg"]}; font-weight: 700;'>{value}</h2>
            {delta_html}
        </div>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def create_info_card(title: str, content: str, icon: str = "??") -> None:
        """
        Create an info card
        
        Args:
            title: Card title
            content: Card content
            icon: Icon emoji
        """
        st.markdown(f"""
        <div class='info-card'>
            <h4 style='margin: 0 0 0.5rem 0; color: #00acc1;'>{icon} {title}</h4>
            <p style='margin: 0; color: #555;'>{content}</p>
        </div>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def create_success_card(title: str, content: str, icon: str = "?") -> None:
        """
        Create a success card
        
        Args:
            title: Card title
            content: Card content
            icon: Icon emoji
        """
        st.markdown(f"""
        <div class='success-card'>
            <h4 style='margin: 0 0 0.5rem 0; color: #4caf50;'>{icon} {title}</h4>
            <p style='margin: 0; color: #555;'>{content}</p>
        </div>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def create_warning_card(title: str, content: str, icon: str = "??") -> None:
        """
        Create a warning card
        
        Args:
            title: Card title
            content: Card content
            icon: Icon emoji
        """
        st.markdown(f"""
        <div class='warning-card'>
            <h4 style='margin: 0 0 0.5rem 0; color: #ff9800;'>{icon} {title}</h4>
            <p style='margin: 0; color: #555;'>{content}</p>
        </div>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def create_error_card(title: str, content: str, icon: str = "?") -> None:
        """
        Create an error card
        
        Args:
            title: Card title
            content: Card content
            icon: Icon emoji
        """
        st.markdown(f"""
        <div class='error-card'>
            <h4 style='margin: 0 0 0.5rem 0; color: #f44336;'>{icon} {title}</h4>
            <p style='margin: 0; color: #555;'>{content}</p>
        </div>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def create_divider(text: Optional[str] = None) -> None:
        """
        Create a styled divider
        
        Args:
            text: Optional text to show in divider
        """
        if text:
            st.markdown(f"""
            <div style='display: flex; align-items: center; margin: 2rem 0;'>
                <div style='flex: 1; height: 1px; background: linear-gradient(to right, transparent, #e0e0e0, transparent);'></div>
                <span style='padding: 0 1rem; color: #999; font-size: 0.9rem;'>{text}</span>
                <div style='flex: 1; height: 1px; background: linear-gradient(to right, transparent, #e0e0e0, transparent);'></div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style='height: 1px; background: linear-gradient(to right, transparent, #e0e0e0, transparent); margin: 2rem 0;'></div>
            """, unsafe_allow_html=True)
    
    @staticmethod
    def create_badge(text: str, color: str = "primary") -> str:
        """
        Create a badge HTML
        
        Args:
            text: Badge text
            color: Badge color (primary, success, warning, danger, info)
            
        Returns:
            HTML string for badge
        """
        colors = {
            "primary": "#667eea",
            "success": "#48bb78",
            "warning": "#ed8936",
            "danger": "#f56565",
            "info": "#4299e1"
        }
        
        bg_color = colors.get(color, colors["primary"])
        
        return f"""
        <span style='background: {bg_color}; color: white; padding: 0.25rem 0.75rem; 
                     border-radius: 12px; font-size: 0.85rem; font-weight: 500;'>
            {text}
        </span>
        """


# Create global instance
modern_ui = ModernUI()


# Export
__all__ = ['ModernUI', 'modern_ui']
