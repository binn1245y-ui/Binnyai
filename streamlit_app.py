
import streamlit as st
import torch
import uuid
import os
from pathlib import Path
from PIL import Image
from io import BytesIO
from supabase import create_client
from diffusers import StableDiffusionXLPipeline

st.set_page_config(
    page_title="BINNYAI",
    page_icon="✨",
    layout="wide"
)

MODEL_ID = "stabilityai/stable-diffusion-xl-base-1.0"

st.markdown("""
<style>
.stApp {
    background: #0b0b14;
    color: white;
}
h1, h2, h3 {
    color: #b9a4ff;
}
.stButton button {
    background: #7547e8;
    color: white;
    border-radius: 12px;
    border: none;
}
</style>
""", unsafe_allow_html=True)

st.title("✨ BINNYAI")
st.caption("AI IMAGE STUDIO • Powered by Stable Diffusion XL")
st.divider()

# Supabase configuration
def get_supabase():
    url = st.secrets.get("SUPABASE_URL", "")
    key = st.secrets.get("SUPABASE_ANON_KEY", "")

    if not url or not key:
        st.error("Supabase configuration missing.")
        return None

    return create_client(url, key)

# Session state
if "user" not in st.session_state:
    st.session_state.user = None

if "history" not in st.session_state:
    st.session_state.history = []

# Authentication
if not st.session_state.user:

    login_tab, signup_tab = st.tabs(["Login", "Sign Up"])

    with login_tab:
        email = st.text_input("Email", key="login_email")
        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", use_container_width=True):
            try:
                client = get_supabase()
                if client:
                    result = client.auth.sign_in_with_password({
                        "email": email,
                        "password": password
                    })
                    st.session_state.user = result.user
                    st.success("Login successful!")
                    st.rerun()
            except Exception as e:
                st.error(f"Login error: {e}")

    with signup_tab:
        new_email = st.text_input("Email", key="signup_email")
        new_password = st.text_input(
            "Password",
            type="password",
            key="signup_password"
        )

        if st.button("Create Account", use_container_width=True):
            try:
                if len(new_password) < 8:
                    st.error("Password must be at least 8 characters.")
                else:
                    client = get_supabase()
                    if client:
                        result = client.auth.sign_up({
                            "email": new_email,
                            "password": new_password
                        })
                        if result.session:
                            st.session_state.user = result.user
                            st.success("Account created!")
                            st.rerun()
                        else:
                            st.success(
                                "Signup successful. Check your email "
                                "for confirmation, then login."
                            )
            except Exception as e:
                st.error(f"Signup error: {e}")

else:

    st.success("Welcome to BINNYAI!")

    if st.button("Logout"):
        st.session_state.user = None
        st.rerun()

    @st.cache_resource
    def load_model():
        if not torch.cuda.is_available():
            raise RuntimeError(
                "CUDA GPU आवश्यक छ। SDXL चलाउन GPU hosting चाहिन्छ।"
            )

        model = StableDiffusionXLPipeline.from_pretrained(
            MODEL_ID,
            torch_dtype=torch.float16,
            use_safetensors=True
        )
        model.enable_attention_slicing()
        model.to("cuda")
        return model

    st.subheader("🎨 Create Your Image")

    prompt = st.text_area(
        "Image Prompt",
        placeholder="Describe the image you want..."
    )

    negative = st.text_area(
        "Negative Prompt",
        placeholder="Blurry, low quality, distorted..."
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
            15, 35, 25
        )

    guidance = st.slider(
        "Prompt Guidance",
        1.0, 12.0, 7.5, 0.5
    )

    if st.button("✨ Generate Image", use_container_width=True):

        if not prompt.strip():
            st.warning("Please enter an image prompt.")
        else:
            try:
                with st.spinner("Loading SDXL and generating image..."):

                    pipe = load_model()

                    dimensions = {
                        "1:1": (1024, 1024),
                        "16:9": (1024, 576),
                        "9:16": (576, 1024)
                    }

                    width, height = dimensions[ratio]

                    with torch.inference_mode():
                        result = pipe(
                            prompt=prompt,
                            negative_prompt=negative or None,
                            width=width,
                            height=height,
                            num_inference_steps=steps,
                            guidance_scale=guidance
                        ).images[0]

                    st.session_state.history.insert(0, result)
                    st.session_state.history = (
                        st.session_state.history[:20]
                    )

                    st.success("Image generated!")

            except torch.cuda.OutOfMemoryError:
                torch.cuda.empty_cache()
                st.error(
                    "GPU Memory कम भयो। GPU memory बढाउनुपर्छ।"
                )

            except Exception as e:
                st.error(str(e))

    if st.session_state.history:

        st.subheader("🖼️ Your Image")

        latest = st.session_state.history[0]
        st.image(latest, use_container_width=True)

        buffer = BytesIO()
        latest.save(buffer, format="PNG")

        st.download_button(
            "⬇️ Download Image",
            data=buffer.getvalue(),
            file_name="binnyai_image.png",
            mime="image/png",
            use_container_width=True
        )

        st.divider()
        st.subheader("🕘 Last 20 Images")

        for index, image in enumerate(st.session_state.history):
            st.image(
                image,
                caption=f"Image {index + 1}",
                width=250
            )

st.divider()
st.caption("BINNYAI © AI IMAGE STUDIO")
