import streamlit as st
import folium
import hashlib
import json
from streamlit_folium import st_folium
import requests
import pandas as pd
import sqlite3

st.set_page_config(page_title="Smart Waste Dashboard", page_icon="🚛", layout="wide")

# -------- Config & style --------
API_URL = "http://127.0.0.1:8000"

# Small CSS polish (keeps things simple and safe)
st.markdown(
    """
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global Styles */
    .stApp {
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        color: #1e293b;
        font-family: 'Inter', sans-serif;
    }

    /* Hero Header */
    .hero {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 24px 32px;
        margin-bottom: 24px;
        background: linear-gradient(135deg, #1e40af 0%, #3b82f6 50%, #8b5cf6 100%);
        border-radius: 16px;
        box-shadow: 0 8px 32px rgba(30, 64, 175, 0.2);
        color: white;
        animation: slideInDown 0.8s ease-out;
    }
    .hero-left {
        display: flex;
        align-items: center;
        gap: 20px;
    }
    .hero-icon {
        font-size: 48px;
        animation: pulse 2s infinite;
    }
    .hero-title {
        font-size: 36px;
        font-weight: 700;
        font-family: 'Inter', sans-serif;
        margin: 0;
        background: linear-gradient(45deg, #ffffff, #e0e7ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        animation: fadeInLeft 1s ease-out;
    }
    .hero-sub {
        font-size: 18px;
        font-weight: 400;
        margin: 8px 0 0 0;
        opacity: 0.9;
        animation: fadeInLeft 1.2s ease-out;
    }
    .hero-right {
        /* reserved */
    }

    /* Cards */
    .card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        color: #1e293b;
        transition: all 0.3s ease;
    }
    .card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
    }

    /* Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #10b981 0%, #34d399 100%);
        color: #ffffff !important;
        border: none !important;
        padding: 12px 24px !important;
        border-radius: 8px !important;
        font-weight: 600;
        font-size: 14px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, #059669 0%, #10b981 100%);
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(16, 185, 129, 0.4);
    }
    .stButton>button:active {
        transform: translateY(0);
    }
    .stButton>button:disabled {
        opacity: 0.6;
        transform: none;
    }

    /* Alerts (st.success / st.error etc) should use dark text */
    .stAlert, .stAlert>div, .stAlert p, .stAlert span {color: #000 !important}
    /* Specific for success messages */
    .stAlert[data-testid="stSuccess"] p, .stAlert[data-testid="stSuccess"] span {color: #000 !important}

    /* Stat Cards */
    .stat-card {
        background: linear-gradient(135deg, #ffffff 0%, #f1f5f9 100%);
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        margin-bottom: 16px;
        transition: all 0.3s ease;
        border: 1px solid rgba(148, 163, 184, 0.1);
        animation: fadeInUp 0.6s ease-out;
    }
    .stat-card:hover {
        transform: translateY(-6px) scale(1.02);
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.12);
    }
    .stat-title {
        font-size: 14px;
        color: #64748b;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .stat-value {
        font-size: 28px;
        font-weight: 700;
        color: #1e293b;
        margin-top: 8px;
    }

    /* Distance Card */
    .distance-card {
        background: linear-gradient(135deg, #10b981 0%, #34d399 100%);
        padding: 20px;
        border-radius: 12px;
        margin-bottom: 16px;
        box-shadow: 0 4px 20px rgba(16, 185, 129, 0.2);
        transition: all 0.3s ease;
        animation: fadeInUp 0.8s ease-out;
    }
    .distance-card:hover {
        transform: translateY(-6px) scale(1.02);
        box-shadow: 0 12px 32px rgba(16, 185, 129, 0.3);
    }
    .distance-title {
        font-size: 14px;
        color: #064e03;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .distance-value {
        font-size: 28px;
        font-weight: 700;
        color: #ffffff;
        margin-top: 8px;
    }

    /* Animations */
    @keyframes slideInDown {
        from { transform: translateY(-50px); opacity: 0; }
        to { transform: translateY(0); opacity: 1; }
    }
    @keyframes fadeInLeft {
        from { transform: translateX(-30px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes fadeInUp {
        from { transform: translateY(20px); opacity: 0; }
        to { transform: translateY(0); opacity: 1; }
    }
    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.1); }
    }

    /* Responsive Design */
    @media (max-width: 768px) {
        .hero {
            flex-direction: column;
            text-align: center;
            padding: 20px;
        }
        .hero-left {
            flex-direction: column;
            gap: 16px;
        }
        .hero-title {
            font-size: 28px;
        }
        .hero-sub {
            font-size: 16px;
        }
        .stat-card, .distance-card {
            padding: 16px;
        }
        .stat-value, .distance-value {
            font-size: 24px;
        }
        .stButton>button {
            padding: 10px 20px !important;
            font-size: 13px;
        }
    }

    /* General */
    .stColumns > div {
        padding: 0 8px;
    }
    .stSubheader {
        font-weight: 600;
        color: #1e293b;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
        """
        <div class="hero">
            <div class="hero-left">
                <div class="hero-icon">🚛</div>
                <div>
                    <div class="hero-title">Smart Waste Management</div>
                    <div class="hero-sub">Simulated sensors • Optimized van routing</div>
                </div>
            </div>
            <div class="hero-right">
                <!-- reserved for future quick actions -->
            </div>
        </div>
        """,
        unsafe_allow_html=True,
)

# -------- Helpers --------
def fetch_json(path: str):
    try:
        r = requests.get(f"{API_URL}{path}", timeout=120)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"Failed to fetch {path}: {e}")
        return None

def post_json(path: str, payload: dict):
    try:
        r = requests.post(f"{API_URL}{path}", json=payload, timeout=120)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"Failed to POST {path}: {e}")
        return None

def update_bin_status(bin_id: int, status: str):
    return post_json("/update-bin", {"id": bin_id, "status": status})

def check_user_credentials(bin_id, password):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    cursor.execute('SELECT * FROM users WHERE bin_id = ? AND password_hash = ?', (str(bin_id), password_hash))
    result = cursor.fetchone()
    conn.close()
    return result is not None

def check_admin_credentials(username, password):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    cursor.execute('SELECT * FROM admins WHERE username = ? AND password_hash = ?', (username, password_hash))
    result = cursor.fetchone()
    conn.close()
    return result is not None

# -------- Login System --------
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_type = None
    st.session_state.bin_id = None

def login_form():
    st.header("🔐 Login")
    if not bins:
        st.error("Backend not running or no bins data available. Please start the backend server.")
        return
    tab1, tab2 = st.tabs(["User", "Admin"])

    with tab1:
        st.subheader("User Login")
        bin_id = st.text_input("Bin ID", key="user_bin_id")
        password = st.text_input("Password", type="password", key="user_password")
        if st.button("Login as User"):
            try:
                bin_id_int = int(bin_id)
            except ValueError:
                st.error("Bin ID must be a number")
                return
            if check_user_credentials(bin_id, password):
                st.session_state.logged_in = True
                st.session_state.user_type = "user"
                st.session_state.bin_id = bin_id_int
                st.rerun()
            else:
                st.error("Invalid bin ID or password")

    with tab2:
        st.subheader("Admin Login")
        username = st.text_input("Username", key="admin_username")
        password = st.text_input("Password", type="password", key="admin_password")
        if st.button("Login as Admin"):
            if check_admin_credentials(username, password):
                st.session_state.logged_in = True
                st.session_state.user_type = "admin"
                st.session_state.bin_id = None
                st.rerun()
            else:
                st.error("Invalid username or password")

def user_page():
    st.header("👤 User — Report My Bin Full & Get ETA")
    st.write("If your household bin is full, report it and get the estimated arrival time for collection.")

    if not bins:
        st.error("No bins data available")
        return

    bin_id = st.session_state.bin_id
    selected_bin = next((b for b in bins if b["id"] == bin_id), None)
    if not selected_bin:
        st.error("Your bin not found")
        return

    # session state key to control whether status is shown
    status_shown_key = f"user_status_shown_{bin_id}"
    if status_shown_key not in st.session_state:
        st.session_state[status_shown_key] = False

    # Show status only after the user has toggled the 'My Bin Full' button
    if st.session_state.get(status_shown_key):
        st.write(f"Bin {selected_bin['id']} — status: {selected_bin['status']}")

    col1, col2 = st.columns([1,1])
    with col1:
        if st.button("🚩 My Bin Full", key=f"user_full_{bin_id}"):
            # mark bin full and request ETA
            try:
                res = update_bin_status(bin_id, "FULL")
            except Exception as e:
                st.error(f"Failed to mark bin full: {e}")
                res = None

            # Backend returns None on failure inside post_json; show helpful message
            if not res:
                st.warning("Could not update bin status — please check API URL and that the backend is running.")
            else:
                # success message and refresh
                msg = res.get("message") if isinstance(res, dict) else str(res)
                st.success(msg)
                # mark that status should now be visible
                st.session_state[status_shown_key] = True
                # use st.rerun() which is available in this Streamlit version
                try:
                    st.rerun()
                except Exception:
                    # fallback: stop execution so UI can be interacted with and refreshed manually
                    st.stop()
    with col2:
        if st.button("Get ETA", key=f"user_eta_{bin_id}"):
            eta = fetch_json(f"/eta/{bin_id}")
            if eta:
                # handle possible error detail from backend
                if isinstance(eta, dict) and eta.get("detail"):
                    st.error(eta.get("detail"))
                else:
                    st.success(f"Assigned Van: {eta.get('van_id')} — ETA: {eta.get('eta_minutes')} min (by {eta.get('eta_iso')})")


def admin_page():
    st.header("🛠️ Admin — Full Bins, Vans & Allocation")
    st.write("View all FULL bins, vans, and allocate an optimized route to a free van.")

    full_bins = fetch_json("/full-bins") or []
    vans = fetch_json("/vans") or []

    st.subheader("Full Bins")
    if not full_bins:
        st.info("No full bins at the moment")
    else:
        for b in full_bins:
            st.write(f"Bin {b['id']} — ({round(b['lat'],5)}, {round(b['lon'],5)})")

    st.subheader("Vans")
    for v in vans:
        status = v.get('status')
        assigned = v.get('assigned_route') or []
        st.write(f"{v['name']} — {status} — assigned stops: {len(assigned)}")

    st.subheader("Allocate Route")
    free_vans = [v for v in vans if v.get('status') == 'FREE']
    if not free_vans:
        st.info("No free vans available")
    else:
        if st.button("Allocate optimized routes to all free vans"):
            res = post_json("/allocate", {})
            if res and res.get('allocated'):
                st.success(f"Allocated routes to {len(res.get('allocations', []))} vans. Total distance: {res.get('total_distance_km')} km")
                for alloc in res.get('allocations', []):
                    van = alloc['van']
                    route = alloc['route']
                    with st.expander(f"Van {van['id']} Route"):
                        for step in route:
                            st.write(f"{step.get('type')} — ETA in {step.get('eta_minutes')} min — {step.get('location')}")
                st.rerun()  # Refresh to update vans status
            else:
                st.info(res.get('message') if res else 'Allocation failed')

# -------- Data (for login) --------
bins = fetch_json("/bins")

def logout():
    st.session_state.logged_in = False
    st.session_state.user_type = None
    st.session_state.bin_id = None
    st.rerun()

# -------- Main App --------
if not st.session_state.logged_in:
    login_form()
else:
    # Page selector based on user type
    if st.session_state.user_type == "user":
        page_options = ["Overview", "User"]
    else:  # admin
        page_options = ["Overview", "Admin"]
    
    page = st.selectbox("Select Page", page_options)

    # -------- Top Controls (Overview actions still available) --------
    colA, colB, colC = st.columns([1,1,1])
    with colA:
        if st.button("🚪 Logout"):
            logout()
    with colB:
        if st.button("🔄 Refresh data"):
            st.rerun()
    with colC:
        if st.session_state.user_type == "admin":
            if st.button("🎲 Randomize statuses (simulate sensors)"):
                post_json("/seed", {})
                st.rerun()
        else:
            st.write("Admin only: Randomize statuses")

    # -------- Data --------
    home = fetch_json("/")
    bins = fetch_json("/bins")
    route_data = fetch_json("/route")
    vans = fetch_json("/vans") or []

    # --- summary metrics ---
    total_bins = len(bins) if bins else 0
    full_bins_count = len([b for b in bins if b["status"].upper() == "FULL"]) if bins else 0
    free_vans = len([v for v in vans if v.get("status") == "FREE"]) if vans else 0

    m1, m2, m3 = st.columns([1,1,1])
    with m1:
        st.markdown(
            f"<div class='stat-card'><div class='stat-title'>Total bins</div><div class='stat-value'>{total_bins}</div></div>",
            unsafe_allow_html=True,
        )
    with m2:
        pct = f"{round((full_bins_count/total_bins*100) if total_bins else 0,1)}%" if total_bins else "0%"
        st.markdown(
            f"<div class='stat-card'><div class='stat-title'>Bins FULL</div><div class='stat-value'>{full_bins_count} ({pct})</div></div>",
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f"<div class='stat-card'><div class='stat-title'>Vans free</div><div class='stat-value'>{free_vans}</div></div>",
            unsafe_allow_html=True,
        )

    if page == "Overview":
        # Main layout: map left, controls right
        left, right = st.columns([2, 1], gap="large")

        with left:
            # -------- Map & Route (left column) --------
            st.subheader("🗺️ Map & Route")

            center = home["depot"] if home and "depot" in home else [17.385044, 78.486671]
            m = folium.Map(location=center, zoom_start=13)

            # Add bins
            if bins:
                for b in bins:
                    color = "red" if b["status"].upper() == "FULL" else "green"
                    folium.Marker(
                        [b["lat"], b["lon"]],
                        popup=f"Bin {b['id']} — {b['status']}",
                        icon=folium.Icon(color=color, icon="trash"),
                    ).add_to(m)

            # Add route if available
            total_distance_km = 0
            colors = ['blue', 'green', 'red', 'purple', 'orange']
            if route_data and "routes" in route_data and route_data["routes"]:
                total_distance_km = route_data.get('total_distance_km', 0)
                st.markdown(
                    f"<div class='distance-card'><div class='distance-title'>Total route distance (km)</div><div class='distance-value'>{total_distance_km}</div></div>",
                    unsafe_allow_html=True,
                )
                for i, route_info in enumerate(route_data["routes"]):
                    vehicle_id = route_info['vehicle_id']
                    route = route_info['route']
                    pts = [item["location"] for item in route]
                    color = colors[i % len(colors)]
                    folium.PolyLine(pts, weight=4, opacity=0.7, color=color, popup=f"Vehicle {vehicle_id}").add_to(m)
                    # Mark depot specially if first
                    if i == 0:
                        folium.Marker(
                            pts[0],
                            popup="Depot (Start/End)",
                            icon=folium.Icon(color="blue", icon="home"),
                        ).add_to(m)
                with st.expander("Show visit orders"):
                    for route_info in route_data["routes"]:
                        vehicle_id = route_info['vehicle_id']
                        route = route_info['route']
                        st.write(f"**Vehicle {vehicle_id}:**")
                        for step in route:
                            st.write(f"{step.get('type')} → {tuple(step['location'])}")
            elif route_data and "route" in route_data and route_data["route"]:  # fallback for old format
                pts = [item["location"] for item in route_data["route"]]
                folium.PolyLine(pts, weight=4, opacity=0.7).add_to(m)
                folium.Marker(
                    pts[0],
                    popup="Depot (Start/End)",
                    icon=folium.Icon(color="blue", icon="home"),
                ).add_to(m)
                total_distance_km = route_data.get('total_distance_km', 0)
                st.markdown(
                    f"<div class='distance-card'><div class='distance-title'>Total route distance (km)</div><div class='distance-value'>{total_distance_km}</div></div>",
                    unsafe_allow_html=True,
                )
                with st.expander("Show visit order"):
                    for step in route_data["route"]:
                        st.write(f"{step.get('type')} → {tuple(step['location'])}")

            # Render folium map. Use a stable key derived from bins+route so it only changes when data changes
            try:
                payload = {'bins': bins, 'route': route_data, 'dist': total_distance_km}
                sig_raw = json.dumps(payload, sort_keys=True, default=str)
            except Exception:
                sig_raw = str(([(b.get("id"), b.get("status")) for b in bins], route_data, total_distance_km))
            sig = hashlib.sha1(sig_raw.encode()).hexdigest()[:12]
            st_folium(m, width="100%", height=650, key=f"main_folium_map_{sig}")

            # Add a bar chart for bin statuses
            st.subheader("📊 Bin Status Overview")
            chart_data = {
                'Status': ['Full', 'Empty'],
                'Count': [full_bins_count, total_bins - full_bins_count]
            }
            chart_df = pd.DataFrame(chart_data).set_index('Status')
            st.bar_chart(chart_df)

        with right:
            # Controls area (right column)
            st.subheader("📍 Bins")
            
            # Map Legend
            st.markdown(
                """
                <div class='card' style='margin-bottom: 16px;'>
                    <h4 style='margin: 0 0 8px 0; color: #1e293b;'>Map Legend</h4>
                    <div style='display: flex; gap: 16px;'>
                        <div style='display: flex; align-items: center; gap: 8px;'>
                            <div style='width: 12px; height: 12px; background-color: #22c55e; border-radius: 50%;'></div>
                            <span style='font-size: 14px; color: #64748b;'>Empty Bin</span>
                        </div>
                        <div style='display: flex; align-items: center; gap: 8px;'>
                            <div style='width: 12px; height: 12px; background-color: #ef4444; border-radius: 50%;'></div>
                            <span style='font-size: 14px; color: #64748b;'>Full Bin</span>
                        </div>
                        <div style='display: flex; align-items: center; gap: 8px;'>
                            <div style='width: 12px; height: 12px; background-color: #3b82f6; border-radius: 50%;'></div>
                            <span style='font-size: 14px; color: #64748b;'>Depot</span>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            
            if st.session_state.user_type == "admin":
                if bins:
                    for b in bins:
                        cols = st.columns([1,1,1,1])
                        cols[0].markdown(f"**Bin {b['id']}**")
                        cols[1].write(f"{b['status']}")
                        if cols[2].button("Mark FULL", key=f"full_{b['id']}"):
                            update_bin_status(b['id'], "FULL")
                            st.rerun()
                        if cols[3].button("Mark EMPTY", key=f"empty_{b['id']}"):
                            update_bin_status(b['id'], "EMPTY")
                            st.rerun()
            else:
                # For users, show only their bin
                if bins:
                    user_bin = next((b for b in bins if b["id"] == st.session_state.bin_id), None)
                    if user_bin:
                        st.write(f"**Your Bin {user_bin['id']}**: {user_bin['status']}")
                    else:
                        st.error("Your bin not found")
    elif page == "User":
        user_page()
    elif page == "Admin":
        admin_page()