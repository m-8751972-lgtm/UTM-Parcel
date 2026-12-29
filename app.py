"""
UTM ParcelHub - Prototype Akademik (Versi Profesional)
Jalankan aplikasi: streamlit run app.py

Susunan fail:
- app.py                  : Logik data, carta Altair & semua halaman (Utama/Admin/Student/Rider)
- styles.py               : Penggayaan kad putih, warna pastel & tema UTM
- .streamlit/config.toml  : Warna asas, font & sidebar maroon
- assets/                 : Banner kampus & lakaran line-art sidebar
"""

import io
import json
import random
from datetime import date, timedelta
from pathlib import Path

import altair as alt
import pandas as pd
import qrcode
import streamlit as st

from styles import apply_custom_theme


# ==========================================
# 1. Setup & Tetapan Asas
# ==========================================
BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "data.json"
LOGO_FILE = BASE_DIR / "logo.png"
SIDEBAR_ART_FILE = BASE_DIR / "assets" / "sidebar_campus.png"

# Jarak demo (unit) dari pusat parcel ke kolej kediaman UTM Skudai
COLLEGE_DISTANCES = {
    "KTDI": 2.0,
    "KTF": 2.5,
    "KTC": 3.0,
    "KRP": 3.0,
    "KTHO": 3.5,
    "KTR": 4.0,
    "KDSE": 4.5,
    "KDOJ": 5.0,
    "KP": 5.5,
}

# Nilai tetapan lalai (boleh diubah secara demo dalam halaman Settings)
DEFAULT_SETTINGS = {
    "rate_per_unit": 1.00,
    "free_days": 3,
    "storage_per_day": 1.00,
    "rider_share": 0.80,
}

ADMIN_PASSWORD = "admin123"  # Demo sahaja untuk presentation
STUDENT_PASSWORD = "student123"
RIDER_PASSWORD = "rider123"

TRACKING_STEPS = [
    "Pending Collection",
    "Requested",
    "Out for Delivery",
    "Delivered",
    "Collected",
]

# Warna rasmi untuk carta donut & status badge (ikut rujukan rekaan)
STATUS_COLORS = {
    "Pending Collection": "#7A0F30",
    "Collected": "#F58234",
    "Out for Delivery": "#9C4FB5",
    "Delivered": "#2E8B3D",
    "Requested": "#2563EB",
    "Overdue": "#B8B0B5",
}

STATUS_PILL_STYLE = {
    "Pending Collection": ("#FFF0C2", "#8A5A00"),
    "Overdue": ("#FCD8DC", "#A61C2B"),
    "Requested": ("#EADCF8", "#6B21A8"),
    "Pending Assignment": ("#FFEBCC", "#9A4E00"),
    "Assigned": ("#DCEBFF", "#1D4ED8"),
    "Out for Delivery": ("#D8ECFF", "#1D4ED8"),
    "Delivered": ("#D9F2DF", "#1E6F31"),
    "Completed": ("#D9F2DF", "#1E6F31"),
    "Collected": ("#FCE5D1", "#9C4600"),
    "Open": ("#FFEBCC", "#9A4E00"),
    "Resolved": ("#D9F2DF", "#1E6F31"),
}

STUDENT_SECTIONS = [
    "Track Parcel",
    "Book Delivery",
    "My Dashboard",
]

ADMIN_MENU_ITEMS = [
    ("Dashboard", "nav_dashboard", ":material/home:"),
    ("Parcel Management", "nav_parcels", ":material/inventory_2:"),
    ("Delivery Requests", "nav_requests", ":material/local_shipping:"),
    ("Rider Management", "nav_riders", ":material/two_wheeler:"),
    ("Reports", "nav_reports", ":material/bar_chart:"),
    ("Settings", "nav_settings", ":material/settings:"),
]


