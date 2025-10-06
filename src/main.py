import streamlit as st
from src.llm.llm import Googlellm
from src.ui.load_ui import LoadUI
from src.loaders.loader import Loader
from src.prompts.prompt import Prompt
import pandas as pd
from collections import Counter
import json
import time
import re
import os

def load_langgraph_agenticai_app():
    load_ui = LoadUI()

    # Initialize session state
    if "docs" not in st.session_state:
        st.session_state.docs = []
    if "records" not in st.session_state:
        st.session_state.records = []  # list of {id, filename, department, reason, status, preview}
    if "dept_counts" not in st.session_state:
        st.session_state.dept_counts = Counter()

    # Controls: load/process button
    process = st.button("One click to organize your documents", type="primary")
    if process:
        print("🚀 Starting document organization process...")
        loader = Loader()
        docs = loader.docs
        print(f"📁 Loaded {len(docs)} documents from data directory")
        st.session_state.docs = docs
        prompt = Prompt()
        print("🤖 Initializing LLM model...")
        llm = Googlellm()
        model = llm.get_llm_model()
        print("✅ LLM model initialized successfully")

        records = []
        BATCH_SIZE = 10  # comply with 10 requests/minute
        print(f"📦 Processing documents in batches of {BATCH_SIZE}")
        progress = st.progress(0)
        total_batches = max(1, (len(docs) + BATCH_SIZE - 1) // BATCH_SIZE)
        print(f"📊 Total batches to process: {total_batches}")
        def extract_json_array(text: str):
            print(f"🔍 Attempting to parse JSON from model response...")
            print(f"📝 Raw response length: {len(text)} characters")
            print(f"📄 First 200 chars: {text[:200]}")
            
            # Try fenced code JSON first
            m = re.search(r"```(?:json)?\s*(\[.*?\])\s*```", text, re.DOTALL)
            if m:
                print("✅ Found JSON in fenced code block")
                return json.loads(m.group(1))
            # Try bracket slice
            start = text.find("[")
            end = text.rfind("]")
            if start != -1 and end != -1 and end > start:
                print("✅ Found JSON between brackets")
                return json.loads(text[start:end+1])
            # Try collecting JSON objects
            objs = re.findall(r"\{\s*\"id\"\s*:\s*\d+[\s\S]*?\}", text)
            if objs:
                print(f"✅ Found {len(objs)} JSON objects, combining them")
                return json.loads("[" + ",".join(objs) + "]")
            # Last resort: if it's already a simple list
            try:
                print("✅ Parsing as direct JSON")
                return json.loads(text)
            except Exception as e:
                print(f"❌ JSON parsing failed: {e}")
                raise ValueError("Could not parse JSON array from model output")

        for batch_index in range(0, len(docs), BATCH_SIZE):
            batch_num = (batch_index // BATCH_SIZE) + 1
            batch_docs = docs[batch_index: batch_index + BATCH_SIZE]
            print(f"\n🔄 Processing batch {batch_num}/{total_batches} (docs {batch_index}-{min(batch_index + BATCH_SIZE - 1, len(docs) - 1)})")
            
            items = []
            for i, doc in enumerate(batch_docs):
                idx = batch_index + i
                preview = (doc.page_content or "")[:700]
                # Extract filename from metadata, fallback to source
                filename = doc.metadata.get("filename", doc.metadata.get("source", f"doc_{idx}"))
                # Clean up the filename to show just the base name
                if "/" in filename or "\\" in filename:
                    filename = os.path.basename(filename)
                print(f"  📄 Doc {idx}: {filename}")
                items.append({
                    "id": idx,
                    "filename": filename,
                    "snippet": preview,
                })
            
            print(f"📝 Building batch prompt for {len(items)} documents...")
            batch_prompt = prompt.build_batch_prompt(items)
            print(f"📏 Batch prompt length: {len(batch_prompt)} characters")
            
            parsed = []
            error_msg = None
            # Retry up to 2 times if parsing fails
            for attempt in range(3):
                try:
                    print(f"🤖 Calling LLM (attempt {attempt + 1}/3)...")
                    resp = model.invoke(batch_prompt)
                    raw = resp.content if hasattr(resp, "content") else str(resp)
                    print(f"📨 Received response from LLM")
                    parsed = extract_json_array(raw)
                    print(f"✅ Successfully parsed {len(parsed)} classifications")
                    break
                except Exception as e:
                    error_msg = f"{e}"
                    print(f"❌ Attempt {attempt + 1} failed: {error_msg}")
                    if attempt < 2:
                        sleep_sec = 2 * (2 ** attempt)
                        print(f"⏳ Waiting {sleep_sec} seconds before retry...")
                        time.sleep(sleep_sec)
                    else:
                        parsed = []
                        print(f"💥 All attempts failed, marking batch as failed")
            # Map results
            print(f"🗺️ Mapping {len(parsed)} classification results to documents...")
            id_to_classification = {entry.get("id"): entry for entry in (parsed or []) if isinstance(entry, dict)}
            print(f"📋 ID to classification mapping: {id_to_classification}")
            
            for i, doc in enumerate(batch_docs):
                idx = batch_index + i
                preview = (doc.page_content or "")[:700]
                classification = id_to_classification.get(idx, {})
                department = classification.get("folder", "Unknown")
                subfolder = classification.get("subfolder", "<none>")
                reason = f"Batch auto-classification: {department}/{subfolder}"
                if department == "Unknown" and 'error_msg' in locals():
                    reason = f"Batch failed: {error_msg[:160]}"
                
                print(f"  📋 Doc {idx}: {department}/{subfolder}")
                
                # Extract filename from metadata, fallback to source
                filename = doc.metadata.get("filename", doc.metadata.get("source", f"doc_{idx}"))
                # Clean up the filename to show just the base name
                if "/" in filename or "\\" in filename:
                    filename = os.path.basename(filename)
                
                rec = {
                    "id": idx,
                    "filename": filename,
                    "department": department,
                    "subfolder": subfolder,
                    "reason": reason,
                    "status": "Done" if department != "Unknown" else "Flagged",
                    "preview": preview,
                    "flagged": department == "Unknown",
                }
                records.append(rec)
            
            print(f"✅ Batch {batch_num} completed. Total records so far: {len(records)}")
            progress.progress(min(1.0, (batch_index // BATCH_SIZE + 1) / total_batches))
            
            # Throttle to ~10 requests/minute if next batch exists
            if batch_index + BATCH_SIZE < len(docs):
                print(f"⏳ Throttling: waiting 6 seconds before next batch...")
                time.sleep(6)

        print(f"\n🎉 Processing complete! Total records: {len(records)}")
        print(f"📊 Department distribution: {Counter([r['department'] for r in records])}")
        
        st.session_state.records = records
        st.session_state.dept_counts = Counter([r["department"] for r in records if r["department"] not in ("Error", "Unknown")])
        print(f"💾 Session state updated with {len(records)} records")
    
    # Update department counts if records have been modified
    if st.session_state.records:
        st.session_state.dept_counts = Counter([r["department"] for r in st.session_state.records if r["department"] not in ("Error", "Unknown")])

    # Compute stats and render dashboard
    print(f"\n📊 Computing dashboard stats...")
    total = len(st.session_state.records)
    processed = sum(1 for r in st.session_state.records if r["status"] == "Done")
    pending = total - processed
    top_department = (st.session_state.dept_counts.most_common(1)[0][0] if st.session_state.dept_counts else "-")
    dept_counts_df = pd.DataFrame([
        {"department": k, "count": v} for k, v in st.session_state.dept_counts.items()
    ]) if st.session_state.dept_counts else pd.DataFrame({"department": [], "count": []})

    load_ui.dashboard(
        stats={
            "total": total,
            "processed": processed,
            "pending": pending,
            "top_department": top_department,
        },
        dept_counts_df=dept_counts_df,
    )

    # Filters
    departments = sorted({r["department"] for r in st.session_state.records}) if st.session_state.records else []
    print(f"🏷️ Available departments for filtering: {departments}")
    filters = load_ui.filters(departments)
    print(f"🔍 Applied filters: {filters}")

    # Apply filters
    def matches(rec):
        if filters["department"] != "All" and rec["department"] != filters["department"]:
            return False
        if filters["flagged"] and not rec.get("flagged", False):
            return False
        q = (filters["search"] or "").lower()
        if q and (q not in rec["filename"].lower()) and (q not in (rec.get("reason") or "").lower()):
            return False
        return True

    filtered = [
        {
            "Filename": r["filename"],
            "Department": r["department"],
            "Subfolder": r.get("subfolder", "<none>"),
            "Reason": (r.get("reason") or "")[:120],
            "Status": r["status"],
        }
        for r in st.session_state.records if matches(r)
    ]
    
    print(f"📋 Filtered documents: {len(filtered)} out of {len(st.session_state.records)}")

    load_ui.documents_table(filtered)

    # Detail view placeholder: show first matching record
    selected_rec = next((r for r in st.session_state.records if matches(r)), None)
    if selected_rec:
        print(f"👁️ Showing detail for: {selected_rec['filename']} ({selected_rec['department']})")
    else:
        print("ℹ️ No documents match current filters")
    load_ui.detail_view(selected_rec)


        

if __name__ == "__main__":
    load_langgraph_agenticai_app()