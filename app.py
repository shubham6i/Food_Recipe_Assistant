
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
import os
import base64

# Load environment variables
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Background Image
with open("ff.jpg", "rb") as image:
    encoded = base64.b64encode(image.read()).decode()

st.markdown(f"""
<style>
.stApp {{
    background-image: url("data:food/jpg;base64,{encoded}");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}}
</style>
""", unsafe_allow_html=True)

st.markdown(
    "<h1 style='color:yellow; text-align:center;'>AI FOOD RECIPE SUGGESTION SYSTEM </h1>",
    unsafe_allow_html=True
)

# Sidebar
st.sidebar.title("Food Recipe Assistant")
st.sidebar.image("l.jpg", width=100)
st.sidebar.title("Recent Chat History")

# Initialize session state
if "chat" not in st.session_state:
    st.session_state.chat = []

if "History" not in st.session_state:
    st.session_state.History = []

# New Chat
if st.sidebar.button("New Chat", use_container_width=True):

    if st.session_state.chat:
        st.session_state.History.append(
            list(st.session_state.chat)
        )

    st.session_state.chat = []
    st.rerun()


# Clear Chat
if st.sidebar.button("Clear Chat", use_container_width=True):
    st.session_state.chat = []
    st.session_state.History = []
    st.rerun()


# Display saved chat history
for i, past_chat in enumerate(st.session_state.History, start=1):

    if past_chat:
        first_msg = past_chat[0]["content"][:25]

        if st.sidebar.button(
            f"Chat {i}: {first_msg}",
            key=f"History_{i}"
        ):
            st.session_state.chat = list(past_chat)
            st.rerun()


# Display current chat messages
for msg in st.session_state.chat:

    with st.chat_message(msg["role"]):
        st.write(msg["content"])


# User input
user_prompt = st.chat_input("Enter any food item or ingredients...")

if user_prompt:

    # Save user message
    st.session_state.chat.append({
        "role": "user",
        "content": user_prompt
    })

    with st.chat_message("user"):
        st.write(user_prompt)

    # Prepare messages
    messages = [
        {
            "role": "system",
            "content": """
            You are a friendly AI cooking assistant who helps users
            discover delicious recipes.

            Suggest easy and tasty recipes based on the food items
            or ingredients provided by the user.

            For each recipe, provide:
            1. Recipe name
            2. Ingredients with quantities
            3. Simple step-by-step cooking instructions
            4. Preparation and cooking time
            5. Difficulty level
            6. Alternative ingredients and useful cooking tips.

            If users provide multiple ingredients, suggest recipes
            using those ingredients. If they mention a dish name,
            provide its complete recipe.

            Keep your responses friendly, natural, simple, and easy
            to follow, just like a helpful cooking friend.
            """
        }
    ] + st.session_state.chat

    # Get AI response
    try:

        with st.chat_message("assistant"):

            with st.spinner("Finding the best food recipes..."):

                response = client.chat.completions.create(
                    model="openai/gpt-oss-120b",
                    messages=messages,
                    temperature=0.5
                )

                reply = response.choices[0].message.content

                st.write(reply)

        # Save assistant response
        st.session_state.chat.append({
            "role": "assistant",
            "content": reply
        })

    except Exception as e:
        st.error(f"Error: {e}")