# ==========================================
# 2. Kelas Utama: ParcelHub (Logik & Data)
# ==========================================
class ParcelHub:
    """Menguruskan data parcel, request, rider, report dan tetapan dalam data.json."""

    def __init__(self):
        self.seeding = False
        self.load_data()

    def load_data(self):
        if not DATA_FILE.exists():
            self.seed_demo_data()
            return

        try:
            raw = DATA_FILE.read_text(encoding="utf-8")
            self.data = json.loads(raw)
        except json.JSONDecodeError:
            st.error("Fail data.json rosak. Pergi ke Settings dan tekan Reset Demo Data.")
            st.stop()

        # Pastikan kunci tetapan wujud untuk fail data.json versi lama
        if "settings" not in self.data:
            self.data["settings"] = dict(DEFAULT_SETTINGS)

    def save_data(self):
        if self.seeding:
            return
        DATA_FILE.write_text(json.dumps(self.data, indent=2), encoding="utf-8")

    @property
    def cfg(self):
        return self.data.get("settings", DEFAULT_SETTINGS)

    def seed_demo_data(self):
        """Hasilkan 150 rekod parcel contoh supaya graf dan jadual nampak penuh."""
        self.seeding = True
        random.seed(42)

        self.data = {
            "parcels": {},
            "requests": {},
            "riders": {},
            "reports": {},
            "settings": dict(DEFAULT_SETTINGS),
        }

        # 5 rekod utama paling atas (serupa rujukan presentation)
        starter_parcels = [
            ("P001", "Aina Binti Ahmad", "0123456789", 0, "Out for Delivery"),
            ("P002", "Tan Wei Sheng", "0134445555", 1, "Delivered"),
            ("P003", "Lim Jia En", "0123456789", 2, "Pending Collection"),
            ("P004", "Ng Kah Yee", "0145556666", 1, "Requested"),
            ("P005", "Siti Nur Aisyah", "0156667777", 6, "Overdue"),
            ("P006", "Danish Hakim", "0123456789", 5, "Pending Collection"),
        ]

        self.add_rider("Hakim", "0111111111")
        self.add_rider("Siti", "0122222222")

        for pid, name, phone, days_ago, initial_kind in starter_parcels:
            self.add_parcel(pid, name, phone, days_ago)
            if initial_kind in ("Out for Delivery", "Delivered", "Requested"):
                college = {"P001": "KTDI", "P002": "KTF", "P004": "KTC"}[pid]
                rid = self.create_request([pid], name, phone, college, "MA1-204")
                if initial_kind != "Requested":
                    self.assign_rider(rid, "0111111111")
                    self.update_request_status(rid, initial_kind)

        # Tambah parcel rawak sehingga genap 150 parcel
        student_names = [
            "Aina Binti Ahmad",
            "Tan Wei Sheng",
            "Lim Jia En",
            "Ng Kah Yee",
            "Siti Nur Aisyah",
            "Arif Hakim",
            "Priya Nair",
            "Daniel Wong",
            "Farah Izzati",
        ]
        status_choices = [
            "Pending Collection",
            "Collected",
            "Out for Delivery",
            "Delivered",
            "Overdue",
            "Requested",
        ]
        status_weights = [30, 25, 17, 15, 8, 5]
        colleges = ["KTDI", "KTF", "KTC", "KRP", "KTR"]
        college_weights = [32, 28, 24, 18, 12]

        for number in range(7, 151):
            pid = f"P{number:03d}"
            name = random.choice(student_names)
            phone = f"0160000{number:03d}"
            chosen = random.choices(status_choices, status_weights)[0]

            days_ago = random.randint(4, 9) if chosen == "Overdue" else random.randint(0, 3)
            self.add_parcel(pid, name, phone, days_ago)

            if chosen == "Collected":
                self.data["parcels"][pid]["status"] = "Collected"
                self.data["parcels"][pid]["collected"] = str(date.today())
            elif chosen in ("Out for Delivery", "Delivered", "Requested"):
                college = random.choices(colleges, college_weights)[0]
                rid = self.create_request([pid], name, phone, college, "Block Demo")
                if chosen != "Requested":
                    rider_phone = random.choice(["0111111111", "0122222222"])
                    self.assign_rider(rid, rider_phone)
                    self.update_request_status(rid, chosen)

        # Tambah 2 contoh report supaya halaman Reports nampak hidup
        self.data["reports"]["REP001"] = {
            "request": "R001",
            "problem": "Kotak sedikit kemek di penjuru, barang dalam masih elok.",
            "status": "Open",
        }
        self.data["reports"]["REP002"] = {
            "request": "R002",
            "problem": "Rider lewat 15 minit sebab hujan lebat di kawasan KTF.",
            "status": "Resolved",
        }

        self.seeding = False
        self.save_data()

    # --- Operasi Parcel ---
    def add_parcel(self, pid, name, phone, days_ago=0):
        arrived_date = date.today() - timedelta(days=days_ago)
        self.data["parcels"][pid] = {
            "name": name.strip(),
            "phone": phone.strip(),
            "arrived": str(arrived_date),
            "status": "Pending Collection",
            "collected": None,
        }
        self.save_data()

    def days_waiting(self, pid):
        parcel = self.data["parcels"][pid]
        arrived = date.fromisoformat(parcel["arrived"])
        end_date = date.fromisoformat(parcel["collected"]) if parcel["collected"] else date.today()
        return max(0, (end_date - arrived).days)

    def storage_charge(self, pid):
        extra_days = self.days_waiting(pid) - self.cfg["free_days"]
        return max(0, extra_days) * self.cfg["storage_per_day"]

    def get_parcel_status(self, pid):
        status = self.data["parcels"][pid]["status"]
        if status == "Pending Collection" and self.days_waiting(pid) > self.cfg["free_days"]:
            return "Overdue"
        return status

    def calculate_fees(self, pids, college):
        delivery_fee = COLLEGE_DISTANCES[college] * self.cfg["rate_per_unit"] * len(pids)
        storage_fee = sum(self.storage_charge(pid) for pid in pids)
        return delivery_fee, storage_fee

    # --- Operasi Rider & Request ---
    def add_rider(self, name, phone):
        self.data["riders"][phone.strip()] = {
            "name": name.strip(),
            "blacklisted": False,
        }
        self.save_data()

    def create_request(self, pids, name, phone, college, room):
        delivery_fee, storage_fee = self.calculate_fees(pids, college)
        rid = f"R{len(self.data['requests']) + 1:03d}"
        self.data["requests"][rid] = {
            "parcels": pids,
            "name": name.strip(),
            "phone": phone.strip(),
            "college": college,
            "room": room.strip(),
            "delivery_fee": delivery_fee,
            "storage_fee": storage_fee,
            "status": "Pending Assignment",
            "rider": None,
            "date": str(date.today()),
        }
        for pid in pids:
            self.data["parcels"][pid]["status"] = "Requested"
            self.data["parcels"][pid]["collected"] = str(date.today())
        self.save_data()
        return rid

    def assign_rider(self, rid, rider_phone):
        rider = self.data["riders"].get(rider_phone)
        if not rider or rider["blacklisted"]:
            return
        self.data["requests"][rid]["status"] = "Assigned"
        self.data["requests"][rid]["rider"] = rider_phone
        self.save_data()

    def update_request_status(self, rid, new_status):
        req = self.data["requests"][rid]
        req["status"] = new_status
        status_map = {
            "Out for Delivery": "Out for Delivery",
            "Delivered": "Delivered",
            "Completed": "Collected",
        }
        for pid in req["parcels"]:
            self.data["parcels"][pid]["status"] = status_map[new_status]
        self.save_data()

    # --- DataFrame untuk Jadual ---
    def get_parcel_table(self, pids):
        rows = []
        for pid in pids:
            parcel = self.data["parcels"][pid]
            rows.append({
                "Parcel ID": pid,
                "Student": parcel["name"],
                "Phone": parcel["phone"],
                "Status": self.get_parcel_status(pid),
                "Arrived": date.fromisoformat(parcel["arrived"]),
                "Days Waiting": self.days_waiting(pid),
                "Storage Fee (RM)": self.storage_charge(pid),
            })
        return pd.DataFrame(rows)

    def get_request_table(self, rids):
        rows = []
        for rid in rids:
            req = self.data["requests"][rid]
            rider_info = self.data["riders"].get(req["rider"], {})
            rows.append({
                "Request": rid,
                "Student": req["name"],
                "Parcel": ", ".join(req["parcels"]),
                "College": req["college"],
                "Room": req["room"],
                "Status": req["status"],
                "Rider": rider_info.get("name", "-"),
                "Rider Phone": req["rider"] or "-",
                "Total (RM)": req["delivery_fee"] + req["storage_fee"],
            })
        return pd.DataFrame(rows)

    def get_rider_request_table(self, rids):
        """Jadual ringkas untuk rider tanpa maklumat peribadi yang tidak diperlukan."""
        rows = []
        for rid in rids:
            req = self.data["requests"][rid]
            rows.append({
                "Request": rid,
                "Parcel": ", ".join(req["parcels"]),
                "College": req["college"],
                "Room": req["room"],
                "Status": req["status"],
                "Total (RM)": req["delivery_fee"] + req["storage_fee"],
            })
        return pd.DataFrame(rows)


# ==========================================
# 3. Fungsi Bantuan UI (Komponen Reusable)
# ==========================================
def notify_and_rerun(message):
    st.session_state["flash"] = message
    st.rerun()


def navigate_to(portal, admin_page_name=None, student_section=None):
    st.session_state["portal"] = portal
    if admin_page_name:
        st.session_state["admin_page"] = admin_page_name
    if student_section:
        st.session_state["student_section"] = student_section
    st.rerun()


