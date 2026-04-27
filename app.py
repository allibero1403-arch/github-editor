import streamlit as st
import requests
import base64

st.title("Webowy edytor GitHub dla Agenta AI")

# --- 1. Dane repo ---
token = st.text_input("GitHub Token (PAT)", type="password")
repo = st.text_input("Repozytorium (np. user/nazwa)")
path = st.text_input("Ścieżka do pliku (np. folder/plik.py)")

if token and repo and path:
    headers = {"Authorization": f"token {token}"}

    # --- 2. Pobierz plik ---
    if st.button("Pobierz plik"):
        url = f"https://api.github.com/repos/{repo}/contents/{path}"
        r = requests.get(url, headers=headers)

        if r.status_code == 200:
            data = r.json()
            content = base64.b64decode(data["content"]).decode()
            st.session_state["sha"] = data["sha"]
            st.session_state["content"] = content
            st.text_area("Zawartość pliku:", content, height=300, key="editor")
        else:
            st.error("Nie udało się pobrać pliku")

    # --- 3. Zapisz zmiany ---
    if "editor" in st.session_state and st.button("Zapisz zmiany"):
        new_content = st.session_state["editor"]
        encoded = base64.b64encode(new_content.encode()).decode()

        payload = {
            "message": "Auto-update from Streamlit app",
            "content": encoded,
            "sha": st.session_state["sha"]
        }

        url = f"https://api.github.com/repos/{repo}/contents/{path}"
        r = requests.put(url, headers=headers, json=payload)

        if r.status_code in [200, 201]:
            st.success("Plik zapisany w GitHub!")
        else:
            st.error("Błąd podczas zapisu")
