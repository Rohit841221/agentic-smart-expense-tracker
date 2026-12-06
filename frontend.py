# import streamlit as st
# import requests
# import pandas as pd
# from datetime import date
# from google import genai
# from google.genai import types
# API_URL = "https://onrender.com"

# import os
# API_URL = st.secrets.get("API_URL", os.getenv("API_URL", "http://127.0.0.1:8000"))

# st.set_page_config(page_title="Smart Expense Tracker", page_icon="💰", layout="wide")
# st.title("💰 Smart Expense Tracker (Multimodal AI + FastAPI + MySQL)")

# # ==========================================
# # 1. SIDEBAR: MANUAL EXPENSE ENTRY
# # ==========================================
# with st.sidebar:
#     st.header("➕ Add New Expense")
#     title = st.text_input("Title / Description", placeholder="e.g., Zomato Biryani")
#     amount = st.number_input("Amount (₹)", min_value=1.0, step=10.0)
#     category = st.selectbox("Category", ["Food & Dining", "Travel & Transport", "Bills & Subscriptions", "Education", "Shopping & Others"])
#     exp_date = st.date_input("Date", value=date.today())

#     if st.button("💾 Save to MySQL", type="primary", use_container_width=True):
#         if title.strip():
#             res = requests.post(f"{API_URL}/expenses/", json={
#                 "title": title,
#                 "amount": amount,
#                 "category": category,
#                 "expense_date": str(exp_date)
#             })
#             if res.status_code == 200:
#                 st.success("✅ Saved permanently in MySQL!")
#                 st.rerun()
#             else:
#                 st.error("Failed to save")

# # ==========================================
# # 2. MAIN AREA: LIVE MYSQL DASHBOARD
# # ==========================================
# try:
#     response = requests.get(f"{API_URL}/expenses/")
#     expenses_list = response.json() if response.status_code == 200 else []
#     if expenses_list:
#         df = pd.DataFrame(expenses_list)
#         df["amount"] = df["amount"].astype(float)

#         c1, c2, c3 = st.columns(3)
#         c1.metric("💵 Total Spent", f"₹ {df['amount'].sum():,.2f}")
#         c2.metric("🧾 Transactions", len(df))
#         c3.metric("🏆 Top Category", df.groupby("category")["amount"].sum().idxmax())

#         col1, col2 = st.columns([1, 1.4], gap="large")
#         with col1:
#             st.subheader("📊 Spending by Category (₹)")
#             st.bar_chart(df.groupby("category")["amount"].sum())
#         with col2:
#             st.subheader("🗄️ MySQL Database Records")
#             st.dataframe(df, use_container_width=True, hide_index=True)
#     else:
#         st.info("👈 Add an expense from the sidebar or scan a UPI Payment Screenshot below!")
# except Exception:
#     expenses_list = []
#     st.error("⚠️ FastAPI Backend is not running. Start `uvicorn backend:app --port 8000` in another terminal.")

# # ==========================================
# # 3. AGENTIC TOOL FUNCTION FOR GEMINI
# # ==========================================
# def add_expense_to_mysql(title: str, amount: float, category: str) -> str:
#     """Saves a new expense record permanently into the MySQL database via FastAPI.
#     Args:
#         title: Payee name or item description (e.g., 'Paid to Zomato', 'Maggi').
#         amount: Paid amount in INR (e.g., 150.0).
#         category: Must be one of ['Food & Dining', 'Travel & Transport', 'Bills & Subscriptions', 'Education', 'Shopping & Others'].
#     """
#     res = requests.post(f"{API_URL}/expenses/", json={
#         "title": title,
#         "amount": amount,
#         "category": category,
#         "expense_date": str(date.today())
#     })
#     if res.status_code == 200:
#         return f"Saved '{title}' ₹{amount} under '{category}' to MySQL permanently."
#     return f"Failed to save: {res.text}"

# # ==========================================
# # 4. MULTIMODAL AI ASSISTANT (CLEAN CARDS)
# # ==========================================
# st.divider()
# st.subheader("🤖 Multimodal AI Expense Assistant")
# gemini_key = st.text_input("🔑 Enter Google Gemini API Key", type="password")

# col_photo, col_voice = st.columns(2, gap="medium")

