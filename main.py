import streamlit as st
import json
import ollama
from datetime import date, timedelta, datetime

# ================== CẤU HÌNH OLLAMA ==================
ollama.api_base = "http://127.0.0.1:11434"

# ================== SESSION STATE ==================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "messages" not in st.session_state:
    st.session_state.messages = []  # Lịch sử chat tạm thời

# ================== LOGIN FORM ==================
if not st.session_state.logged_in:
    st.title("Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username == "user" and password == "1234":
            st.session_state.logged_in = True
            st.session_state.username = username
            st.success("Logged in successfully!")
            st.success("Press Login again to continue.")
        else:
            st.error(" Invalid credentials")

# ================== MAIN APP ==================
else:
    st.title(" Travel Itinerary Generator")

    tab1, tab2 = st.tabs(["Generate Itinerary", "Chat with Ollama"])

    # --- Sidebar chọn model ---
    MODEL_NAME = st.sidebar.selectbox(
        "Model",
        ["llama3.1:8b",],
        index=0,
    )

    # ================== TAB 1: ITINERARY ==================
    with tab1:
        origin = st.text_input("Origin city")
        destination = st.text_input(" Destination city")
        interests = st.multiselect(" Interests", ["food", "museums", "nature", "nightlife", "shopping"])
        pace = st.radio(" Travel pace", ["relaxed", "normal", "tight"])

        # Chọn ngày
        st.markdown("### Travel Dates")
        c_arr, c_dep = st.columns(2)
        with c_arr:
            arrival_date = st.date_input(
                "🛬 Arrival Date (Ngày đến)",
                value=date.today(),
                min_value=date.today(),
                help="Select the date you arrive at your destination"
            )
        with c_dep:
            departure_date = st.date_input(
                "Departure Date (Ngày đi)",
                value=date.today() + timedelta(days=4),
                min_value=arrival_date + timedelta(days=1) if arrival_date else date.today() + timedelta(days=1),
                help="Select the date you leave your destination"
            )
        
        # Hiển thị thông tin số ngày
        if arrival_date and departure_date:
            num_days = (departure_date - arrival_date).days + 1
            if num_days > 0:
                st.info(f" **Trip Duration:** {num_days} day{'s' if num_days > 1 else ''} ({arrival_date.strftime('%B %d, %Y')} to {departure_date.strftime('%B %d, %Y')})")
            else:
                st.warning("Departure date must be after arrival date!")

        if st.button(" Generate Itinerary"):
            if not origin or not destination:
                st.warning("Vui lòng nhập điểm đi và điểm đến.")
                st.stop()
            if not interests:
                st.warning("Vui lòng chọn ít nhất một sở thích.")
                st.stop()
            
            # Validation ngày tháng
            if departure_date <= arrival_date:
                st.error("Ngày đi phải sau ngày đến! Vui lòng chọn lại.")
                st.stop()
            
            num_days = (departure_date - arrival_date).days + 1
            if num_days > 30:
                st.warning(f"Chuyến đi của bạn kéo dài {num_days} ngày. Lịch trình có thể rất dài.")

            # Tạo prompt gửi cho model
            dates_str = f"{arrival_date.strftime('%Y-%m-%d')} → {departure_date.strftime('%Y-%m-%d')}"
            user_prompt = (
                f"Create a day-by-day travel itinerary from {origin} to {destination} "
                f"starting on {arrival_date.strftime('%d/%m/%Y')} and ending on {departure_date.strftime('%d/%m/%Y')}, "
                f"interested in {', '.join(interests)}, with {pace} pace. "
                "Return ONLY a valid JSON object with keys 'Day 1', 'Day 2', etc., "
                "each containing 'Morning', 'Afternoon', 'Evening'."
            )

            with st.spinner("Ollama is generating your itinerary..."):
                try:
                    response = ollama.chat(model=MODEL_NAME, messages=[{"role": "user", "content": user_prompt}])
                    response_text = response["message"]["content"]
                except Exception as e:
                    st.error(f" Ollama error: {e}")
                    response_text = "{}"

            # Parse JSON output
            start = response_text.find("{")
            end = response_text.rfind("}")
            json_part = response_text[start:end+1] if start != -1 and end != -1 else "{}"

            try:
                itinerary = json.loads(json_part)
            except json.JSONDecodeError:
                st.warning(" Model output wasn't valid JSON. Showing raw text instead.")
                st.text_area("Raw output", response_text, height=200)
                itinerary = {}

            # Hiển thị kết quả
            if itinerary:
                st.subheader(" Day-by-Day Itinerary")
                for day, plan in itinerary.items():
                    st.markdown(f"### {day}")
                    for time, activity in plan.items():
                        st.markdown(f"- **{time.capitalize()}**: {activity}")

            # Lưu lịch sử
            try:
                with open("history.json", "r", encoding="utf-8") as f:
                    history = json.load(f)
            except FileNotFoundError:
                history = []

            history.append({
                "user": st.session_state.username,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "type": "itinerary",
                "input": {
                    "origin": origin,
                    "destination": destination,
                    "dates": dates_str,
                    "interests": interests,
                    "pace": pace
                },
                "response": response_text,
                "itinerary": itinerary
            })

            with open("history.json", "w", encoding="utf-8") as f:
                json.dump(history, f, indent=2, ensure_ascii=False)

            st.success("Itinerary saved!")

        # Lịch sử
        if st.checkbox(" Show itinerary history"):
            try:
                with open("history.json", "r", encoding="utf-8") as f:
                    history = json.load(f)
            except FileNotFoundError:
                history = []

            user_history = [h for h in history if h.get("user") == st.session_state.username and h.get("type") == "itinerary"]
            if not user_history:
                st.info("No itinerary history yet.")
            else:
                for chat in reversed(user_history):
                    timestamp = chat.get("timestamp", "Unknown time")
                    origin = chat.get("input", {}).get("origin", "Unknown")
                    destination = chat.get("input", {}).get("destination", "Unknown")
                    with st.expander(f"🕓 {timestamp} — {origin} → {destination}"):
                        st.json(chat.get("itinerary", {}))

    # ================== TAB 2: CHAT ==================
    with tab2:
        st.subheader("Chat with Ollama")

        if st.button(" Clear Chat"):
            st.session_state.messages = []
            st.success("Chat cleared!")
            st.rerun()

        # Hiển thị lịch sử hiện tại
        if st.session_state.messages:
            for msg in st.session_state.messages:
                if msg["role"] == "user":
                    st.markdown(f"**You:** {msg['content']}")
                else:
                    st.markdown(f"** Ollama:** {msg['content']}")
                st.markdown("---")
        else:
            st.info("Start chatting below!")

        # Form chat
        with st.form("chat_form", clear_on_submit=True):
            user_input = st.text_input("Say something to Ollama...", key="chat_input")
            send = st.form_submit_button("Send")

        if send and user_input:
            st.session_state.messages.append({"role": "user", "content": user_input})

            with st.spinner(" Ollama is thinking..."):
                try:
                    ollama_messages = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]
                    response = ollama.chat(model=MODEL_NAME, messages=ollama_messages)
                    reply = response["message"]["content"]
                except Exception as e:
                    reply = f"Ollama error: {e}"

            st.session_state.messages.append({"role": "assistant", "content": reply})

            # Ghi vào file
            try:
                with open("history.json", "r", encoding="utf-8") as f:
                    history = json.load(f)
            except FileNotFoundError:
                history = []

            history.append({
                "user": st.session_state.username,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "type": "chat",
                "message": user_input,
                "response": reply
            })

            with open("history.json", "w", encoding="utf-8") as f:
                json.dump(history, f, indent=2, ensure_ascii=False)

            st.rerun()

        # Xem lịch sử chat
        if st.checkbox("Show chat history"):
            try:
                with open("history.json", "r", encoding="utf-8") as f:
                    history = json.load(f)
            except FileNotFoundError:
                history = []

            user_chat_history = [h for h in history if h.get("user") == st.session_state.username and h.get("type") == "chat"]
            if not user_chat_history:
                st.info("No chat history yet.")
            else:
                for chat in reversed(user_chat_history):
                    timestamp = chat.get("timestamp", "Unknown time")
                    with st.expander(f"{timestamp}"):
                        st.markdown(f"**You:** {chat.get('message', '')}")
                        st.markdown(f"**Ollama:** {chat.get('response', '')}")
