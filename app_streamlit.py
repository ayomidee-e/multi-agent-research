import streamlit as st
import requests
import time
from datetime import datetime

st.set_page_config(page_title="Multi-Agent Research", layout="wide")

st.title("Multi-Agent Research Assistant")
st.markdown("**Planner** → **Searcher** → **Critic** → **Writer**")

col1, col2 = st.columns([2, 1])

with col1:
    topic = st.text_input(
        "What do you want researched?",
        placeholder="e.g., Recent advances in quantum computing",
        key="topic_input"
    )

with col2:
    search_btn = st.button("Start Research", key="search", use_container_width=True)

if search_btn and topic:
    api_url = "http://localhost:8000"
    
    try:
        response = requests.post(f"{api_url}/research", json={"topic": topic})
        
        if response.status_code == 200:
            job_data = response.json()
            job_id = job_data["job_id"]
            
            st.success(f"Research started (Job ID: {job_id})")
            
            status_placeholder = st.empty()
            progress_placeholder = st.empty()
            results_placeholder = st.empty()
            
            agents_order = ["planner", "searcher", "critic", "writer"]
            completed_agents = set()
            
            while True:
                job_response = requests.get(f"{api_url}/research/{job_id}")
                job_info = job_response.json()
                current_status = job_info["status"]
                
                with status_placeholder.container():
                    st.markdown(f"**Status:** {current_status}")
                
                completed = sum(1 for agent in agents_order if job_info.get(agent))
                with progress_placeholder.container():
                    st.progress(completed / 4, text=f"{completed}/4 agents complete")
                
                with results_placeholder.container():
                    if current_status == "complete":
                        st.success("Research complete!")
                        
                        tabs = st.tabs(["Planner", "Searcher", "Critic", "Writer", "Final Report"])
                        
                        for idx, agent in enumerate(agents_order):
                            with tabs[idx]:
                                if job_info.get(agent):
                                    st.markdown(job_info[agent])
                                else:
                                    st.info("Waiting...")
                        
                        with tabs[4]:
                            if job_info.get("final_report"):
                                st.markdown(job_info["final_report"])
                                
                                st.download_button(
                                    label="Download Report",
                                    data=job_info["final_report"],
                                    file_name=f"research_{topic[:20].replace(' ', '_')}.md",
                                    mime="text/markdown"
                                )
                        break
                    
                    elif current_status == "failed":
                        st.error(f"Research failed: {job_info.get('error', 'Unknown error')}")
                        break
                    
                    else:
                        tabs = st.tabs(["Planner", "Searcher", "Critic", "Writer"])
                        
                        for idx, agent in enumerate(agents_order):
                            with tabs[idx]:
                                if job_info.get(agent):
                                    st.markdown(job_info[agent])
                                else:
                                    st.info(f"Waiting for {agent}...")
                
                time.sleep(2)
        
        else:
            st.error(f"Error starting research: {response.text}")
    
    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to API. Is FastAPI running on localhost:8000?")
        st.code("uvicorn agents_backend:app --reload")
    except Exception as e:
        st.error(f"Error: {str(e)}")

st.markdown("---")
st.markdown("""
**How it works:**
1. Planner breaks the topic into research angles
2. Searcher gathers information on each angle
3. Critic fact-checks and flags gaps
4. Writer synthesizes everything into a polished report
""")
