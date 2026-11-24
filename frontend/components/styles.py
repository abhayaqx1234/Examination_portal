import streamlit as st

def apply_custom_styles():
    """Injects clean, professional CSS styles matching a SaaS examination platform."""
    st.markdown("""
    <style>
        /* Global typography & base styling */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
        
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        /* Metric card styling */
        .metric-card {
            background-color: #ffffff;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.08), 0 1px 2px rgba(0,0,0,0.04);
            border: 1px solid #E2E8F0;
            text-align: center;
        }
        .metric-value {
            font-size: 28px;
            font-weight: 700;
            color: #1E3A8A;
            margin: 5px 0;
        }
        .metric-label {
            font-size: 13px;
            font-weight: 600;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        /* Question Palette Buttons */
        .palette-btn {
            display: inline-block;
            width: 38px;
            height: 38px;
            line-height: 38px;
            text-align: center;
            border-radius: 6px;
            margin: 4px;
            font-weight: 600;
            font-size: 14px;
            color: white;
            text-decoration: none;
        }
        .palette-answered { background-color: #10B981; }      /* Green */
        .palette-unanswered { background-color: #EF4444; }    /* Red */
        .palette-review { background-color: #8B5CF6; }        /* Purple */
        .palette-not-visited { background-color: #94A3B8; }   /* Gray */

        /* Badges */
        .badge {
            display: inline-block;
            padding: 4px 10px;
            border-radius: 9999px;
            font-size: 12px;
            font-weight: 600;
        }
        .badge-success { background-color: #D1FAE5; color: #065F46; }
        .badge-danger { background-color: #FEE2E2; color: #991B1B; }
        .badge-warning { background-color: #FEF3C7; color: #92400E; }
        .badge-info { background-color: #DBEAFE; color: #1E40AF; }

        /* Exam timer banner */
        .timer-box {
            background: linear-gradient(135deg, #1E3A8A, #1D4ED8);
            color: white;
            padding: 12px 24px;
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 20px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        }
        .timer-digits {
            font-size: 24px;
            font-weight: 700;
            letter-spacing: 1px;
            background: rgba(255,255,255,0.15);
            padding: 4px 14px;
            border-radius: 6px;
        }

        /* Hide unwanted default margins */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
        }
    </style>
    """, unsafe_allow_html=True)