def navigate_to_login(role):
    """Hantar pengguna ke skrin log masuk untuk dashboard yang dipilih."""
    st.session_state["portal"] = "Login"
    st.session_state["requested_role"] = role
    st.session_state["logged_out"] = True
    st.session_state["authenticated_role"] = None


def render_welcome_banner(title, subtitle, user_label="admin", role="admin"):
    """Banner atas bergambar kampus UTM dengan pil tarikh & menu akaun."""
    with st.container(key="welcome_banner"):
        left_col, right_col = st.columns([2.6, 1.8], vertical_alignment="top")
        with left_col:
            st.markdown(
                f'<div class="welcome-title">{title}</div>'
                f'<p class="welcome-sub">{subtitle}</p>',
                unsafe_allow_html=True,
            )
        with right_col:
            pill_col, user_col = st.columns([1.35, 1], vertical_alignment="center")
            with pill_col:
                st.markdown(
                    f'<div class="top-pill">📅 {date.today():%a, %d %b %Y}</div>',
                    unsafe_allow_html=True,
                )
            with user_col:
                with st.popover(f"👤 {user_label}", key="admin_menu_pop"):
                    st.caption("Tukar paparan portal:")
                    st.button(
                        "Admin Dashboard",
                        icon=":material/admin_panel_settings:",
                        key="pop_go_admin",
                        on_click=navigate_to_login,
                        args=("Admin",),
                    )
                    st.button(
                        "Student Portal",
                        icon=":material/school:",
                        key="pop_go_student",
                        on_click=navigate_to_login,
                        args=("Student",),
                    )
                    st.button(
                        "Rider Portal",
                        icon=":material/two_wheeler:",
                        key="pop_go_rider",
                        on_click=navigate_to_login,
                        args=("Rider",),
                    )
                    if role == "admin":
                        st.button(
                            "Settings",
                            icon=":material/settings:",
                            key="pop_go_settings",
                            on_click=navigate_to_login,
                            args=("Admin",),
                        )


def render_kpi_card(icon, label, value, trend_text, icon_bg, icon_color, trend_up=True):
    """Kad KPI berwarna dengan bayang halus dan penunjuk trend."""
    trend_cls = "kpi-trend-up" if trend_up else "kpi-trend-down"
    arrow = "▲" if trend_up else "▼"
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-icon-box" style="background:{icon_bg}; color:{icon_color};">{icon}</div>
            <div>
                <p class="kpi-label">{label}</p>
                <div class="kpi-value-row">
                    <span class="kpi-value">{value}</span>
                    <span class="{trend_cls}">{arrow} {trend_text}</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_pill_html(status):
    bg, fg = STATUS_PILL_STYLE.get(status, ("#EFE9EC", "#4B3B42"))
    return f'<span class="status-pill" style="background:{bg}; color:{fg};">{status}</span>'


def show_dataframe(df, alt_text, height=None):
    """Paparkan jadual Pandas dengan format harga RM & tarikh."""
    if df.empty:
        st.info("Tiada rekod buat masa ini.", icon=":material/inbox:")
        return

    config = {}
    for col in df.columns:
        if "(RM)" in col:
            config[col] = st.column_config.NumberColumn(col, format="RM %.2f")
        elif col == "Arrived":
            config[col] = st.column_config.DateColumn(col, format="DD/MM/YYYY")
        elif col == "Days Waiting":
            config[col] = st.column_config.NumberColumn(col, format="%d days")

    extra = {"height": height} if height is not None else {}
    st.dataframe(df, hide_index=True, column_config=config, alt=alt_text, **extra)


def render_tracking_steps(status):
    active_status = "Pending Collection" if status == "Overdue" else status
    current_index = TRACKING_STEPS.index(active_status)
    progress = (current_index + 1) / len(TRACKING_STEPS)

    st.progress(progress, text=f"Step {current_index + 1} of {len(TRACKING_STEPS)}")
    cols = st.columns(len(TRACKING_STEPS))
    for i, step_name in enumerate(TRACKING_STEPS):
        with cols[i]:
            if i < current_index:
                st.markdown(f":green[:material/check_circle:] **{step_name}**")
            elif i == current_index:
                st.markdown(f":primary[:material/radio_button_checked:] **{step_name}**")
            else:
                st.caption(f":material/radio_button_unchecked: {step_name}")


def generate_qr_bytes(amount):
    buffer = io.BytesIO()
    qrcode.make(f"UTM ParcelHub DEMO RM{amount:.2f}").save(buffer, format="PNG")
    return buffer.getvalue()


@st.dialog("Parcel Details")
def show_parcel_dialog(hub, pid):
    """Dialog pop-up apabila butang View ditekan pada jadual aktiviti."""
    parcel = hub.data["parcels"][pid]
    status = hub.get_parcel_status(pid)

    top_left, top_right = st.columns([3, 1], vertical_alignment="center")
    with top_left:
        st.markdown(f"### {pid} — {parcel['name']}")
        st.caption(f"Phone: {parcel['phone']}")
    with top_right:
        st.markdown(status_pill_html(status), unsafe_allow_html=True)

    render_tracking_steps(status)
    st.space("small")

    m1, m2, m3 = st.columns(3)
    m1.metric("Arrived", date.fromisoformat(parcel["arrived"]).strftime("%d/%m/%Y"), border=True)
    m2.metric("Days Waiting", f"{hub.days_waiting(pid)} days", border=True)
    m3.metric("Storage Fee", f"RM{hub.storage_charge(pid):.2f}", border=True)

    if parcel["status"] == "Pending Collection":
        if st.button("Mark as Collected", type="primary", icon=":material/check_circle:"):
            parcel["status"] = "Collected"
            parcel["collected"] = str(date.today())
            hub.save_data()
            notify_and_rerun(f"Parcel {pid} marked as Collected.")