# # CARD 1: PHOTO RECEIPT / UPI PAYMENT SCANNER
# with col_photo:
#     with st.container(border=True):
#         st.markdown("#### 📸 Photo Receipt / UPI Payment Scanner")
#         uploaded_bill = st.file_uploader("Upload Bill / Payment Photo", type=["jpg", "jpeg", "png"], label_visibility="collapsed")
#         if uploaded_bill is not None:
#             st.image(uploaded_bill, width=180)
#             if st.button("🔍 Scan Payment & Save to MySQL", type="primary", use_container_width=True):
#                 if not gemini_key:
#                     st.warning("⚠️ Enter your Gemini API Key above first.")
#                 else:
#                     with st.spinner("🧠 Scanning payment screenshot..."):
#                         try:
#                             client = genai.Client(api_key=gemini_key)
#                             vision_prompt = """
#                             You are an expert Indian UPI Payment & Receipt Analyzer (Google Pay, PhonePe, Paytm, Amazon Pay, or shop bills).
#                             Carefully inspect this image:
#                             1. Extract the payee/merchant name or item description as `title` (e.g., 'Paid to Zomato', 'Paid to Rahul Kumar', 'Jio Recharge').
#                             2. Extract ONLY the actual paid amount in INR (₹) as `amount` (ignore UPI Ref No, phone numbers, or dates).
#                             3. Choose the best matching `category` from ['Food & Dining', 'Travel & Transport', 'Bills & Subscriptions', 'Education', 'Shopping & Others'].
#                             4. Immediately call the `add_expense_to_mysql` tool to save this payment permanently into the database.
#                             """
#                             res = client.models.generate_content(
#                                 model="gemini-3.5-flash-lite",
#                                 contents=[
#                                     types.Part.from_bytes(data=uploaded_bill.getvalue(), mime_type=uploaded_bill.type or "image/jpeg"),
#                                     vision_prompt
#                                 ],
#                                 config=types.GenerateContentConfig(tools=[add_expense_to_mysql], temperature=0.1)
#                             )
#                             st.success(res.text if res.text else "✅ Payment scanned & saved to MySQL!")
#                             if res.function_calls:
#                                 st.rerun()
#                         except Exception as e:
#                             st.error(f"Vision Error: {e}")

# # CARD 2: VOICE ASSISTANT
# with col_voice:
#     with st.container(border=True):
#         st.markdown("#### 🎙️ Voice Assistant")
#         audio_value = st.audio_input("Speak to add expense or ask a question")
#         if audio_value is not None:
#             if not gemini_key:
#                 st.warning("⚠️ Enter your Gemini API Key above first.")
#             else:
#                 with st.spinner("🎧 Processing voice command..."):
#                     try:
#                         client = genai.Client(api_key=gemini_key)
#                         voice_prompt = f"""
#                         Listen to the user (English/Hindi/Hinglish).
#                         - If adding an expense, call `add_expense_to_mysql` immediately.
#                         - If asking a question, answer from these MySQL records (in INR): {expenses_list}
#                         """
#                         res = client.models.generate_content(
#                             model="gemini-3.5-flash-lite",
#                             contents=[types.Part.from_bytes(data=audio_value.read(), mime_type="audio/wav"), voice_prompt],
#                             config=types.GenerateContentConfig(tools=[add_expense_to_mysql], temperature=0.2)
#                         )
#                         st.success(res.text if res.text else "✅ Voice expense saved to MySQL!")
#                         if res.function_calls:
#                             st.rerun()
#                     except Exception as e:
#                         st.error(f"Voice Error: {e}")

# # 💬 TEXT CHAT SECTION
# if "messages" not in st.session_state:
#     st.session_state.messages = []

# for msg in st.session_state.messages:
#     st.chat_message(msg["role"]).markdown(msg["content"])

# if prompt := st.chat_input("Or type here: 'Add 60 rs for Maggi' / 'Total spending?'"):
#     if not gemini_key:
#         st.warning("⚠️ Enter your Gemini API Key above first.")
#     else:
#         st.session_state.messages.append({"role": "user", "content": prompt})
#         st.chat_message("user").markdown(prompt)
#         try:
#             client = genai.Client(api_key=gemini_key)
#             system_prompt = f"""
#             You are an Agentic AI Expense Assistant connected to a MySQL database.
#             - To log a new expense, call `add_expense_to_mysql` immediately.
#             - To answer spending questions, use these MySQL records (in INR): {expenses_list}
#             Message: {prompt}
#             """
#             res = client.models.generate_content(
#                 model="gemini-3.5-flash-lite",
#                 contents=system_prompt,
#                 config=types.GenerateContentConfig(tools=[add_expense_to_mysql], temperature=0.2)
#             )
#             reply_text = res.text if res.text else "✅ Expense saved to MySQL!"
#             st.session_state.messages.append({"role": "assistant", "content": reply_text})
#             st.chat_message("assistant").markdown(reply_text)
#             if res.function_calls:
#                 st.rerun()
#         except Exception as e:
#             st.error(f"AI Error: {e}")
import streamlit as st
import requests
import pandas as pd
from datetime import date
from google import genai
from google.genai import types

