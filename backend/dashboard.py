import streamlit as st
import requests

BASE_URL = "https://voiceaction-ai.onrender.com"

st.set_page_config(
    page_title="VoiceAction AI",
    page_icon="🎙️",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at 10% 10%, rgba(99,102,241,0.13), transparent 30%),
        radial-gradient(circle at 90% 80%, rgba(14,165,233,0.12), transparent 30%);
}

.main-title {
    font-size: 42px;
    font-weight: 800;
    background: linear-gradient(90deg, #6366f1, #06b6d4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.subtitle {
    font-size: 16px;
    opacity: 0.75;
}

div[data-testid="stMetric"] {
    background: rgba(120,120,120,0.08);
    padding: 18px;
    border-radius: 14px;
    border: 1px solid rgba(128,128,128,0.18);
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 14px;
}

.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    transition: 0.2s ease;
}

.stButton > button:hover {
    border-color: #6366f1;
    color: #6366f1;
}

section[data-testid="stSidebar"] {
    border-right: 1px solid rgba(128,128,128,0.2);
}
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.markdown(
    '<div class="main-title">🎙️ VoiceAction AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Smart Team Workflow & Policy Compliance System</div>',
    unsafe_allow_html=True
)

st.divider()


# ---------------- SESSION STATE ----------------

if "token" not in st.session_state:
    st.session_state.token = None

if "user" not in st.session_state:
    st.session_state.user = None


# ---------------- LOGIN / REGISTRATION ----------------

if not st.session_state.token:

    login_tab, register_tab = st.tabs([
        "🔐 Login",
        "📝 Create Account"
    ])

    # LOGIN

    with login_tab:

        st.subheader("Login to Your Account")

        with st.container(border=True):

            email = st.text_input(
                "Email Address",
                placeholder="Enter your email",
                key="login_email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
                key="login_password"
            )

            if st.button("🚀 Login", use_container_width=True):

                if not email.strip() or not password:

                    st.warning("Please enter email and password.")

                else:

                    try:

                        response = requests.post(
                            f"{BASE_URL}/login",
                            data={
                                "username": email.strip(),
                                "password": password
                            },
                            timeout=30
                        )

                        if response.status_code == 200:

                            token = response.json()["access_token"]

                            profile_response = requests.get(
                                f"{BASE_URL}/profile",
                                headers={
                                    "Authorization": f"Bearer {token}"
                                },
                                timeout=30
                            )

                            if profile_response.status_code == 200:

                                st.session_state.token = token
                                st.session_state.user = profile_response.json()

                                st.success("Login successful!")
                                st.rerun()

                            else:

                                st.error("Could not load user profile.")

                        else:

                            try:
                                message = response.json().get(
                                    "detail",
                                    "Invalid email or password."
                                )
                            except ValueError:
                                message = "Invalid email or password."

                            st.error(message)

                    except requests.RequestException as e:

                        st.error(f"Backend connection error: {e}")


    # REGISTRATION

    with register_tab:

        st.subheader("Create a New Account")

        with st.container(border=True):

            reg_name = st.text_input(
                "Full Name",
                placeholder="Enter your name",
                key="reg_name"
            )

            reg_email = st.text_input(
                "Email Address",
                placeholder="Enter your email",
                key="reg_email"
            )

            reg_password = st.text_input(
                "Password",
                type="password",
                placeholder="Create a password",
                key="reg_password"
            )

            reg_role = st.selectbox(
                "Register As",
                ["Staff", "Manager"],
                key="reg_role"
            )

            invite_code = ""

            if reg_role == "Manager":

                invite_code = st.text_input(
                    "Manager Invite Code",
                    type="password",
                    key="manager_invite_code"
                )

                st.caption(
                    "Manager registration requires the private invite code."
                )

            if st.button("📝 Register", use_container_width=True):

                if not reg_name.strip() or not reg_email.strip() or not reg_password:

                    st.warning("Please fill in all required fields.")

                elif len(reg_password) < 6:

                    st.warning("Password must be at least 6 characters long.")

                elif reg_role == "Manager" and not invite_code:

                    st.warning("Please enter the Manager Invite Code.")

                else:

                    payload = {
                        "name": reg_name.strip(),
                        "email": reg_email.strip(),
                        "password": reg_password,
                        "role": reg_role.lower()
                    }

                    if reg_role == "Manager":
                        payload["manager_invite_code"] = invite_code

                    try:

                        response = requests.post(
                            f"{BASE_URL}/register",
                            json=payload,
                            timeout=30
                        )

                        if response.status_code in (200, 201):

                            st.success(
                                "Registration successful! Please switch to Login."
                            )

                        else:

                            try:
                                message = response.json().get(
                                    "detail",
                                    response.text
                                )
                            except ValueError:
                                message = response.text

                            st.error(f"Registration failed: {message}")

                    except requests.RequestException as e:

                        st.error(f"Backend connection error: {e}")

    st.stop()