# ==========================================
# 4. Halaman Admin Dashboard (Ikut Rujukan)
# ==========================================
def render_admin_dashboard(hub):
    data = hub.data
    parcels = data["parcels"]
    requests = list(data["requests"].values())

    render_welcome_banner(
        "Welcome, Admin! 👋",
        "Here's an overview of the parcel system at UTM Skudai.",
        user_label="admin",
    )

    statuses = [hub.get_parcel_status(pid) for pid in parcels]
    pending_count = statuses.count("Pending Collection")
    overdue_count = statuses.count("Overdue")
    active_count = sum(req["status"] in ("Assigned", "Out for Delivery") for req in requests)
    completed_count = statuses.count("Delivered") + statuses.count("Collected")

    # Barisan 5 kad KPI berwarna
    kpi_cols = st.columns(5, gap="small")
    with kpi_cols[0]:
        render_kpi_card("📦", "Total Parcels", len(statuses), "+5%", "#F6E4EA", "#7A0F30", True)
    with kpi_cols[1]:
        render_kpi_card("🕒", "Pending Collection", pending_count, "+2%", "#FFF0DF", "#F58234", True)
    with kpi_cols[2]:
        render_kpi_card("⚠️", "Overdue Parcels", overdue_count, "-1%", "#FCE4E4", "#D32F2F", False)
    with kpi_cols[3]:
        render_kpi_card("🚚", "Active Deliveries", active_count, "+3%", "#E4F5E8", "#2E8B3D", True)
    with kpi_cols[4]:
        render_kpi_card("✅", "Completed Deliveries", completed_count, "+8%", "#EFE6FB", "#7E3AF2", True)

    st.space("small")

    # Barisan tengah: Carta Donut & Carta Bar Altair
    chart_left, chart_right = st.columns([1.02, 1], gap="medium")
    with chart_left:
        with st.container(key="card_donut"):
            st.markdown(
                '<div class="card-title-row"><span class="card-title-icon">◔</span>Parcel Status Distribution</div>',
                unsafe_allow_html=True,
            )
            if statuses:
                donut_col, legend_col = st.columns([1.05, 1], vertical_alignment="center")
                ordered_statuses = [
                    "Pending Collection",
                    "Collected",
                    "Out for Delivery",
                    "Delivered",
                    "Overdue",
                    "Requested",
                ]
                rows = []
                total = len(statuses)
                for st_name in ordered_statuses:
                    count = statuses.count(st_name)
                    if count > 0:
                        rows.append({
                            "Status": st_name,
                            "Count": count,
                            "Percent": round(count / total * 100),
                        })
                status_df = pd.DataFrame(rows)
                color_domain = list(status_df["Status"])
                color_range = [STATUS_COLORS.get(s, "#B8B0B5") for s in color_domain]

                donut = (
                    alt.Chart(status_df)
                    .mark_arc(innerRadius=54, outerRadius=92, padAngle=0.015)
                    .encode(
                        theta=alt.Theta("Count:Q"),
                        color=alt.Color(
                            "Status:N",
                            scale=alt.Scale(domain=color_domain, range=color_range),
                            legend=None,
                        ),
                        tooltip=["Status:N", "Count:Q", alt.Tooltip("Percent:Q", title="Share (%)")],
                    )
                )
                center_total = (
                    alt.Chart(pd.DataFrame({"txt": [str(total)]}))
                    .mark_text(fontSize=28, fontWeight="bold", color="#24131A", dy=-8)
                    .encode(text="txt:N")
                )
                center_sub = (
                    alt.Chart(pd.DataFrame({"txt": ["Total"]}))
                    .mark_text(fontSize=12, color="#6B5A61", dy=14)
                    .encode(text="txt:N")
                )

                with donut_col:
                    st.altair_chart(
                        (donut + center_total + center_sub)
                        .properties(height=225)
                        .configure_view(strokeWidth=0),
                        alt="Parcel status distribution donut chart",
                    )

                with legend_col:
                    legend_html = ""
                    for item in rows:
                        color = STATUS_COLORS.get(item["Status"], "#B8B0B5")
                        legend_html += (
                            f'<div class="donut-legend-row">'
                            f'<span class="donut-dot" style="background:{color};"></span>'
                            f'<span>{item["Status"]}</span>'
                            f'<span class="donut-pct">{item["Percent"]}%</span>'
                            f'</div>'
                        )
                    st.markdown(legend_html, unsafe_allow_html=True)
            else:
                st.info("No parcel data yet.")

    with chart_right:
        with st.container(key="card_bars"):
            st.markdown(
                '<div class="card-title-row"><span class="card-title-icon">📊</span>Delivery Requests by Residential College</div>',
                unsafe_allow_html=True,
            )
            if requests:
                college_counts = (
                    pd.Series([req["college"] for req in requests])
                    .value_counts()
                    .head(5)
                    .reset_index()
                )
                college_counts.columns = ["College", "Requests"]
                y_max = int(college_counts["Requests"].max()) + 8

                bars = (
                    alt.Chart(college_counts)
                    .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5, color="#7A0F30", size=44)
                    .encode(
                        x=alt.X(
                            "College:N",
                            sort="-y",
                            title=None,
                            axis=alt.Axis(labelAngle=0, labelFontSize=12, labelFontWeight="bold", ticks=False),
                        ),
                        y=alt.Y(
                            "Requests:Q",
                            title=None,
                            scale=alt.Scale(domain=[0, y_max]),
                            axis=alt.Axis(gridColor="#EFE6EA", ticks=False, domain=False),
                        ),
                        tooltip=["College:N", "Requests:Q"],
                    )
                )
                labels = bars.mark_text(dy=-8, fontSize=12, fontWeight="bold", color="#24131A").encode(
                    text="Requests:Q"
                )
                st.altair_chart(
                    (bars + labels)
                    .properties(height=225)
                    .configure_view(strokeWidth=0),
                    alt="Delivery requests by residential college bar chart",
                )
            else:
                st.info("No delivery requests yet. Click Reset Demo Data in Settings.")

    st.space("small")

    # Barisan bawah: Recent Parcel Activities + Quick Actions
    bottom_left, bottom_right = st.columns([1.45, 1], gap="medium")
    with bottom_left:
        with st.container(key="recent_card"):
            st.markdown(
                '<div class="maroon-card-header">◷ &nbsp;Recent Parcel Activities</div>',
                unsafe_allow_html=True,
            )

            # Header jadual
            h1, h2, h3, h4, h5 = st.columns([1.0, 1.85, 1.65, 1.25, 0.9])
            h1.markdown('<div class="act-hdr" style="padding-left:0.9rem;">Parcel ID</div>', unsafe_allow_html=True)
            h2.markdown('<div class="act-hdr">Student</div>', unsafe_allow_html=True)
            h3.markdown('<div class="act-hdr">Status</div>', unsafe_allow_html=True)
            h4.markdown('<div class="act-hdr">Date</div>', unsafe_allow_html=True)
            h5.markdown('<div class="act-hdr">Action</div>', unsafe_allow_html=True)

            recent_pids = list(parcels.keys())[:5]
            for pid in recent_pids:
                parcel = parcels[pid]
                status = hub.get_parcel_status(pid)
                arrived_str = date.fromisoformat(parcel["arrived"]).strftime("%d/%m/%Y")

                c1, c2, c3, c4, c5 = st.columns([1.0, 1.85, 1.65, 1.25, 0.9], vertical_alignment="center")
                c1.markdown(f'<div class="act-cell" style="padding-left:0.9rem; font-weight:700;">{pid}</div>', unsafe_allow_html=True)
                c2.markdown(f'<div class="act-cell">{parcel["name"]}</div>', unsafe_allow_html=True)
                c3.markdown(status_pill_html(status), unsafe_allow_html=True)
                c4.markdown(f'<div class="act-cell">{arrived_str}</div>', unsafe_allow_html=True)
                with c5:
                    if st.button("View", key=f"view_btn_{pid}"):
                        show_parcel_dialog(hub, pid)

    with bottom_right:
        with st.container(key="card_quick_actions"):
            st.markdown(
                '<div class="card-title-row"><span class="card-title-icon">📢</span>Quick Actions</div>',
                unsafe_allow_html=True,
            )
            qa_top_l, qa_top_r = st.columns(2, gap="small")
            with qa_top_l:
                st.button(
                    "🔍  Track Parcel  →\nCheck your parcel status",
                    key="qa_track",
                    on_click=navigate_to,
                    args=("Student", None, "Track Parcel"),
                )
            with qa_top_r:
                st.button(
                    "🚚  Book Delivery  →\nRequest hostel delivery",
                    key="qa_book",
                    on_click=navigate_to,
                    args=("Student", None, "Book Delivery"),
                )
            qa_bot_l, qa_bot_r = st.columns(2, gap="small")
            with qa_bot_l:
                st.button(
                    "🔳  View Payment QR  →\nScan to pay delivery fee",
                    key="qa_qr",
                    on_click=navigate_to,
                    args=("Student", None, "Book Delivery"),
                )
            with qa_bot_r:
                st.button(
                    "📄  Submit Report  →\nReport any issue",
                    key="qa_report",
                    on_click=navigate_to,
                    args=("Student", None, "My Dashboard"),
                )


