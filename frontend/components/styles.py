import streamlit as st


def apply_custom_styles():
    """
    Injects a world-class enterprise SaaS design system matching modern
    platforms like HackerRank, Coursera, and Linear.
    """
    st.markdown("""
    <style>
        /* Google Inter font with high-contrast antialiasing */
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600;700&display=swap');

        :root {
            --primary: #2563EB;
            --primary-dark: #1E40AF;
            --primary-light: #EFF6FF;
            --accent: #4F46E5;
            --success: #10B981;
            --success-light: #ECFDF5;
            --danger: #EF4444;
            --danger-light: #FEF2F2;
            --warning: #F59E0B;
            --warning-light: #FFFBEB;
            --slate-50: #F8FAFC;
            --slate-100: #F1F5F9;
            --slate-200: #E2E8F0;
            --slate-300: #CBD5E1;
            --slate-600: #475569;
            --slate-700: #334155;
            --slate-800: #1E293B;
            --slate-900: #0F172A;
            --radius-md: 10px;
            --radius-lg: 14px;
            --shadow-subtle: 0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04);
            --shadow-card: 0 4px 6px -1px rgba(15, 23, 42, 0.07), 0 2px 4px -2px rgba(15, 23, 42, 0.05);
            --shadow-hover: 0 10px 15px -3px rgba(15, 23, 42, 0.08), 0 4px 6px -4px rgba(15, 23, 42, 0.04);
        }

        /* Global typography & base background */
        html, body, [class*="css"], .stMarkdown {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
            letter-spacing: -0.01em;
            color: var(--slate-800);
        }

        /* Main app padding cleanup */
        .block-container {
            padding-top: 1.5rem !important;
            padding-bottom: 3.5rem !important;
            max-width: 1280px !important;
        }

        /* Sidebar Styling */
        section[data-testid="stSidebar"] {
            background-color: #FFFFFF !important;
            border-right: 1px solid var(--slate-200) !important;
        }

        section[data-testid="stSidebar"] .stRadio > div {
            gap: 6px !important;
        }

        /* Sidebar Radio navigation buttons styled as modern list items */
        section[data-testid="stSidebar"] .stRadio label {
            background: transparent !important;
            border-radius: var(--radius-md) !important;
            padding: 8px 14px !important;
            margin: 2px 0 !important;
            font-weight: 500 !important;
            font-size: 14px !important;
            transition: all 0.15s ease-in-out !important;
            cursor: pointer !important;
            border: 1px solid transparent !important;
        }

        section[data-testid="stSidebar"] .stRadio label:hover {
            background-color: var(--slate-100) !important;
            color: var(--primary) !important;
        }

        section[data-testid="stSidebar"] .stRadio label[data-checked="true"] {
            background-color: var(--primary-light) !important;
            color: var(--primary-dark) !important;
            font-weight: 600 !important;
            border-color: #BFDBFE !important;
        }

        /* Metric card styling */
        .metric-card {
            background-color: #FFFFFF;
            border-radius: var(--radius-lg);
            padding: 20px 22px;
            box-shadow: var(--shadow-card);
            border: 1px solid var(--slate-200);
            position: relative;
            overflow: hidden;
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }

        .metric-card:hover {
            transform: translateY(-2px);
            box-shadow: var(--shadow-hover);
        }

        .metric-card-top-blue { border-top: 4px solid var(--primary); }
        .metric-card-top-green { border-top: 4px solid var(--success); }
        .metric-card-top-amber { border-top: 4px solid var(--warning); }
        .metric-card-top-indigo { border-top: 4px solid var(--accent); }

        .metric-value {
            font-size: 30px;
            font-weight: 800;
            color: var(--slate-900);
            line-height: 1.1;
            margin: 6px 0 2px 0;
            font-feature-settings: "cv02", "cv03", "cv04", "cv11";
        }

        .metric-label {
            font-size: 12px;
            font-weight: 600;
            color: var(--slate-600);
            text-transform: uppercase;
            letter-spacing: 0.6px;
        }

        .metric-subtext {
            font-size: 12px;
            color: #94A3B8;
            margin-top: 4px;
        }

        /* Modern Badges & Pills */
        .badge {
            display: inline-flex;
            align-items: center;
            gap: 4px;
            padding: 4px 10px;
            border-radius: 9999px;
            font-size: 12px;
            font-weight: 600;
            letter-spacing: 0.2px;
            line-height: 1.2;
        }

        .badge-primary { background-color: var(--primary-light); color: var(--primary-dark); border: 1px solid #BFDBFE; }
        .badge-success { background-color: var(--success-light); color: #065F46; border: 1px solid #A7F3D0; }
        .badge-danger { background-color: var(--danger-light); color: #991B1B; border: 1px solid #FECACA; }
        .badge-warning { background-color: var(--warning-light); color: #92400E; border: 1px solid #FDE68A; }
        .badge-info { background-color: #F0FDF4; color: #166534; border: 1px solid #BBF7D0; }
        .badge-neutral { background-color: var(--slate-100); color: var(--slate-700); border: 1px solid var(--slate-300); }

        /* Question Statement & Examination Containers */
        .question-statement-box {
            background-color: #FFFFFF;
            border: 1px solid var(--slate-200);
            border-left: 5px solid var(--primary);
            border-radius: var(--radius-md);
            padding: 22px 24px;
            margin: 15px 0 22px 0;
            font-size: 16.5px;
            font-weight: 500;
            line-height: 1.65;
            color: var(--slate-900);
            box-shadow: var(--shadow-subtle);
        }

        /* Question Palette Square Buttons */
        .palette-btn {
            display: inline-block;
            width: 32px;
            height: 32px;
            line-height: 32px;
            text-align: center;
            border-radius: 6px;
            margin: 3px;
            font-weight: 700;
            font-size: 13px;
            color: white;
            box-shadow: 0 1px 2px rgba(0,0,0,0.1);
        }

        .palette-answered { background-color: #10B981 !important; color: white !important; }      /* Emerald */
        .palette-unanswered { background-color: #EF4444 !important; color: white !important; }    /* Rose */
        .palette-review { background-color: #8B5CF6 !important; color: white !important; }        /* Purple */
        .palette-not-visited { background-color: #94A3B8 !important; color: white !important; }   /* Slate */

        /* Header Bar Styling */
        .app-header-bar {
            background: #FFFFFF;
            border: 1px solid var(--slate-200);
            border-radius: var(--radius-lg);
            padding: 12px 20px;
            margin-bottom: 22px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            box-shadow: var(--shadow-subtle);
        }

        /* Exam Timer Banner */
        .timer-box {
            background: linear-gradient(135deg, #1E3A8A 0%, #1D4ED8 100%);
            color: #FFFFFF;
            padding: 14px 22px;
            border-radius: var(--radius-lg);
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 22px;
            box-shadow: 0 4px 12px rgba(30, 58, 138, 0.25);
        }

        .timer-digits {
            font-family: 'JetBrains Mono', monospace;
            font-size: 22px;
            font-weight: 700;
            letter-spacing: 1px;
            background: rgba(255, 255, 255, 0.18);
            border: 1px solid rgba(255, 255, 255, 0.3);
            padding: 4px 14px;
            border-radius: 8px;
            color: #FFFFFF;
            box-shadow: inset 0 1px 2px rgba(0,0,0,0.1);
        }

        /* Streamlit Primary Button Elevation */
        button[kind="primary"] {
            background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%) !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            letter-spacing: 0.1px !important;
            box-shadow: 0 2px 4px rgba(37, 99, 235, 0.25) !important;
            transition: all 0.15s ease !important;
        }

        button[kind="primary"]:hover {
            transform: translateY(-1px) !important;
            box-shadow: 0 4px 8px rgba(37, 99, 235, 0.35) !important;
        }

        button[kind="secondary"] {
            border-radius: 8px !important;
            font-weight: 500 !important;
            border: 1px solid var(--slate-300) !important;
            transition: all 0.15s ease !important;
        }

        button[kind="secondary"]:hover {
            background-color: var(--slate-100) !important;
            border-color: var(--slate-400) !important;
        }

        /* Streamlit Tabs Navigation */
        .stTabs [data-baseweb="tab-list"] {
            gap: 16px !important;
            border-bottom: 2px solid var(--slate-200) !important;
            padding-bottom: 2px !important;
        }

        .stTabs [data-baseweb="tab"] {
            height: 44px !important;
            font-weight: 600 !important;
            font-size: 14.5px !important;
            color: var(--slate-600) !important;
            border-radius: 6px 6px 0 0 !important;
            padding: 0 16px !important;
        }

        .stTabs [aria-selected="true"] {
            color: var(--primary) !important;
            border-bottom: 2px solid var(--primary) !important;
        }

        /* Streamlit Container (border=True) Cards */
        div[data-testid="stVerticalBlock"] > div[style*="border: 1px solid"] {
            border-radius: var(--radius-lg) !important;
            border-color: var(--slate-200) !important;
            box-shadow: var(--shadow-subtle) !important;
            background-color: #FFFFFF !important;
            padding: 20px !important;
        }

        /* Result Score Hero Banner */
        .score-hero-banner {
            border-radius: var(--radius-lg);
            padding: 28px 20px;
            margin-bottom: 25px;
            text-align: center;
            box-shadow: var(--shadow-card);
        }
    </style>
    """, unsafe_allow_html=True)