# ध्यान दें: नीचे डबल कोट्स के अंदर अपना पूरा Render URL सुनिश्चित करें (agentic-smart-expense-tracker.onrender.com)
API_URL = "https://agentic-smart-expense-tracker.onrender.com"

st.set_page_config(page_title="Smart Expense Tracker", page_icon="💰", layout="wide")
st.title("💰 Smart Expense Tracker (Multimodal AI + FastAPI + MySQL)")

# ==========================================
# 1. SIDEBAR: MANUAL EXPENSE ENTRY
# ==========================================
with st.sidebar:
    st.header("➕ Add New Expense")
    title = st.text_input("Title / Description", placeholder="e.g., Zomato Biryani")
    amount = st.number_input("Amount (₹)", min_value=1.0, step=10.0)
    category = st.selectbox("Category", ["Food & Dining", "Travel & Transport", "Bills & Subscriptions", "Education", "Shopping & Others"])
    exp_date = st.date_input("Date", value=date.today())

    if st.button("💾 Save to MySQL", type="primary", use_container_width=True):
        if title.strip():
            with st.spinner("Saving to cloud database..."):
                res = requests.post(
                    f"{API_URL}/expenses/",
                    json={
                        "title": title,
                        "amount": amount,
                        "category": category,
                        "expense_date": str(exp_date)
                    },
                    timeout=30
                )
                if res.status_code == 200:
                    st.success("✅ Saved permanently in MySQL!")
                    st.rerun()
                else:
                    st.error(f"Failed to save: {res.text}")

# ==========================================
# 2. MAIN AREA: LIVE MYSQL DASHBOARD
# ==========================================
try:
    with st.spinner("Connecting to Render Backend & MySQL..."):
        response = requests.get(f"{API_URL}/expenses/", timeout=30)
    expenses_list = response.json() if response.status_code == 200 else []
    if expenses_list:
        df = pd.DataFrame(expenses_list)
        df["amount"] = df["amount"].astype(float)

        c1, c2, c3 = st.columns(3)
        c1.metric("💵 Total Spent", f"₹ {df['amount'].sum():,.2f}")
        c2.metric("🧾 Transactions", len(df))
        c3.metric("🏆 Top Category", df.groupby("category")["amount"].sum().idxmax())

        col1, col2 = st.columns([1, 1.4], gap="large")
        with col1:
            st.subheader("📊 Spending by Category (₹)")
            st.bar_chart(df.groupby("category")["amount"].sum())
        with col2:
            st.subheader("🗄️ MySQL Database Records")
            st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("👈 Add an expense from the sidebar or scan a UPI Payment Screenshot below!")
except Exception as e:
    expenses_list = []
    st.warning(f"⚠️ Backend is waking up or unreachable. Reload in 15 seconds. ({e})")

# ==========================================
# 3. AGENTIC TOOL FUNCTION FOR GEMINI
# ==========================================
def add_expense_to_mysql(title: str, amount: float, category: str) -> str:
    """Saves a new expense record permanently into the MySQL database via FastAPI.
    Args:
        title: Payee name or item description (e.g., 'Paid to Zomato', 'Maggi').
        amount: Paid amount in INR (e.g., 150.0).
        category: Must be one of ['Food & Dining', 'Travel & Transport', 'Bills & Subscriptions', 'Education', 'Shopping & Others'].
    """
    res = requests.post(
        f"{API_URL}/expenses/",
        json={
            "title": title,
            "amount": amount,
            "category": category,
            "expense_date": str(date.today())
        },
        timeout=30
    )
    if res.status_code == 200:
        return f"Saved '{title}' ₹{amount} under '{category}' to MySQL permanently."
    return f"Failed to save: {res.text}"

# ==========================================
# 4. MULTIMODAL AI ASSISTANT (CLEAN CARDS)
# ==========================================
st.divider()
st.subheader("🤖 Multimodal AI Expense Assistant")
gemini_key = st.text_input("🔑 Enter Google Gemini API Key", type="password")

col_photo, col_voice = st.columns(2, gap="medium")