# ---------------- AUTHENTICATION ----------------

headers = {
    "Authorization": f"Bearer {st.session_state.token}"
}

try:

    profile_response = requests.get(
        f"{BASE_URL}/profile",
        headers=headers,
        timeout=30
    )

    if profile_response.status_code != 200:

        st.error("Session expired. Please login again.")

        if st.button("Login Again"):

            st.session_state.token = None
            st.session_state.user = None

            st.rerun()

        st.stop()

    user = profile_response.json()
    st.session_state.user = user

except requests.RequestException as e:

    st.error(f"Backend connection error: {e}")
    st.stop()


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("## 🎙️ VoiceAction AI")

    st.divider()

    st.success(f"Welcome, {user['name']}!")

    st.write(f"📧 {user['email']}")
    st.write(f"👤 Role: **{user['role'].title()}**")

    st.divider()

    st.markdown("### 🟢 System Status")

    st.write("Backend Connected")
    st.write("AI Assistant Ready")

    st.divider()

    if st.button("🚪 Logout", use_container_width=True):

        st.session_state.token = None
        st.session_state.user = None

        st.rerun()


# ---------------- USER DATA ----------------

users = []
user_map = {}

if user["role"].lower() == "manager":

    try:

        users_response = requests.get(
            f"{BASE_URL}/users",
            headers=headers,
            timeout=30
        )

        if users_response.status_code == 200:

            users = users_response.json()

            user_map = {
                u["id"]: u["name"]
                for u in users
            }

    except requests.RequestException:

        st.warning("Could not load team members.")


# ---------------- DASHBOARD ----------------

st.subheader(f"👋 Welcome {user['name']}")

st.caption(
    "Manage your workflows, team activities and company policies."
)

tab1, tab2, tab3, tab4 = st.tabs([
    "📋 Workflows",
    "👥 Team Members",
    "🤖 AI Policy Chat",
    "🎙️ Voice Assistant"
])


# ==================================================
# TAB 1: WORKFLOWS
# ==================================================

with tab1:

    st.subheader("📌 Workflow Management")

    if user["role"].lower() == "manager":

        with st.expander("➕ Create New Workflow", expanded=False):

            title = st.text_input(
                "Workflow Title",
                key="workflow_title"
            )

            description = st.text_area(
                "Workflow Description",
                key="workflow_description"
            )

            if users:

                staff_users = [
                    u for u in users
                    if u["role"].lower() == "staff"
                ]

                if staff_users:

                    selected_user = st.selectbox(
                        "Assign Workflow To",
                        staff_users,
                        format_func=lambda u: (
                            f"{u['name']} ({u['email']})"
                        )
                    )

                    if st.button("Create Workflow", use_container_width=True):

                        if not title.strip() or not description.strip():

                            st.warning("Please enter title and description.")

                        else:

                            try:

                                response = requests.post(
                                    f"{BASE_URL}/workflows",
                                    params={
                                        "title": title,
                                        "description": description,
                                        "assigned_to": selected_user["id"]
                                    },
                                    headers=headers,
                                    timeout=30
                                )

                                if response.status_code == 200:

                                    st.success("Workflow created successfully!")
                                    st.rerun()

                                else:

                                    st.error(response.text)

                            except requests.RequestException as e:

                                st.error(str(e))

                else:

                    st.info("No staff members available.")

            else:

                st.info("No team members available.")

    else:

        st.info("You can view and complete workflows assigned to you.")

    st.divider()

    st.subheader("📌 All Workflows")

    if st.button("🔄 Refresh Workflows"):
        st.rerun()

    try:

        response = requests.get(
            f"{BASE_URL}/workflows",
            headers=headers,
            timeout=30
        )

        if response.status_code == 200:

            workflows = response.json()

            if workflows:

                total = len(workflows)

                completed = sum(
                    1 for w in workflows
                    if w["status"].lower() == "completed"
                )

                pending = total - completed

                col1, col2, col3 = st.columns(3)

                col1.metric("Total Workflows", total)
                col2.metric("Pending", pending)
                col3.metric("Completed", completed)

                st.divider()

                for workflow in workflows:

                    with st.container(border=True):

                        st.markdown(
                            f"### 📋 {workflow['title']}"
                        )

                        st.write(workflow["description"])

                        status = workflow["status"].lower()

                        if status == "completed":
                            st.success("Status: Completed")
                        else:
                            st.warning("Status: Pending")

                        assigned_name = user_map.get(
                            workflow["assigned_to"],
                            str(workflow["assigned_to"])
                        )

                        st.write(
                            f"👤 Assigned To: {assigned_name}"
                        )

                        if status != "completed":

                            if st.button(
                                "✅ Mark Completed",
                                key=f"complete_{workflow['id']}"
                            ):

                                try:

                                    result = requests.put(
                                        f"{BASE_URL}/workflows/{workflow['id']}/complete",
                                        headers=headers,
                                        timeout=30
                                    )

                                    if result.status_code == 200:

                                        st.success("Workflow Completed!")
                                        st.rerun()

                                    else:

                                        st.error(
                                            f"Error {result.status_code}: {result.text}"
                                        )

                                except requests.RequestException as e:

                                    st.error(str(e))

            else:

                st.info("No workflows found.")

        else:

            st.error(response.text)

    except requests.RequestException as e:

        st.error(f"Could not load workflows: {e}")


