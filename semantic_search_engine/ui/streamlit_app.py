import streamlit as st
import requests

st.title("Semantic Search Engine")

# store history
if "history" not in st.session_state:
    st.session_state.history = []

query = st.text_input("Enter your query")

if st.button("Search"):
    if query:
        try:
            response = requests.post(
                "http://127.0.0.1:8000/api/search/",   # ✅ FIXED URL
                json={"query": query}
            )

            if response.status_code == 200:
                result = response.json()

                st.session_state.history.append({
                    "query": query,
                    "result": result
                })

            else:
                st.error(f"Error: {response.status_code}")
                st.text(response.text)

        except Exception as e:
            st.error(f"Connection error: {e}")
    else:
        st.warning("Please enter a query")

# display history
st.subheader("Search History")

for item in st.session_state.history:
    st.write("🔍 Query:", item["query"])
    st.write("📄 Result:", item["result"])
    st.write("---")