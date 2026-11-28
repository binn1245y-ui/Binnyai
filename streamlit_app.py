
import streamlit as st
import requests
import base64
import uuid

from PIL import Image
from io import BytesIO
from supabase import create_client


# =========================================
# PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="BINNYAI",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =========================================
# CONFIGURATION FROM STREAMLIT SECRETS
# =========================================

GPU_API_URL = st.secrets.get("GPU_API_URL", "").strip().rstrip("/")
GPU_API_KEY = st.secrets.get("GPU_API_KEY", "").strip()

SUPABASE_URL = st.secrets.get("SUPABASE_URL", "").strip()
SUPABASE_ANON_KEY = st.secrets.get("SUPABASE_ANON_KEY", "").strip()


# =========================================
# SESSION STATE
# =========================================

if "user" not in st.session_state:
    st.session_state.user = None

if "supabase_client" not in st.session_state:
    st.session_state.supabase_client = None

if "history" not in st.session_state:
    st.session_state.history = []


# =========================================
# SUPABASE CLIENT
# =========================================

def get_supabase():

    if not SUPABASE_URL or not SUPABASE_ANON_KEY:
        raise RuntimeError(
            "Supabase configuration missing in Streamlit Secrets."
        )

    if st.session_state.supabase_client is None:
        st.session_state.supabase_client = create_client(
            SUPABASE_URL,
            SUPABASE_ANON_KEY
        )

    return st.session_state.supabase_client


# =========================================
# CUSTOM DESIGN
# =========================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #090912,
        #141025,
        #090912
    );
    color: white;
}

h1, h2, h3 {
    color: #c4aaff;
}

p, label, span {
    color: #eeeeff;
}

.stButton > button {
    width: 100%;
    background: linear-gradient(
        90deg,
        #7547e8,
        #4435c9
    );
    color: white;
    border: none;
    border-radius: 12px;
    padding: 10px;
    font-weight: bold;
}

.stButton > button:hover {
    background: linear-gradient(
        90deg,
        #9167ff,
        #6254ed
    );
    color: white;
}

.stTextArea textarea {
    background: #171528;
    color: white;
    border-radius: 10px;
}