# ==========================================
# 5. Halaman Pengurusan Admin
# ==========================================
def render_parcel_management(hub):
    data = hub.data
    render_welcome_banner("Parcel Management", "Register incoming parcels, track storage days and mark counter pickups.")

    col_add, col_pickup = st.columns(2, gap="medium")
    with col_add:
        with st.container(key="card_add_parcel"):
            st.markdown('<div class="card-title-row"><span class="card-title-icon">➕</span>Register New Parcel</div>', unsafe_allow_html=True)
            with st.form("add_parcel_form"):
                pid = st.text_input("Parcel ID", placeholder="e.g. P151").strip().upper()
                name = st.text_input("Recipient Name", placeholder="e.g. Aina Binti Ahmad")
                phone = st.text_input("Phone (digits only)", placeholder="e.g. 0123456789")
                if st.form_submit_button("Save Parcel", type="primary", icon=":material/save:"):
                    clean_phone = phone.strip()
                    if not pid or not name.strip() or not clean_phone.isdigit():
                        st.error("Please fill all fields. Phone must contain digits only.")
                    elif pid in data["parcels"]:
                        st.error(f"Parcel ID {pid} already exists.")
                    else:
                        hub.add_parcel(pid, name, clean_phone)
                        notify_and_rerun(f"Parcel {pid} registered successfully.")

    with col_pickup:
        with st.container(key="card_pickup_parcel"):
            st.markdown('<div class="card-title-row"><span class="card-title-icon">🏪</span>Self-Pickup at Counter</div>', unsafe_allow_html=True)
            waiting = [pid for pid, p in data["parcels"].items() if p["status"] == "Pending Collection"]
            if waiting:
                chosen = st.selectbox("Select parcel collected", waiting)
                if st.button("Mark as Collected", type="primary", icon=":material/check_circle:"):
                    data["parcels"][chosen]["status"] = "Collected"
                    data["parcels"][chosen]["collected"] = str(date.today())
                    hub.save_data()
                    notify_and_rerun(f"Parcel {chosen} marked as Collected.")
            else:
                st.info("No parcels waiting at counter.")

    st.space("small")
    with st.container(key="card_all_parcels"):
        st.markdown('<div class="card-title-row"><span class="card-title-icon">📋</span>All Parcels Directory</div>', unsafe_allow_html=True)
        s_col, f_col = st.columns([2, 1.5])
        query = s_col.text_input("Search Parcel ID or Student", placeholder="Type P001 or Aina...").strip().lower()
        status_filter = f_col.selectbox(
            "Filter Status",
            ["All", "Pending Collection", "Overdue", "Requested", "Out for Delivery", "Delivered", "Collected"],
        )

        filtered = []
        for pid, parcel in data["parcels"].items():
            current_status = hub.get_parcel_status(pid)
            match_text = not query or query in pid.lower() or query in parcel["name"].lower()
            match_status = status_filter == "All" or current_status == status_filter
            if match_text and match_status:
                filtered.append(pid)

        st.caption(f"Showing {len(filtered)} of {len(data['parcels'])} parcels.")
        show_dataframe(hub.get_parcel_table(filtered), "All parcel records")


def render_delivery_requests(hub):
    data = hub.data
    render_welcome_banner("Delivery Requests", "Assign available riders and monitor active hostel deliveries.")

    pending_rids = [rid for rid, r in data["requests"].items() if r["status"] == "Pending Assignment"]
    active_riders = [phone for phone, r in data["riders"].items() if not r["blacklisted"]]

    if pending_rids and active_riders:
        with st.container(key="card_assign"):
            st.markdown('<div class="card-title-row"><span class="card-title-icon">🧑‍✈️</span>Assign Rider to Request</div>', unsafe_allow_html=True)
            with st.form("assign_form"):
                c1, c2 = st.columns(2)
                rid = c1.selectbox("Request ID", pending_rids)
                rider_phone = c2.selectbox(
                    "Select Rider",
                    active_riders,
                    format_func=lambda p: f"{data['riders'][p]['name']} ({p})",
                )
                if st.form_submit_button("Confirm Assignment", type="primary", icon=":material/check:"):
                    hub.assign_rider(rid, rider_phone)
                    notify_and_rerun(f"Rider assigned to {rid}.")

    st.space("small")
    with st.container(key="card_req_table"):
        st.markdown('<div class="card-title-row"><span class="card-title-icon">🚚</span>All Delivery Requests</div>', unsafe_allow_html=True)
        show_dataframe(hub.get_request_table(list(data["requests"].keys())), "All delivery requests")


def render_rider_management(hub):
    data = hub.data
    render_welcome_banner("Rider Management", "Manage rider accounts, completed trips, earnings and blacklist controls.")

    if not data["riders"]:
        st.info("No riders registered yet.")
        return

    for phone, rider in data["riders"].items():
        jobs = [req for req in data["requests"].values() if req["rider"] == phone]
        completed = [req for req in jobs if req["status"] in ("Delivered", "Completed")]
        earnings = sum(req["delivery_fee"] * hub.cfg["rider_share"] for req in completed)

        with st.container(key=f"card_rider_{phone}"):
            c1, c2, c3 = st.columns([2, 2.2, 1], vertical_alignment="center")
            with c1:
                st.markdown(f"**{rider['name']}** &nbsp; {status_pill_html('Overdue' if rider['blacklisted'] else 'Delivered')}", unsafe_allow_html=True)
                st.caption(f"Phone: {phone} · Status: {'Blacklisted' if rider['blacklisted'] else 'Active'}")
            with c2:
                st.write(f"Completed Jobs: **{len(completed)}** &nbsp;|&nbsp; Earnings: **RM{earnings:.2f}**")
            with c3:
                flagged = st.toggle("Blacklist", value=rider["blacklisted"], key=f"bl_{phone}")
                if flagged != rider["blacklisted"]:
                    rider["blacklisted"] = flagged
                    hub.save_data()
                    notify_and_rerun(f"Updated status for {rider['name']}.")


