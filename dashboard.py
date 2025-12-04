import streamlit as st
import os
import sys
import json
from ai_research_swarm.utils.persistence import ContentDatabase
from ai_research_swarm.main import run_discovery

# Set page config
st.set_page_config(page_title="Swarm 2.0 Dashboard", layout="wide")

st.title("🕵️‍♂️ AI Research Swarm Dashboard")

# Sidebar
st.sidebar.header("Controls")
if st.sidebar.button("🚀 Run Discovery"):
    with st.spinner("Scouts are looking for new content..."):
        # Redirect stdout to capture logs
        # (Optional, simplified for now)
        new_items = run_discovery()
        st.sidebar.success(f"Discovery Complete! Found {len(new_items)} new items.")

# Main Content
db = ContentDatabase()
tab1, tab2, tab3 = st.tabs(["🆕 New Candidates", "✅ Confirmed Queue", "📜 History"])

with tab1:
    st.header("New Candidates")
    new_items = db.get_items(status="NEW")
    
    if not new_items:
        st.info("No new candidates. Click 'Run Discovery' to find more.")
    
    for item in new_items:
        with st.expander(f"{item.get('score', 0)} | {item.get('title')}", expanded=True):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"**Source:** [{item.get('source')}]({item.get('url')})")
                st.markdown(f"[Preview Original]({item.get('url')})")
                st.write(item.get('description'))
                st.caption(f"Reason: {item.get('selection_reason')}")
            with col2:
                if st.button("Confirm", key=f"confirm_{item.get('url')}"):
                    db.update_status(item.get('title'), "CONFIRMED")
                    st.rerun()
                if st.button("Reject", key=f"reject_{item.get('url')}"):
                    db.update_status(item.get('title'), "REJECTED")
                    st.rerun()

with tab2:
    st.header("Confirmed Queue")
    confirmed_items = db.get_items(status="CONFIRMED")
    
    if not confirmed_items:
        st.info("No confirmed items waiting for publication.")
        
    for item in confirmed_items:
        with st.container():
            st.subheader(item.get('title'))
            st.write(item.get('description'))
            st.markdown(f"**Status:** Ready for Processing")
            st.divider()

with tab3:
    st.header("History")
    history_items = db.get_items(status="PUBLISHED") + db.get_items(status="REJECTED")
    
    for item in history_items:
        st.text(f"[{item.get('status')}] {item.get('title')}")
