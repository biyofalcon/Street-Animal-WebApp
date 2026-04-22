import streamlit as st
import os
import sqlite3      
import pandas as pd  
from database import init_db, add_animal, get_animals, update_status, add_volunteer, get_stats
from streamlit_js_eval import streamlit_js_eval
from streamlit_option_menu import option_menu # Added for top navigation

# --- INITIALIZATION ---
st.set_page_config(page_title="Street Souls Rescue", layout="wide", page_icon="🐾")
init_db()

# Ensure upload directories exist
for folder in ["uploads/photos", "uploads/resumes", "uploads/references"]:
    if not os.path.exists(folder):
        os.makedirs(folder)

# --- FULL CSS INJECTION (Mood Board Style) ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@700&family=Roboto:wght@400&display=swap');
/* Sağ üstteki GitHub ikonu ve 'Deploy' butonunu gizler */
    .stAppToolbar {
        display: none !important;
    }
    
    /* Sağ üstteki üç nokta (Menu) butonunu gizler */
    #MainMenu {
        visibility: hidden;
    }
    
    /* Alttaki 'Made with Streamlit' yazısını gizler */
    footer {
        visibility: hidden;
    }
    
    /* Header'daki boşluğu temizler */
    header {
        visibility: hidden;
    }
    /* Hide Sidebar completely */
    [data-testid="stSidebar"] { display: none; }

    /* Global Styles */
    .stApp { background-color: #F7F1E3; } /* Cream/Beige Background */
    .main-header { 
        font-family: 'Poppins', sans-serif;
        text-align: center; 
        font-size: 48px; 
        font-weight: 800; 
        color: #4E4439; /* Earth Brown */
        padding-top: 20px; 
    }
    .sub-header { 
        text-align: center; 
        color: #4E4439; 
        font-size: 18px; 
        margin-bottom: 40px; 
        font-style: italic;
    }
    
    /* Centered Card Effect */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF !important;
        border: none !important;
        border-radius: 25px !important;
        padding: 40px !important;
        box-shadow: 0 10px 25px rgba(78, 68, 57, 0.1);
    }

    /* Requirement Cards */
    .req-box {
        background-color: #82A67D !important; /* Sage Green */
        color: white !important;
        padding: 25px;
        border-radius: 15px;
        text-align: center;
        font-weight: 600;
        min-height: 120px;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    /* Buttons */
    .stButton>button {
        background-color: #82A67D !important; /* Sage Green */
        color: #FFFFFF !important;
        border-radius: 12px !important;
        height: 3.8em !important;
        width: 100% !important;
        font-weight: bold !important;
        font-size: 16px !important;
        border: none !important;
        transition: 0.3s;
    }
    .stButton>button:hover {
        background-color: #4E4439 !important; /* Earth Brown on hover */
        color: #FFF !important;
    }
    
    /* Form Input Labels */
    label { font-weight: 600 !important; color: #4E4439 !important; }
            
    </style>
    """, unsafe_allow_html=True)


# --- TOP NAVIGATION MENU ---
# This replaces the sidebar and fixes the 'choice' NameError
choice = option_menu(
    menu_title=None, 
    options=["Home", "Meet Our Animals", "Volunteer", "Report a Sighting", "Saved Animals", "Admin Panel"],
    icons=["house", "search", "person-heart", "megaphone", "check-circle", "shield-lock"], 
    orientation="horizontal",
    styles={
        "container": {"padding": "0!important", "background-color": "#FFFFFF", "border-radius": "0px"},
        "icon": {"color": "#82A67D", "font-size": "18px"}, 
        "nav-link": {"font-size": "14px", "text-align": "center", "color": "#4E4439", "font-family": "Poppins"},
        "nav-link-selected": {"background-color": "#82A67D", "color": "white"},
    }
)

# --- PAGE: HOME ---
if choice == "Home":
    st.markdown('<div class="main-header">Street Souls Rescue</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Where every paw finds a path home.</div>', unsafe_allow_html=True)
    st.image("https://images.unsplash.com/photo-1450778869180-41d0601e046e?auto=format&fit=crop&w=1200&q=80", use_container_width=True)
    
    st.write("##")
    
    # Dynamic Stats from DB
    in_care, vol_count, saved_count = get_stats()
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Patients in care", in_care)
    col2.metric("Active volunteers", vol_count)
    col3.metric("Successfully adopted", saved_count)

# --- PAGE: MEET OUR ANIMALS ---
elif choice == "Meet Our Animals":
    st.markdown('<div class="main-header">Meet Our Animals</div>', unsafe_allow_html=True)
    
    data = get_animals("Reported")
    if not data.empty:
        cols = st.columns(3)
        for index, row in data.iterrows():
            with cols[index % 3]:
                with st.container(border=True):
                    if row['photo_path'] and os.path.exists(row['photo_path']):
                        st.image(row['photo_path'], use_container_width=True)
                    else:
                        st.image("https://via.placeholder.com/400x300?text=No+Photo+Available", use_container_width=True)
                    
                    st.subheader(f"{row['species']} - {row['breed']}")
                    st.info(f"📍 {row['location']}")
                    st.write(f"**Details:** {row['description']}")
                    
                    if st.button(f"Mark as Saved", key=f"save_btn_{row['id']}"):
                        update_status(row['id'], "Saved")
                        st.success(f"Successfully saved!")
                        st.rerun()
    else:
        st.info("No animals are currently waiting for rescue.")

# --- PAGE: VOLUNTEER ---
elif choice == "Volunteer":
    st.markdown('<div class="main-header">Volunteer With Us</div>', unsafe_allow_html=True)
    
    r1, r2, r3 = st.columns(3)
    r1.markdown('<div class="req-box">Must be age<br>16 or older</div>', unsafe_allow_html=True)
    r2.markdown('<div class="req-box">Stable living<br>situation</div>', unsafe_allow_html=True)
    r3.markdown('<div class="req-box">Ability to<br>provide care</div>', unsafe_allow_html=True)

    st.write("##")
    _, center, _ = st.columns([1, 2, 1])
    with center:
        with st.form("volunteer_form", clear_on_submit=True):
            v_name = st.text_input("Your Name")
            v_email = st.text_input("Email Address")
            v_interest = st.selectbox("Area of Interest", ["Animal Care", "Transport", "Photography", "Admin"])
            v_resume = st.file_uploader("Upload Resume (PDF)", type=['pdf'])
            
            if st.form_submit_button("Submit Application"):
                if v_name and v_email:
                    res_p = f"uploads/resumes/{v_name}_resume.pdf" if v_resume else ""
                    if v_resume:
                        with open(res_p, "wb") as f: f.write(v_resume.getbuffer())
                    add_volunteer(v_name, "", v_email, "", v_interest, res_p, "")
                    st.success("Application successfully submitted!")
                else:
                    st.error("Please fill out Name and Email.")

# --- PAGE: REPORT A SIGHTING ---
elif choice == "Report a Sighting":
    st.markdown('<div class="main-header">Report a Sighting!</div>', unsafe_allow_html=True)
    
    if 'current_coords' not in st.session_state:
        st.session_state.current_coords = ""

    _, center, _ = st.columns([1, 2, 1])
    with center:
        col_gps, col_hint = st.columns([1, 2])
        with col_gps:
            if st.button("📍 Use My Location"):
                loc_val = streamlit_js_eval(js_expressions="done(navigator.geolocation.getCurrentPosition(pos => { window.parent.postMessage(pos.coords.latitude + ', ' + pos.coords.longitude, '*') }));", want_output=True, key='get_gps')
                if loc_val:
                    st.session_state.current_coords = loc_val
        
        with st.form("sighting_form", clear_on_submit=True):
            s_type = st.selectbox("Type of Animal", ["Dog", "Cat", "Other"])
            s_breed = st.text_input("Breed / Color")
            s_loc = st.text_input("Location / Coordinates", value=st.session_state.current_coords)
            s_desc = st.text_area("Description")
            s_photo = st.file_uploader("Upload Photo", type=['jpg', 'png'])
            
            if st.form_submit_button("Submit Report"):
                path = ""
                if s_photo:
                    path = f"uploads/photos/{s_photo.name}"
                    with open(path, "wb") as f: f.write(s_photo.getbuffer())
                add_animal("Unknown", s_type, s_breed, s_desc, s_loc, "General", "", "", path)
                st.success("Reported successfully!")
                st.session_state.current_coords = ""

# --- PAGE: SAVED ANIMALS ---
elif choice == "Saved Animals":
    st.markdown('<div class="main-header">Successfully Saved</div>', unsafe_allow_html=True)
    saved_data = get_animals("Saved")
    if not saved_data.empty:
        st.dataframe(saved_data, use_container_width=True)
    else:
        st.info("No saved records found.")

# --- PAGE: ADMIN PANEL ---
elif choice == "Admin Panel":
    st.markdown('<div class="main-header">Admin Dashboard</div>', unsafe_allow_html=True)
    conn = sqlite3.connect('animals.db')
    vol_df = pd.read_sql_query("SELECT * FROM volunteers", conn)
    conn.close()

    if not vol_df.empty:
        st.subheader("Volunteer Applications")
        st.dataframe(vol_df, use_container_width=True)
        for index, row in vol_df.iterrows():
            if row['resume_path'] and os.path.exists(row['resume_path']):
                with open(row['resume_path'], "rb") as f:
                    st.download_button(f"Download Resume: {row['name']}", f, file_name=f"{row['name']}.pdf", key=f"admin_{index}")
    else:
        st.info("No applications yet.")