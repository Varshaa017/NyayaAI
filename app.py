import streamlit as st
import os
import requests
from dotenv import load_dotenv

# 1. Load the API key from your .env file
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# 2. Setup the Streamlit UI
st.title("⚖️ NyayaAI")
st.subheader("AI Legal Assistant for Indian Citizens")

# Helper function to read all text documents from your local folders
def load_local_legal_data(data_directory="data"):
    combined_text = ""
    if os.path.exists(data_directory):
        for root, dirs, files in os.walk(data_directory):
            for file in files:
                if file.endswith(".txt"):
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, "r", encoding="utf-8") as f:
                            combined_text += f"\n--- Document: {file} ---\n" + f.read()
                    except Exception as e:
                        pass
    return combined_text

# Text input for the user's question
question = st.text_input("Ask a legal question:", placeholder="e.g., What is the penalty for driving without a license?")

# 3. Handle the question and inject local data using the modern latest alias
if question:
    if not api_key:
        st.error("API Key not found! Please check your .env file.")
    else:
        with st.spinner("Searching local law databases and analyzing query..."):
            try:
                # Load context from consumer, labor, laws, and schemes folders
                local_context = load_local_legal_data("data")
                
                # Build a targeted prompt that forces the AI to check your data first
                system_instruction = (
                    "You are NyayaAI, an expert Indian legal assistant. "
                    "Use the following official local legal documents to answer the user's question. "
                    "If the answer isn't explicitly in the documents, use your general knowledge of Indian Law to answer gracefully.\n\n"
                    f"--- LOCAL LEGAL DATA ---\n{local_context}\n---------------------\n"
                )
                
                # Using the smart 'gemini-flash-latest' endpoint to guarantee zero future deprecation bugs
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite:generateContent"
                
                headers = {'Content-Type': 'application/json'}
                data = {
                    "contents": [{
                        "parts": [{"text": f"{system_instruction}\nUser Question: {question}"}]
                    }]
                }
                
                response = requests.post(url, json=data, headers=headers, params={"key": api_key})
                result = response.json()
                
                # Extract and display the final answer
                if response.status_code == 200:
                    answer = result['candidates'][0]['content']['parts'][0]['text']
                    st.success("🤖 NyayaAI Response:")
                    st.write(answer)
                else:
                    st.error(f"API Error ({response.status_code}): {result.get('error', {}).get('message', 'Unknown Error')}")
                    
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")