# CARD 1: PHOTO RECEIPT / UPI PAYMENT SCANNER
with col_photo:
    with st.container(border=True):
        st.markdown("#### 📸 Photo Receipt / UPI Payment Scanner")
        uploaded_bill = st.file_uploader("Upload Bill / Payment Photo", type=["jpg", "jpeg", "png"], label_visibility="collapsed")
        if uploaded_bill is not None:
            st.image(uploaded_bill, width=180)
            if st.button("🔍 Scan Payment & Save to MySQL", type="primary", use_container_width=True):
                if not gemini_key:
                    st.warning("⚠️ Enter your Gemini API Key above first.")
                else:
                    with st.spinner("🧠 Scanning payment screenshot..."):
                        try:
                            client = genai.Client(api_key=gemini_key)
                            vision_prompt = """
                            You are an expert Indian UPI Payment & Receipt Analyzer (Google Pay, PhonePe, Paytm, Amazon Pay, or shop bills).
                            Carefully inspect this image:
                            1. Extract the payee/merchant name or item description as `title` (e.g., 'Paid to Zomato', 'Paid to Rahul Kumar', 'Jio Recharge').
                            2. Extract ONLY the actual paid amount in INR (₹) as `amount` (ignore UPI Ref No, phone numbers, or dates).
                            3. Choose the best matching `category` from ['Food & Dining', 'Travel & Transport', 'Bills & Subscriptions', 'Education', 'Shopping & Others'].
                            4. Immediately call the `add_expense_to_mysql` tool to save this payment permanently into the database.
                            """
                            res = client.models.generate_content(
                                model="gemini-3.5-flash-lite",
                                contents=[
                                    types.Part.from_bytes(data=uploaded_bill.getvalue(), mime_type=uploaded_bill.type or "image/jpeg"),
                                    vision_prompt
                                ],
                                config=types.GenerateContentConfig(tools=[add_expense_to_mysql], temperature=0.1)
                            )
                            st.success(res.text if res.text else "✅ Payment scanned & saved to MySQL!")
                            if res.function_calls:
                                st.rerun()
                        except Exception as e:
                            st.error(f"Vision Error: {e}")

# CARD 2: VOICE ASSISTANT
with col_voice:
    with st.container(border=True):
        st.markdown("#### 🎙️ Voice Assistant")
        audio_value = st.audio_input("Speak to add expense or ask a question")
        if audio_value is not None:
            if not gemini_key:
                st.warning("⚠️ Enter your Gemini API Key above first.")
            else:
                with st.spinner("🎧 Processing voice command..."):
                    try:
                        client = genai.Client(api_key=gemini_key)
                        voice_prompt = f"""
                        Listen to the user (English/Hindi/Hinglish).
                        - If adding an expense, call `add_expense_to_mysql` immediately.
                        - If asking a question, answer from these MySQL records (in INR): {expenses_list}
                        """
                        res = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=[types.Part.from_bytes(data=audio_value.read(), mime_type="audio/wav"), voice_prompt],
                            config=types.GenerateContentConfig(tools=[add_expense_to_mysql], temperature=0.2)
                        )
                        st.success(res.text if res.text else "✅ Voice expense saved to MySQL!")
                        if res.function_calls:
                            st.rerun()
                    except Exception as e:
                        st.error(f"Voice Error: {e}")

# 💬 TEXT CHAT SECTION
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).markdown(msg["content"])

if prompt := st.chat_input("Or type here: 'Add 60 rs for Maggi' / 'Total spending?'"):
    if not gemini_key:
        st.warning("⚠️ Enter your Gemini API Key above first.")
    else:
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.chat_message("user").markdown(prompt)

        try:
            client = genai.Client(api_key=gemini_key)
            system_prompt = f"""
            You are an Agentic AI Expense Assistant connected to a MySQL database.
            - If the user wants to add/log/save a new expense, call `add_expense_to_mysql` immediately.
            - If the user asks a question about their spending, answer using these MySQL records (in INR): {expenses_list}
            User message: {prompt}
            """
            res = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=system_prompt,
                config=types.GenerateContentConfig(tools=[add_expense_to_mysql], temperature=0.2)
            )
            reply_text = res.text if res.text else "✅ Expense saved to MySQL!"
            st.session_state.messages.append({"role": "assistant", "content": reply_text})
            st.chat_message("assistant").markdown(reply_text)
            if res.function_calls:
                st.rerun()
        except Exception as e:
            st.error(f"AI Error: {e}")