.stTextInput input {
    background: #171528;
    color: white;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# =========================================
# HEADER
# =========================================

st.markdown(
    "<h1 style='text-align:center;'>✨ BINNYAI</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align:center;'>"
    "AI IMAGE STUDIO • Powered by Stable Diffusion XL"
    "</p>",
    unsafe_allow_html=True
)

st.divider()


# =========================================
# CONFIGURATION CHECK
# =========================================

try:
    supabase = get_supabase()

except Exception as e:
    st.error(str(e))
    st.stop()


# =========================================
# AUTHENTICATION
# =========================================

if st.session_state.user is None:

    st.markdown(
        "<h2 style='text-align:center;'>Welcome to BINNYAI</h2>",
        unsafe_allow_html=True
    )

    login_tab, signup_tab = st.tabs([
        "🔐 Login",
        "📝 Sign Up"
    ])

    # -------------------------------------
    # LOGIN
    # -------------------------------------

    with login_tab:

        st.subheader("Login to your account")

        email = st.text_input(
            "Email",
            key="login_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button(
            "Login",
            key="login_button",
            use_container_width=True
        ):

            if not email.strip() or not password:
                st.warning("Please enter email and password.")

            else:

                try:

                    result = supabase.auth.sign_in_with_password({
                        "email": email.strip(),
                        "password": password
                    })

                    if result.user:

                        st.session_state.user = result.user

                        st.success("Login successful!")

                        st.rerun()

                    else:
                        st.error("Login failed.")

                except Exception as e:
                    st.error(f"Login error: {e}")


    # -------------------------------------
    # SIGN UP
    # -------------------------------------

    with signup_tab:

        st.subheader("Create your BINNYAI account")

        new_email = st.text_input(
            "Email",
            key="signup_email"
        )

        new_password = st.text_input(
            "Create Password",
            type="password",
            key="signup_password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            key="confirm_password"
        )

        if st.button(
            "Create Account",
            key="signup_button",
            use_container_width=True
        ):

            if not new_email.strip():
                st.warning("Enter your email.")

            elif len(new_password) < 8:
                st.warning(
                    "Password must be at least 8 characters."
                )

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

                        st.success("Account created!")

                        st.rerun()

                    else:

                        st.success(
                            "Account created. Check your email "
                            "for confirmation, then log in."
                        )

                except Exception as e:
                    st.error(f"Signup error: {e}")


# =========================================
# IMAGE GENERATOR
# =========================================

else:

    st.success("Welcome to BINNYAI!")

    user_email = getattr(
        st.session_state.user,
        "email",
        ""
    )

    if user_email:
        st.caption(f"Logged in as: {user_email}")

    # -------------------------------------
    # LOGOUT
    # -------------------------------------

    if st.button(
        "Logout",
        key="logout_button"
    ):

        try:
            supabase.auth.sign_out()
        except Exception:
            pass

        st.session_state.user = None
        st.session_state.supabase_client = None
        st.session_state.history = []

        st.rerun()


    st.divider()

    st.header("🎨 Create Your Image")


    # -------------------------------------
    # PROMPTS
    # -------------------------------------

    prompt = st.text_area(
        "Image Prompt",
        placeholder="Describe the image you want to generate...",
        height=120
    )

    negative = st.text_area(
        "Negative Prompt",
        placeholder="Blurry, low quality, distorted, bad anatomy...",
        height=90
    )


    # -------------------------------------
    # IMAGE SETTINGS
    # -------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        ratio = st.selectbox(
            "Aspect Ratio",
            ["1:1", "16:9", "9:16"]
        )

    with col2:

        steps = st.slider(
            "Generation Steps",
            min_value=15,
            max_value=35,
            value=25
        )


    guidance = st.slider(
        "Prompt Guidance",
        min_value=1.0,
        max_value=12.0,
        value=7.5,
        step=0.5
    )


    # -------------------------------------
    # GENERATE BUTTON
    # -------------------------------------

    if st.button(
        "✨ Generate Image",
        key="generate_button",
        use_container_width=True
    ):

        if not prompt.strip():

            st.warning("Please enter an image prompt.")

        elif not GPU_API_URL or not GPU_API_KEY:

            st.error(
                "GPU API configuration missing. "
                "Check Streamlit Secrets."
            )

        else:

            # T4 FRIENDLY RESOLUTIONS

            dimensions = {
                "1:1": (768, 768),
                "16:9": (768, 432),
                "9:16": (432, 768)
            }

            width, height = dimensions[ratio]

            try:

                with st.spinner(
                    "✨ BINNYAI is generating your image..."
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

                    result_data = response.json()

                    if "image" not in result_data:
                        raise ValueError(
                            "GPU API did not return an image."
                        )

                    image_bytes = base64.b64decode(
                        result_data["image"],
                        validate=True
                    )

                    generated_image = Image.open(
                        BytesIO(image_bytes)
                    ).convert("RGB")

                    # SAVE TO HISTORY

                    st.session_state.history.insert(
                        0,
                        {
                            "id": uuid.uuid4().hex,
                            "image": generated_image,
                            "prompt": prompt.strip(),
                            "image_bytes": image_bytes
                        }
                    )

                    st.session_state.history = (
                        st.session_state.history[:20]
                    )

                    st.success(
                        "Image generated successfully!"
                    )

            except requests.exceptions.Timeout:

                st.error(
                    "Generation timed out. "
                    "Please check whether Colab GPU is running."
                )

            except requests.exceptions.ConnectionError:

                st.error(
                    "Cannot connect to BINNYAI GPU server. "
                    "Check the Colab runtime and API URL."
                )

            except requests.exceptions.HTTPError as e:

                error_detail = ""

                if e.response is not None:
                    error_detail = e.response.text[:500]

                st.error(
                    f"GPU API error: {e} {error_detail}"
                )

            except Exception as e:

                st.error(
                    f"Generation error: {e}"
                )


    # =====================================
    # LATEST IMAGE PREVIEW
    # =====================================

    if st.session_state.history:

        st.divider()

        st.header("🖼️ Your Latest Image")

        latest = st.session_state.history[0]

        st.image(
            latest["image"],
            use_container_width=True
        )

        st.caption(latest["prompt"])

        st.download_button(
            label="⬇️ Download Image",
            data=latest["image_bytes"],
            file_name="binnyai_image.png",
            mime="image/png",
            use_container_width=True,
            key="download_latest"
        )


        # =================================
        # IMAGE HISTORY
        # =================================

        st.divider()

        st.header("🕘 Last 20 Images")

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
                    label="⬇️ Download This Image",
                    data=item["image_bytes"],
                    file_name=f"binnyai_{item['id']}.png",
                    mime="image/png",
                    key=f"download_{item['id']}"
                )


# =========================================
# FOOTER
# =========================================

st.divider()

st.markdown(
    "<p style='text-align:center;'>"
    "BINNYAI © AI IMAGE STUDIO"
    "</p>",
    unsafe_allow_html=True
)