def render_reports_page(hub):
    data = hub.data
    render_welcome_banner("Reports & Issues", "Review student complaints, delivery issues and estimated platform revenue.")

    reports = data["reports"]
    open_refs = [ref for ref, rep in reports.items() if rep["status"] == "Open"]
    completed_reqs = [req for req in data["requests"].values() if req["status"] in ("Delivered", "Completed")]
    net_profit = sum(
        req["delivery_fee"] * (1 - hub.cfg["rider_share"]) + req["storage_fee"]
        for req in completed_reqs
    )

    k1, k2, k3, k4 = st.columns(4, gap="small")
    with k1:
        render_kpi_card("📄", "Total Reports", len(reports), "+2%", "#F6E4EA", "#7A0F30", True)
    with k2:
        render_kpi_card("🟠", "Open Issues", len(open_refs), "active", "#FFF0DF", "#F58234", False)
    with k3:
        render_kpi_card("✅", "Resolved", len(reports) - len(open_refs), "done", "#E4F5E8", "#2E8B3D", True)
    with k4:
        render_kpi_card("💰", "Net Profit (Demo)", f"RM{net_profit:.2f}", "+8%", "#EFE6FB", "#7E3AF2", True)

    st.space("small")
    with st.container(key="card_reports_table"):
        st.markdown('<div class="card-title-row"><span class="card-title-icon">📝</span>Submitted Reports</div>', unsafe_allow_html=True)
        report_df = pd.DataFrame([
            {"Ref": ref, "Request": rep["request"], "Issue": rep["problem"], "Status": rep["status"]}
            for ref, rep in reports.items()
        ])
        show_dataframe(report_df, "Student issue reports")

    if open_refs:
        with st.container(key="card_resolve_report"):
            st.markdown('<div class="card-title-row"><span class="card-title-icon">✅</span>Resolve Report</div>', unsafe_allow_html=True)
            chosen_ref = st.selectbox("Select Open Report", open_refs)
            if st.button("Mark as Resolved", type="primary", icon=":material/done_all:"):
                reports[chosen_ref]["status"] = "Resolved"
                hub.save_data()
                notify_and_rerun(f"Report {chosen_ref} marked as Resolved.")


def render_settings_page(hub):
    render_welcome_banner("System Settings", "Adjust delivery rates, storage fees, switch portals or reset demo data.")

    left, right = st.columns([1.2, 1], gap="medium")
    with left:
        with st.container(key="card_pricing"):
            st.markdown('<div class="card-title-row"><span class="card-title-icon">⚙️</span>Pricing & Storage Policy</div>', unsafe_allow_html=True)
            with st.form("settings_form"):
                rate = st.number_input("Delivery rate per unit (RM)", min_value=0.5, value=float(hub.cfg["rate_per_unit"]), step=0.5)
                free_days = st.number_input("Free storage days", min_value=1, max_value=14, value=int(hub.cfg["free_days"]))
                storage_fee = st.number_input("Storage fee per extra day (RM)", min_value=0.5, value=float(hub.cfg["storage_per_day"]), step=0.5)
                rider_pct = st.slider("Rider commission share (%)", min_value=50, max_value=95, value=int(hub.cfg["rider_share"] * 100))

                if st.form_submit_button("Save Settings", type="primary", icon=":material/save:"):
                    hub.data["settings"] = {
                        "rate_per_unit": rate,
                        "free_days": int(free_days),
                        "storage_per_day": storage_fee,
                        "rider_share": rider_pct / 100.0,
                    }
                    hub.save_data()
                    notify_and_rerun("System settings saved successfully.")

    with right:
        with st.container(key="card_portal_switch"):
            st.markdown('<div class="card-title-row"><span class="card-title-icon">🔁</span>Demo Controls & Portals</div>', unsafe_allow_html=True)
            st.write("Switch quickly between user views during presentation:")
            st.button("Open Student Portal", icon=":material/school:", on_click=navigate_to, args=("Student", None, "Track Parcel"))
            st.button("Open Rider Portal", icon=":material/two_wheeler:", on_click=navigate_to, args=("Rider", None, None))
            st.space("small")
            st.caption("Demo accounts: Student `0123456789` (Aina) · Admin password `admin123`")
            if st.button("Reset Demo Data (150 Parcels)", type="primary", icon=":material/restart_alt:"):
                DATA_FILE.unlink(missing_ok=True)
                notify_and_rerun("Demo data (150 parcels) restored successfully.")


