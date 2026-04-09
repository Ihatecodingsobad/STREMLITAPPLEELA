# -*- coding: utf-8 -*-
"""
Created on Wed Apr  1 05:36:36 2026

@author: Leela
"""

import streamlit as st
import hashlib
import requests
from datetime import datetime, timezone

API_DEFAULT = "https://script.google.com/macros/s/REPLACE_WITH_YOUR_/exec"

COMMIT_DEADLINE_UTC = datetime(2025, 11, 30, 22, 59, 59, tzinfo=timezone.utc)
REVEAL_OPEN_UTC = datetime(2025, 10, 21, 22, 0, 0, tzinfo=timezone.utc)

def sha256(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def now_utc():
    return datetime.now(timezone.utc)

st.title("Beauty Contest Commit & Reveal App")

api = st.text_input("API URL", API_DEFAULT)

st.subheader("Enter your information")

uni_id = st.text_input("NEOMA ID")
number = st.number_input("Choose a number (0–100)", min_value=0, max_value=100)
nonce = st.text_input("Secret nonce", type="password")

col1, col2 = st.columns(2)

# === COMMIT BUTTON ===
with col1:
    if st.button("Commit"):
        current = now_utc()

        if current > COMMIT_DEADLINE_UTC:
            st.error("Commit phase is CLOSED")
        elif not uni_id or not nonce:
            st.warning("Please fill all fields")
        else:
            preimage = f"{uni_id}|{number}|{nonce}"
            commit_hash = sha256(preimage)

            st.success("Commit hash generated")
            st.code(commit_hash)

            payload = {"kind": "commit", "uni_id": uni_id, "commit": commit_hash}

            try:
                r = requests.post(api, json=payload, timeout=10)
                st.info(f"Server response: {r.status_code}")
            except Exception as e:
                st.error(f"Network error: {e}")

# === REVEAL BUTTON ===
with col2:
    if st.button("Reveal"):
        current = now_utc()

        if current < REVEAL_OPEN_UTC:
            st.error("Reveal phase is not open yet")
        elif not uni_id or not nonce:
            st.warning("Please fill all fields")
        else:
            payload = {
                "kind": "reveal",
                "uni_id": uni_id,
                "number": number,
                "nonce": nonce
            }

            try:
                r = requests.post(api, json=payload, timeout=10)
                st.success("Reveal sent")
                st.info(f"Server response: {r.status_code}")
            except Exception as e:
                st.error(f"Network error: {e}")