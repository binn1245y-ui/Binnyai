
import streamlit as st
import requests
import base64
import uuid

from PIL import Image
from io import BytesIO
from supabase import create_client


# =========================================
# BINNYAI CONFIGURATION
# =========================================

st.set_page_config(
    page_title="BINNYAI AI Studio",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed"
)

GPU_API_URL = st.secrets.get("GPU_API_URL", "").strip().rstrip("/")
GPU_API_KEY = st.secrets.get("GPU_API_KEY", "").strip()

SUPABASE_URL = st.secrets.get("SUPABASE_URL", "").strip()
SUPABASE_ANON_KEY = st.secrets.get("SUPABASE_ANON_KEY", "").strip()


# =========================================
# SESSION STATE
# =========================================

defaults = {
    "user": None,
    "supabase_client": None,
    "history": [],
    "page": "Home"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================
# SUPABASE
# =========================================

def get_supabase():

    if not SUPABASE_URL or not SUPABASE_ANON_KEY:
        raise RuntimeError("Supabase Secrets missing.")

    if st.session_state.supabase_client is None:
        st.session_state.supabase_client = create_client(
            SUPABASE_URL,
            SUPABASE_ANON_KEY
        )

    return st.session_state.supabase_client


# =========================================
# CUSTOM CSS
# =========================================

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(
            circle at top right,
            #30205b 0%,
            transparent 35%
        ),
        linear-gradient(
            135deg,
            #080812,
            #101020,
            #090912
        );
    color: #ffffff;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1200px;
}

h1, h2, h3 {
    color: #e3d5ff !important;
}

p, label, span {
    color: #d9d7e8;
}

.stButton > button {
    width: 100%;
    border: 1px solid #8059df;
    border-radius: 12px;
    background: linear-gradient(
        110deg,
        #7849e8,
        #4931ad
    );
    color: white;
    font-weight: 700;
    min-height: 45px;
    transition: 0.2s;
}

.stButton > button:hover {
    border-color: #b99aff;
    background: linear-gradient(
        110deg,
        #9568ff,
        #6545d8
    );
    color: white;
}

.stTextInput input,
.stTextArea textarea {
    background: #17172a !important;
    color: white !important;
    border: 1px solid #393454;
    border-radius: 10px;
}

div[data-baseweb="select"] > div {
    background: #17172a;
    border-color: #393454;
}

div[data-testid="stMetric"] {
    background: #17172a;
    padding: 18px;
    border: 1px solid #393454;
    border-radius: 14px;
}

div[data-testid="stMetricValue"] {
    color: #c9aaff;
}

hr {
    border-color: #34304a;
}

.hero {
    background: linear-gradient(
        120deg,
        #21163e,
        #17172d,
        #28204a
    );
    border: 1px solid #514078;
    border-radius: 22px;
    padding: 35px;
    margin-bottom: 25px;
}

.hero-title {
    font-size: 42px;
    font-weight: 900;
    color: #ffffff;
}

.hero-subtitle {
    color: #c7b8ed;
    font-size: 16px;
}

.feature {
    background: #17172a;
    border: 1px solid #393454;
    border-radius: 16px;
    padding: 20px;
    min-height: 135px;
}

