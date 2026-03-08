import streamlit as st
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage

import os
from dotenv import load_dotenv
load_dotenv()
os.environ["GROQ_API_KEY"]=os.getenv("GROQ_API_KEY")

# Set page title and layout
st.set_page_config(page_title="Chat with OpenAI", layout="wide")
st.title("Chat with OpenAI LLM")

# Initialize OpenAI LLM
llm = ChatGroq(model="qwen/qwen3-32b")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if prompt := st.chat_input("Type your message here..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)

    # Convert chat history to LangChain messages
    langchain_messages = []
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            langchain_messages.append(HumanMessage(content=msg["content"]))
        else:
            langchain_messages.append(AIMessage(content=msg["content"]))

    # Get LLM response with full context
    with st.spinner("Thinking..."):
        response = llm.invoke(langchain_messages)
        ai_message = response.content

    # Display AI response
    with st.chat_message("assistant"):
        st.markdown(ai_message)

    # Add AI response to chat history
    st.session_state.messages.append({"role": "assistant", "content": ai_message})
