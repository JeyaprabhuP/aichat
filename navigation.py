import streamlit as st
import login
import app

st.set_page_config(layout="wide")

# ------------------ SESSION SETUP ------------------
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

# ------------------ ROUTING ------------------------
def get_page():
    return st.experimental_get_query_params().get("page", ["login"])[0]

def set_page(page):
    st.experimental_set_query_params(page=page)

# ------------------ NAVBAR -------------------------
def render_navbar(active):
    st.markdown(f"""
        <style>
            .navbar {{
                display:flex;
                gap:30px;
                padding:15px;
                background:#f7f7f7;
                border-bottom:1px solid #ddd;
                font-size:18px;
            }}
            .nav-item {{
                cursor:pointer;
                color:#444;
            }}
            .active {{
                font-weight:700;
                color:#000;
                border-bottom:3px solid #1a73e8;
            }}
        </style>

        <div class="navbar">
            <div class="nav-item {'active' if active=='chat' else ''}"
                onclick="window.location.href='?page=chat'">Chat</div>

            <div class="nav-item"
                onclick="window.location.href='?page=login'">Logout</div>
        </div>
    """, unsafe_allow_html=True)

# ------------------ MAIN ROUTER ---------------------
def main():
    page = get_page()

    # Protect pages
    if not st.session_state.authenticated and page != "login":
        set_page("login")
        st.experimental_rerun()

    # navbar only when logged in
    if st.session_state.authenticated and page != "login":
        render_navbar(page)

    # route pages
    if page == "login":
        login()
    elif page == "chat":
        app.main()

if __name__ == "__main__":
    main()