.small-muted {
    color: #aaa4c4;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)


# =========================================
# HEADER
# =========================================

st.markdown("""
<div style="text-align:center; padding:10px;">
    <div style="
        font-size:38px;
        font-weight:900;
        letter-spacing:4px;
        color:#c9aaff;">
        ✨ BINNYAI
    </div>
    <div class="small-muted">
        YOUR AI IMAGE CREATION STUDIO
    </div>
</div>
""", unsafe_allow_html=True)

st.divider()


# =========================================
# CONNECTION
# =========================================

try:
    supabase = get_supabase()
except Exception as e:
    st.error(str(e))
    st.stop()


# =========================================
# LOGIN / SIGNUP
# =========================================

if st.session_state.user is None:

    st.markdown("""
    <div class="hero">
        <div class="hero-title">
            Create Without Limits.
        </div>
        <div class="hero-subtitle">
            Turn your imagination into images with BINNYAI.
        </div>
    </div>
    """, unsafe_allow_html=True)

    login_tab, signup_tab = st.tabs([
        "🔐 Login",
        "✨ Create Account"
    ])

    with login_tab:

        st.subheader("Welcome Back")

        email = st.text_input(
            "Email Address",
            key="login_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login to BINNYAI", key="login"):

            if not email.strip() or not password:
                st.warning("Enter your email and password.")

            else:
                try:

                    result = supabase.auth.sign_in_with_password({
                        "email": email.strip(),
                        "password": password
                    })

                    if result.user:
                        st.session_state.user = result.user
                        st.rerun()

                    else:
                        st.error("Login failed.")

                except Exception as e:
                    st.error(f"Login error: {e}")

    with signup_tab:

        st.subheader("Create Your Account")

        new_email = st.text_input(
            "Email Address",
            key="new_email"
        )

        new_password = st.text_input(
            "Create Password",
            type="password",
            key="new_password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            key="confirm_password"
        )

        if st.button("Create BINNYAI Account", key="signup"):

            if not new_email.strip():
                st.warning("Enter your email.")

            elif len(new_password) < 8:
                st.warning("Password must be at least 8 characters.")

            elif new_password != confirm_password:
                st.error("Passwords do not match.")

            else:
                try:

                    result = supabase.auth.sign_up({
                        "email": new_email.strip(),
                        "password": new_password
                    })

                    if result.session and result.user:
                        st.session_state.user = result.user
                        st.rerun()

                    else:
                        st.success(
                            "Account created. Check your email "
                            "if confirmation is required, then log in."
                        )

                except Exception as e:
                    st.error(f"Signup error: {e}")


# =========================================
# MAIN APPLICATION
# =========================================

else:

    user = st.session_state.user
    user_email = getattr(user, "email", "User")

    st.markdown(
        f"### 👋 Welcome to BINNYAI"
    )

    st.caption(f"Logged in: {user_email}")

    # NAVIGATION

    nav1, nav2, nav3, nav4 = st.columns(4)

    with nav1:
        if st.button("🏠 Home"):
            st.session_state.page = "Home"

    with nav2:
        if st.button("🎨 Create"):
            st.session_state.page = "Create"

    with nav3:
        if st.button("🖼️ Gallery"):
            st.session_state.page = "Gallery"

    with nav4:
        if st.button("👤 Profile"):
            st.session_state.page = "Profile"

    st.divider()

    page = st.session_state.page


    # =====================================
    # HOME
    # =====================================

    if page == "Home":

        st.markdown("""
        <div class="hero">
            <div class="hero-title">
                Imagine. Create. Inspire.
            </div>
            <div class="hero-subtitle">
                Your creative world starts here.
                Generate images using Stable Diffusion XL.
            </div>
        </div>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Images Created", len(st.session_state.history))

        with col2:
            st.metric("Image Formats", "3")

        with col3:
            st.metric("AI Model", "SDXL")

        st.subheader("Explore BINNYAI")

        f1, f2 = st.columns(2)

        with f1:
            st.markdown("""
            <div class="feature">
                <h3>🎨 AI Image Creator</h3>
                <p>Create original images from text prompts.</p>
            </div>
            """, unsafe_allow_html=True)

        with f2:
            st.markdown("""
            <div class="feature">
                <h3>🖼️ Personal Gallery</h3>
                <p>View and download your recent creations.</p>
            </div>
            """, unsafe_allow_html=True)

        st.write("")
        if st.button("✨ Start Creating"):
            st.session_state.page = "Create"
            st.rerun()


    # =====================================
    # CREATE
    # =====================================

    elif page == "Create":

        st.title("🎨 Create Your Image")

        st.caption(
            "Describe your idea and let BINNYAI generate an image."
        )

        prompt = st.text_area(
            "Main Prompt",
            placeholder="Example: A beautiful mountain landscape at sunrise...",
            height=130,
            key="main_prompt"
        )

        negative = st.text_area(
            "Negative Prompt",
            placeholder="Blurry, low quality, distorted...",
            height=85,
            key="negative_prompt"
        )

        col1, col2 = st.columns(2)

        with col1:

            ratio = st.selectbox(
                "Aspect Ratio",
                ["1:1", "16:9", "9:16"]
            )

        with col2:

            steps = st.slider(
                "Generation Steps",
                15,
                35,
                25
            )

        guidance = st.slider(
            "Prompt Guidance",
            1.0,
            12.0,
            7.5,
            0.5
        )

        dimensions = {
            "1:1": (768, 768),
            "16:9": (768, 432),
            "9:16": (432, 768)
        }

        width, height = dimensions[ratio]

        st.caption(
            f"Output resolution: {width} × {height}"
        )

        if st.button("✨ Generate Image", key="generate"):

            if not prompt.strip():

                st.warning("Please enter a prompt.")

            elif not GPU_API_URL or not GPU_API_KEY:

                st.error("GPU API configuration missing.")

            else:

                try:

                    with st.spinner(
                        "BINNYAI is creating your image..."
                    ):

                        response = requests.post(
                            GPU_API_URL + "/generate",

                            headers={
                                "x-api-key": GPU_API_KEY
                            },

                            json={
                                "prompt": prompt.strip(),
                                "negative_prompt": negative.strip(),
                                "width": width,
                                "height": height,
                                "steps": steps,
                                "guidance": guidance
                            },

                            timeout=600
                        )

                        response.raise_for_status()

                        data = response.json()

                        if "image" not in data:
                            raise ValueError("Image missing from GPU response.")

                        image_bytes = base64.b64decode(
                            data["image"],
                            validate=True
                        )

                        generated_image = Image.open(
                            BytesIO(image_bytes)
                        ).convert("RGB")

                        st.session_state.history.insert(
                            0,
                            {
                                "id": uuid.uuid4().hex,
                                "image": generated_image,
                                "image_bytes": image_bytes,
                                "prompt": prompt.strip()
                            }
                        )

                        st.session_state.history = (
                            st.session_state.history[:20]
                        )

                        st.success("Your image is ready!")

                        st.image(
                            generated_image,
                            caption="Created with BINNYAI",
                            use_container_width=True
                        )

                        st.download_button(
                            "⬇️ Download Image",
                            data=image_bytes,
                            file_name="binnyai_image.png",
                            mime="image/png"
                        )

                except requests.exceptions.Timeout:

                    st.error(
                        "Generation timed out. Check Colab GPU."
                    )

                except requests.exceptions.ConnectionError:

                    st.error(
                        "Cannot connect to GPU server. "
                        "Check Colab and Cloudflare tunnel."
                    )

                except requests.exceptions.HTTPError as e:

                    detail = (
                        e.response.text[:500]
                        if e.response is not None
                        else ""
                    )

                    st.error(f"GPU API error: {e} {detail}")

                except Exception as e:

                    st.error(f"Generation error: {e}")


    # =====================================
    # GALLERY
    # =====================================

    elif page == "Gallery":

        st.title("🖼️ Your Gallery")

        st.caption("Your latest 20 images in this session.")

        if not st.session_state.history:

            st.info("No images created yet. Start creating!")

        else:

            for index, item in enumerate(
                st.session_state.history
            ):

                with st.expander(
                    f"Image {index + 1}"
                ):

                    st.image(
                        item["image"],
                        use_container_width=True
                    )

                    st.caption(item["prompt"])

                    st.download_button(
                        "⬇️ Download",
                        data=item["image_bytes"],
                        file_name=f"binnyai_{item['id']}.png",
                        mime="image/png",
                        key=f"gallery_{item['id']}"
                    )


    # =====================================
    # PROFILE
    # =====================================

    elif page == "Profile":

        st.title("👤 Your Profile")

        st.markdown("""
        <div class="hero">
            <h2>BINNYAI Account</h2>
            <p>Your personal AI image studio.</p>
        </div>
        """, unsafe_allow_html=True)

        st.write("**Email Address**")
        st.write(user_email)

        st.write("**Images Created This Session**")
        st.write(len(st.session_state.history))

        st.write("**AI Model**")
        st.write("Stable Diffusion XL")

        st.divider()

        if st.button("🚪 Logout", key="profile_logout"):

            try:
                supabase.auth.sign_out()
            except Exception:
                pass

            st.session_state.user = None
            st.session_state.supabase_client = None
            st.session_state.history = []
            st.session_state.page = "Home"

            st.rerun()


# =========================================
# FOOTER
# =========================================

st.divider()

st.markdown("""
<div style="text-align:center; padding:20px;">
    <div style="
        font-size:22px;
        font-weight:900;
        color:#c9aaff;">
        ✨ BINNYAI
    </div>
    <div class="small-muted">
        AI IMAGE STUDIO • Powered by Stable Diffusion XL
    </div>
    <div class="small-muted">
        © 2026 BINNYAI
    </div>
</div>
""", unsafe_allow_html=True)
