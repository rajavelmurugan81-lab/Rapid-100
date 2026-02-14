
"""
RAPID-100 UI Styles Module
Contains all CSS, HTML components, and styling logic for the futuristic dashboard theme.
"""

def get_css():
    return """
    <style>
        /* IMPORT FONTS */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&family=Orbitron:wght@400;700;900&display=swap');

        /* RESET & BASE THEME */
        :root {
            --bg-color: #050a14;
            --card-bg: rgba(11, 60, 93, 0.4);
            --accent-cyan: #00E5FF;
            --accent-red: #FF4B4B;
            --accent-amber: #FFA726;
            --text-primary: #FFFFFF;
            --text-secondary: #B0BEC5;
            --glass-border: rgba(255, 255, 255, 0.1);
        }

        .stApp {
            background: linear-gradient(135deg, #050a14 0%, #0B3C5D 100%);
            font-family: 'Inter', sans-serif;
            color: var(--text-primary);
        }

        /* TYPOGRAPHY */
        h1, h2, h3, .big-font {
            font-family: 'Orbitron', sans-serif !important;
            text-transform: uppercase;
            letter-spacing: 2px;
            color: var(--accent-cyan) !important;
            text-shadow: 0 0 10px rgba(0, 229, 255, 0.3);
        }
        
        h1 { font-size: 2.5rem !important; font-weight: 900 !important; }
        h2 { font-size: 1.8rem !important; }
        h3 { font-size: 1.2rem !important; }

        p, label, .stMarkdown {
            font-family: 'Inter', sans-serif;
            color: var(--text-secondary);
        }

        /* CUSTOM COMPONENTS */

        /* Glassmorphism Card */
        .glass-card {
            background: rgba(11, 60, 93, 0.25);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid var(--glass-border);
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
            transition: all 0.3s ease;
        }

        .glass-card:hover {
            border-color: var(--accent-cyan);
            box-shadow: 0 0 15px rgba(0, 229, 255, 0.2);
        }

        /* Metric Box */
        .metric-box {
            text-align: center;
            padding: 15px;
            border-radius: 8px;
            background: rgba(0, 0, 0, 0.2);
            border-left: 3px solid var(--accent-cyan);
        }
        .metric-value {
            font-family: 'Orbitron', sans-serif;
            font-size: 2rem;
            font-weight: 700;
            color: white;
        }
        .metric-label {
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: var(--accent-cyan);
        }

        /* Sidebar Styling */
        [data-testid="stSidebar"] {
            background-color: rgb(5, 10, 20) !important;
            border-right: 1px solid #1e2a3a;
        }
        
        [data-testid="stSidebar"] hr {
            border-color: #1e2a3a;
        }

        /* Buttons */
        .stButton>button {
            width: 100%;
            border-radius: 4px;
            border: 1px solid var(--accent-cyan);
            background: rgba(0, 229, 255, 0.1);
            color: var(--accent-cyan);
            font-family: 'Orbitron', sans-serif;
            letter-spacing: 1px;
            transition: all 0.3s;
        }
        .stButton>button:hover {
            background: var(--accent-cyan);
            color: #000;
            box-shadow: 0 0 20px var(--accent-cyan);
        }
        
        /* Primary/Destructive Buttons */
        .stButton>button[kind="primary"] {
            border-color: var(--accent-red);
            color: var(--accent-red);
            background: rgba(255, 75, 75, 0.1);
        }
        .stButton>button[kind="primary"]:hover {
            background: var(--accent-red);
            color: white;
            box-shadow: 0 0 20px var(--accent-red);
        }

        /* ALERT GLOWS */
        .glow-red {
            animation: pulse-red 2s infinite;
            border: 1px solid var(--accent-red);
            box-shadow: 0 0 10px rgba(255, 75, 75, 0.5);
        }
        
        @keyframes pulse-red {
            0% { box-shadow: 0 0 0 0 rgba(255, 75, 75, 0.4); }
            70% { box-shadow: 0 0 0 10px rgba(255, 75, 75, 0); }
            100% { box-shadow: 0 0 0 0 rgba(255, 75, 75, 0); }
        }

        /* Transcript Terminal */
        .terminal-box {
            background: black;
            border: 1px solid #333;
            color: #00ff00;
            font-family: 'Courier New', monospace;
            padding: 10px;
            border-radius: 5px;
            max-height: 200px;
            overflow-y: auto;
            font-size: 0.9rem;
        }

        /* Status Badges */
        .badge {
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.7rem;
            font-weight: bold;
            text-transform: uppercase;
        }
        .badge-critical { background: rgba(255, 75, 75, 0.2); color: #ff4b4b; border: 1px solid #ff4b4b; }
        .badge-active { background: rgba(0, 229, 255, 0.2); color: #00e5ff; border: 1px solid #00e5ff; }
        
        /* HIDE STREAMLIT ELEMENTS */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        /* Custom Scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
            background: #050a14;
        }
        ::-webkit-scrollbar-thumb {
            background: #1e2a3a;
            border-radius: 4px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: var(--accent-cyan);
        }

    </style>
    """

def header_layout():
    return """
    <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px 20px; background: rgba(0,0,0,0.3); border-bottom: 1px solid rgba(255,255,255,0.1); margin-bottom: 20px;">
        <div style="display: flex; align-items: center; gap: 15px;">
            <div style="font-family: 'Orbitron'; font-size: 24px; font-weight: 900; color: #00E5FF; letter-spacing: 2px;">
                RAPID-100
            </div>
            <div style="font-size: 10px; background: rgba(0, 229, 255, 0.1); color: #00E5FF; padding: 2px 6px; border-radius: 4px; border: 1px solid rgba(0, 229, 255, 0.3);">
                SYSTEM ACTIVE
            </div>
        </div>
        <div style="display: flex; gap: 20px; color: #B0BEC5; font-size: 14px;">
            <div>🕒 UTC 14:32:01</div>
            <div>📍 REGION: NORTH-EAST</div>
            <div>👤 OPERATOR: ADMIN</div>
        </div>
    </div>
    """

def metric_card(label, value, subtext=None, color=None):
    c = color if color else "#00E5FF"
    return f"""
    <div class="glass-card metric-box">
        <div class="metric-value" style="color: {c}">{value}</div>
        <div class="metric-label">{label}</div>
    </div>
    """