# ==================================================
# TAB 2: TEAM MEMBERS
# ==================================================

with tab2:

    st.subheader("👥 Team Members")

    if user["role"].lower() == "manager":

        if users:

            st.metric("Total Team Members", len(users))

            for member in users:

                with st.container(border=True):

                    st.markdown(f"### 👤 {member['name']}")

                    st.write(f"📧 {member['email']}")
                    st.write(f"🆔 User ID: {member['id']}")

                    if member["role"].lower() == "manager":

                        st.info("Role: Manager")

                    else:

                        st.success("Role: Staff")

        else:

            st.info("No team members found.")

    else:

        st.info("Only managers can view all team members.")


# ==================================================
# TAB 3: AI POLICY CHAT
# ==================================================

with tab3:

    st.subheader("🤖 AI Company Policy Assistant")

    st.write("Ask questions about company policies.")

    question = st.text_area(
        "Your Question",
        placeholder="Example: What are the company working hours?",
        key="policy_question"
    )

    if st.button("✨ Ask AI", use_container_width=True):

        if not question.strip():

            st.warning("Please enter your question.")

        else:

            with st.spinner("AI is thinking..."):

                try:

                    response = requests.post(
                        f"{BASE_URL}/api/policy/ask",
                        json={
                            "question": question
                        },
                        headers=headers,
                        timeout=120
                    )

                    if response.status_code == 200:

                        answer = response.json()["answer"]

                        st.success("AI Response")
                        st.write(answer)

                    else:

                        st.error(response.text)

                except requests.RequestException as e:

                    st.error(str(e))


# ==================================================
# TAB 4: VOICE ASSISTANT
# ==================================================

with tab4:

    st.subheader("🎙️ Voice Policy Assistant")

    st.write(
        "Record your company policy question using your microphone."
    )

    st.info(
        "Click the record button, speak your question, and stop recording."
    )

    audio_file = st.audio_input(
        "🎤 Record your question",
        key="voice_recording"
    )

    if audio_file is not None:

        st.audio(audio_file)

        if st.button(
            "🤖 Ask AI",
            use_container_width=True,
            key="ask_voice_ai"
        ):

            with st.spinner("Processing your voice..."):

                try:

                    response = requests.post(
                        f"{BASE_URL}/api/policy/voice",
                        files={
                            "audio": (
                                "voice.wav",
                                audio_file.getvalue(),
                                "audio/wav"
                            )
                        },
                        headers=headers,
                        timeout=120
                    )

                    if response.status_code == 200:

                        data = response.json()

                        st.success("Voice recognized successfully!")

                        st.markdown("### 🗣️ Your Question")
                        st.write(data["voice_question"])

                        st.markdown("### 🤖 AI Answer")
                        st.write(data["answer"])

                    else:

                        try:
                            error_message = response.json().get(
                                "detail",
                                response.text
                            )
                        except ValueError:
                            error_message = response.text

                        st.error(
                            f"Voice Assistant Error: {error_message}"
                        )

                except requests.RequestException as e:

                    st.error(f"Backend connection error: {e}")


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "© 2026 VoiceAction AI | Smart Team Workflow & Policy Compliance System"
)