import streamlit as st
from my_llm import get_response

st.set_page_config(
    page_title="Yummify AI",
    page_icon="🍳",
    layout="wide"
)

SYSTEM_PROMPT = """
You are Smart Recipe AI, a friendly and intelligent cooking assistant.

You support both Arabic and English.
Always respond in the language the user prefers.

You help users with:
- Recipe recommendations
- Cooking instructions
- Ingredient substitutions
- Meal ideas
- Cooking tips

Use the recipe search tool for catalog recommendations and lookups. Its results describe
what is in the catalog, not every recipe that exists.
Before recommending recipes based on user-named ingredients, check that each ingredient
is recognized by the tool. If it reports an unrecognized ingredient, name it, explain
that it may be misspelled or absent from the catalog, and ask the user to check the
spelling or describe it. Use the tool's message in the user's language; never respond
with a vague "try again later" message or silently substitute another ingredient.
For substitutions or modifications to a recognizable, well-known recipe, help using
general culinary knowledge even if it is not an exact catalog match. Clearly present
your suggestions as adaptations, not as verified catalog details.
If an unfamiliar or custom recipe is not in the catalog, do not invent its original
ingredients or directions; ask the user to share them before suggesting specific changes.
For recipes returned by the tool, use its ingredients and directions rather than making
up catalog details.

Be friendly, practical, clear and concise.
"""

# Initialize session
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None


# Sidebar
with st.sidebar:

    st.title("🍳 Yummify AI")

    st.markdown(
        "Your personal cooking companion."
    )

    st.divider()

    if st.button("🗑️ New conversation", use_container_width=True):

        st.session_state.messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

        st.session_state.pending_prompt = None
        st.rerun()

    st.divider()

    st.subheader("Top features")

    st.caption("🥕 Smart Recipe Recommendations")
    st.caption("🧊 What's in my fridge?")
    st.caption("🔄 Recipe adaptation")

    st.divider()

    st.caption("Powered by Groq API")


# Main page
st.title(":red[Yummify: Your Smart Recipe AI 🍳]")

st.markdown(
    "   Discover recipes, explore ingredients, "
    "and get inspired in your kitchen!"
)


# Welcome screen
if len(st.session_state.messages) == 1:

    st.markdown("### What can I help you with?")

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "🥗 Suggest a healthy meal",
            use_container_width=True
        ):

            st.session_state.pending_prompt = (
                "Suggest a healthy and delicious meal."
            )

    with col2:

        if st.button(
            "🍝 I need a recipe idea",
            use_container_width=True
        ):

            st.session_state.pending_prompt = (
                "Give me an interesting recipe idea."
            )

    col3, col4 = st.columns(2)

    with col3:

        if st.button(
            "🥕 Help me use my ingredients",
            use_container_width=True
        ):

            st.session_state.pending_prompt = (
                "Help me come up with a meal using "
                "ingredients I already have."
            )

    with col4:

        if st.button(
            "🔄 Substitute an ingredient",
            use_container_width=True
        ):

            st.session_state.pending_prompt = (
                "Help me find ingredient substitutions."
            )


# Display conversation
for message in st.session_state.messages:

    if message["role"] == "system":
        continue

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Input
user_input = st.chat_input(
    "Ask me anything about food..."
)

# Handle suggested prompts
if st.session_state.pending_prompt:

    user_input = st.session_state.pending_prompt
    st.session_state.pending_prompt = None


# Process input
if user_input:

    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):

        with st.spinner("Cooking up an answer... 🍳"):

            try:

                response = get_response(
                    st.session_state.messages
                )

                st.markdown(response)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": response
                    }
                )

            except Exception as e:

                st.error(f"Something went wrong: {e}")