# ==========================================
# 6. Portal Student
# ==========================================
def render_student_portal(hub):
    data = hub.data
    render_welcome_banner(
        "Student Portal",
        "Track your parcels, book hostel delivery and pay via simulated QR code.",
        user_label="student",
        role="student",
    )

    with st.container(key="card_student_phone"):
        c1, c2 = st.columns([2, 1], vertical_alignment="bottom")
        phone = c1.text_input("Your Phone Number", value="0123456789", placeholder="e.g. 0123456789").strip()
        st.caption("Demo tip: Use `0123456789` (Aina) or track Parcel ID `P001`–`P005`.")

    st.session_state.setdefault("student_section", STUDENT_SECTIONS[0])
    section = st.segmented_control(
        "Student Section",
        STUDENT_SECTIONS,
        key="student_section",
        label_visibility="collapsed",
    )
    if section is None:
        section = STUDENT_SECTIONS[0]

    st.space("small")

    if section == "Track Parcel":
        with st.container(key="card_track"):
            st.markdown('<div class="card-title-row"><span class="card-title-icon">🔍</span>Track Parcel Status</div>', unsafe_allow_html=True)
            pid = st.text_input("Enter Parcel ID", value="P001", key="track_pid_input").strip().upper()
            if pid in data["parcels"]:
                parcel = data["parcels"][pid]
                status = hub.get_parcel_status(pid)
                st.markdown(f"### {pid} — {parcel['name']} &nbsp; {status_pill_html(status)}", unsafe_allow_html=True)
                render_tracking_steps(status)
                st.space("small")
                k1, k2, k3 = st.columns(3)
                k1.metric("Arrived", date.fromisoformat(parcel["arrived"]).strftime("%d/%m/%Y"), border=True)
                k2.metric("Days Waiting", f"{hub.days_waiting(pid)} days", border=True)
                k3.metric("Storage Fee", f"RM{hub.storage_charge(pid):.2f}", border=True)
            elif pid:
                st.error("Parcel ID not found. Please check again.")

    elif section == "Book Delivery":
        available = [
            pid for pid, p in data["parcels"].items()
            if p["phone"] == phone and p["status"] == "Pending Collection"
        ]
        left, right = st.columns([1.4, 1], gap="medium")
        with left:
            with st.container(key="card_book_form"):
                st.markdown('<div class="card-title-row"><span class="card-title-icon">🚚</span>Delivery Details</div>', unsafe_allow_html=True)
                if not available:
                    st.info("No pending parcels for this phone number. Try `0123456789`.")
                s_name = st.text_input("Recipient Name", value="Aina Binti Ahmad")
                college = st.selectbox("Residential College", list(COLLEGE_DISTANCES.keys()))
                room = st.text_input("Block & Room", value="M01-204")
                picked = st.multiselect("Select Parcels", available, default=available[:1])
                if picked:
                    show_dataframe(hub.get_parcel_table(picked), "Selected parcels for delivery")

        with right:
            with st.container(key="card_qr_pay"):
                st.markdown('<div class="card-title-row"><span class="card-title-icon">🔳</span>Payment QR (Demo)</div>', unsafe_allow_html=True)
                if picked:
                    delivery, storage = hub.calculate_fees(picked, college)
                    total = delivery + storage
                    st.metric("Total Payable", f"RM{total:.2f}", border=True)
                    st.caption(f"Delivery ({college}): RM{delivery:.2f} + Storage: RM{storage:.2f}")
                    st.image(generate_qr_bytes(total), width=190, caption="Simulated QR — no real payment.", alt="Simulated payment QR code")
                    if st.button("Confirm Payment (Simulation)", type="primary", icon=":material/check_circle:"):
                        if s_name.strip() and room.strip():
                            rid = hub.create_request(picked, s_name, phone, college, room)
                            notify_and_rerun(f"Delivery request {rid} created successfully!")
                        else:
                            st.error("Please enter name and room address.")
                else:
                    st.caption("Select at least one parcel to generate QR code.")

    elif section == "My Dashboard":
        my_pids = [pid for pid, p in data["parcels"].items() if p["phone"] == phone]
        my_rids = [rid for rid, r in data["requests"].items() if r["phone"] == phone]
        statuses = [hub.get_parcel_status(pid) for pid in my_pids]

        k1, k2, k3 = st.columns(3, gap="small")
        with k1:
            render_kpi_card("🕒", "Pending", statuses.count("Pending Collection"), "waiting", "#FFF0DF", "#F58234", True)
        with k2:
            render_kpi_card("⚠️", "Overdue", statuses.count("Overdue"), "check", "#FCE4E4", "#D32F2F", False)
        with k3:
            render_kpi_card("✅", "Collected", statuses.count("Collected"), "done", "#E4F5E8", "#2E8B3D", True)

        st.space("small")
        with st.container(key="card_my_parcels"):
            st.markdown('<div class="card-title-row"><span class="card-title-icon">📦</span>My Parcels</div>', unsafe_allow_html=True)
            show_dataframe(hub.get_parcel_table(my_pids), "Student parcels")

        with st.container(key="card_my_history"):
            st.markdown('<div class="card-title-row"><span class="card-title-icon">🧾</span>Delivery History</div>', unsafe_allow_html=True)
            show_dataframe(hub.get_request_table(my_rids), "Student delivery history")

        delivered = [rid for rid in my_rids if data["requests"][rid]["status"] in ("Delivered", "Completed")]
        if delivered:
            rid = st.selectbox("Select Delivery Request to Confirm", delivered)
            if data["requests"][rid]["status"] == "Delivered":
                if st.button("Confirm Parcel Received", type="primary"):
                    hub.update_request_status(rid, "Completed")
                    notify_and_rerun(f"Receipt confirmed for {rid}.")

        with st.container(key="card_student_report"):
            st.markdown('<div class="card-title-row"><span class="card-title-icon">💬</span>Complaint / Report Box</div>', unsafe_allow_html=True)
            st.caption("Submit an issue about parcel tracking, delivery or rider service. Reports are private to admin.")
            with st.form("student_issue_form"):
                report_request = st.selectbox(
                    "Related Request",
                    ["General / Not related to a request"] + my_rids,
                )
                issue = st.text_area("Describe the issue", placeholder="Tell us what happened...")
                if st.form_submit_button("Submit Report", icon=":material/send:"):
                    if issue.strip():
                        ref = f"REP{len(data['reports']) + 1:03d}"
                        data["reports"][ref] = {
                            "request": report_request,
                            "problem": issue.strip(),
                            "status": "Open",
                            "submitted_by": phone,
                        }
                        hub.save_data()
                        notify_and_rerun(f"Report {ref} submitted to admin.")
                    else:
                        st.error("Please enter issue details first.")


# ==========================================
# 7. Portal Rider
# ==========================================
def render_rider_portal(hub):
    data = hub.data
    render_welcome_banner(
        "Rider Portal",
        "Accept available hostel deliveries, update status and track your 80% earnings.",
        user_label="rider",
        role="rider",
    )

    with st.container(key="card_rider_select"):
        c1, c2 = st.columns([2, 1], vertical_alignment="bottom")
        selected = c1.selectbox(
            "Active Rider Account",
            list(data["riders"].keys()),
            format_func=lambda p: f"{data['riders'][p]['name']} ({p})",
        )

    rider_info = data["riders"][selected]
    mine = {rid: r for rid, r in data["requests"].items() if r["rider"] == selected}
    finished = [rid for rid, r in mine.items() if r["status"] in ("Delivered", "Completed")]
    active = [rid for rid in mine if rid not in finished]
    earnings = sum(mine[rid]["delivery_fee"] * hub.cfg["rider_share"] for rid in finished)

    k1, k2, k3 = st.columns(3, gap="small")
    with k1:
        render_kpi_card("🛵", "Active Tasks", len(active), "live", "#E4F5E8", "#2E8B3D", True)
    with k2:
        render_kpi_card("✅", "Completed", len(finished), "+5%", "#EFE6FB", "#7E3AF2", True)
    with k3:
        render_kpi_card("💰", "Total Earnings", f"RM{earnings:.2f}", f"{int(hub.cfg['rider_share']*100)}%", "#F6E4EA", "#7A0F30", True)

    st.space("small")
    if rider_info["blacklisted"]:
        st.error("This rider account is blacklisted and cannot accept new jobs.")

    open_ids = [rid for rid, r in data["requests"].items() if r["status"] == "Pending Assignment"]
    t_open, t_active, t_done = st.tabs(["Available Requests", "Active Tasks", "Completed History"])

    with t_open:
        with st.container(key="card_rider_open"):
            show_dataframe(hub.get_rider_request_table(open_ids), "Available delivery requests")
            if open_ids and not rider_info["blacklisted"]:
                rid = st.selectbox("Accept Request", open_ids)
                if st.button("Accept Job", type="primary", icon=":material/check:"):
                    hub.assign_rider(rid, selected)
                    notify_and_rerun(f"Job {rid} assigned to you.")

    with t_active:
        if not active:
            st.info("No active tasks right now.")
        for rid in active:
            req = mine[rid]
            next_status = "Out for Delivery" if req["status"] == "Assigned" else "Delivered"
            with st.container(key=f"card_task_{rid}"):
                c1, c2 = st.columns([3, 1.2], vertical_alignment="center")
                with c1:
                    st.markdown(f"**{rid}** &nbsp; {status_pill_html(req['status'])}", unsafe_allow_html=True)
                    st.write(f"Parcel: **{', '.join(req['parcels'])}** · Location: **{req['college']} ({req['room']})**")
                with c2:
                    if st.button(f"Set {next_status}", key=f"upd_{rid}", type="primary"):
                        hub.update_request_status(rid, next_status)
                        notify_and_rerun(f"{rid} updated to {next_status}.")

    with t_done:
        with st.container(key="card_rider_done"):
            show_dataframe(hub.get_rider_request_table(finished), "Completed delivery history")


# ==========================================
# 8. Titik Mula Aplikasi (Main)
# ==========================================
st.set_page_config(
    page_title="UTM ParcelHub",
    page_icon=":material/inventory_2:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Inisialisasi status halaman dan kawalan akses dashboard.
st.session_state.setdefault("portal", "Login")
st.session_state.setdefault("admin_page", "Dashboard")
st.session_state.setdefault("logged_out", True)
st.session_state.setdefault("authenticated_role", None)
st.session_state.setdefault("requested_role", "Admin")

# Skrin log masuk untuk tiga dashboard.
if st.session_state["logged_out"] or st.session_state["portal"] == "Login":
    apply_custom_theme("")
    _, mid, _ = st.columns([1, 1.3, 1])
    with mid:
        with st.container(key="card_login"):
            if LOGO_FILE.exists():
                st.image(str(LOGO_FILE), width=170, alt="Logo UTM")
            st.markdown("## UTM ParcelHub")
            st.caption("Track • Deliver • Connect")
            role = st.selectbox(
                "Choose Dashboard",
                ["Admin", "Student", "Rider"],
                index=["Admin", "Student", "Rider"].index(st.session_state["requested_role"]),
                key="login_role",
            )
            st.session_state["requested_role"] = role
            with st.form("login_form"):
                pw = st.text_input("Password", type="password")
                if st.form_submit_button(f"Login as {role}", type="primary"):
                    passwords = {
                        "Admin": ADMIN_PASSWORD,
                        "Student": STUDENT_PASSWORD,
                        "Rider": RIDER_PASSWORD,
                    }
                    if pw == passwords[role]:
                        st.session_state["logged_out"] = False
                        st.session_state["authenticated_role"] = role
                        st.session_state["portal"] = role
                        if role == "Admin":
                            st.session_state["admin_page"] = "Dashboard"
                        elif role == "Student":
                            st.session_state["student_section"] = "Track Parcel"
                        st.rerun()
                    else:
                        st.error("Wrong password.")
            with st.expander("Demo passwords"):
                st.caption("Admin: `admin123`")
                st.caption("Student: `student123`")
                st.caption("Rider: `rider123`")
    st.stop()

# Kenal pasti butang sidebar mana yang sedang aktif
active_nav_key = ""
if st.session_state["portal"] == "Admin":
    for label, key, _ in ADMIN_MENU_ITEMS:
        if label == st.session_state["admin_page"]:
            active_nav_key = key

apply_custom_theme(active_nav_key)

# Papar mesej toast apabila berjaya simpan/kemas kini data
if "flash" in st.session_state:
    st.toast(st.session_state.pop("flash"), icon=":material/check_circle:")

# Sidebar utama UTM Maroon
with st.sidebar:
    if LOGO_FILE.exists():
        st.image(str(LOGO_FILE), width=185, alt="Universiti Teknologi Malaysia Logo")
    st.markdown("### UTM ParcelHub")
    st.caption("Track • Deliver • Connect")
    st.space("small")

    if st.session_state["portal"] == "Admin":
        for label, key, icon in ADMIN_MENU_ITEMS:
            if st.button(label, key=key, icon=icon):
                st.session_state["admin_page"] = label
                st.rerun()
    elif st.session_state["portal"] == "Student":
        if st.button("Track Parcel", key="nav_student_track", icon=":material/search:"):
            st.session_state["student_section"] = "Track Parcel"
            st.rerun()
        if st.button("Book Delivery", key="nav_student_book", icon=":material/local_shipping:"):
            st.session_state["student_section"] = "Book Delivery"
            st.rerun()
        if st.button("My Dashboard", key="nav_student_dashboard", icon=":material/dashboard:"):
            st.session_state["student_section"] = "My Dashboard"
            st.rerun()
        if st.button("Complaint / Report", key="nav_student_report", icon=":material/report:"):
            st.session_state["student_section"] = "My Dashboard"
            st.rerun()
    else:
        if st.button("Rider Dashboard", key="nav_rider_dashboard", icon=":material/two_wheeler:"):
            st.rerun()

    if st.button("Logout", key="nav_logout", icon=":material/logout:"):
        st.session_state["logged_out"] = True
        st.session_state["authenticated_role"] = None
        st.session_state["portal"] = "Login"
        st.rerun()

    st.space("large")
    if SIDEBAR_ART_FILE.exists():
        st.image(str(SIDEBAR_ART_FILE), alt="UTM Campus Line Art")
    st.markdown(
        '<div class="sidebar-tagline">Innovating<br>Solutions Together</div>',
        unsafe_allow_html=True,
    )

# Jalankan data & paparkan halaman aktif
hub = ParcelHub()

if st.session_state["portal"] == "Student":
    render_student_portal(hub)
elif st.session_state["portal"] == "Rider":
    render_rider_portal(hub)
else:
    page = st.session_state["admin_page"]
    if page == "Dashboard":
        render_admin_dashboard(hub)
    elif page == "Parcel Management":
        render_parcel_management(hub)
    elif page == "Delivery Requests":
        render_delivery_requests(hub)
    elif page == "Rider Management":
        render_rider_management(hub)
    elif page == "Reports":
        render_reports_page(hub)
    elif page == "Settings":
        render_settings_page(hub)
