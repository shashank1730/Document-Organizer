import streamlit as st


class LoadUI:
    def __init__(self):
        # Define the classification system from prompt.py
        self.folder_structure = {
            "Appraisal/Receipt": ["Appraisal", "ERAC", "Hertz", "Property Appraisal", "Property Loss Worksheet",
                                 "Receipt", "Rental", "Safelite", "Supplement", "Total Loss Valuation", "Tow/Storage"],
            "Attorney": ["Letter of Rep", "Lien"],
            "Check": ["Returned"],
            "Correspondence": ["Complaint", "Compliment", "DOI", "Email", "Fault Challenge", "Hi Marley", "Returned Mail"],
            "Demand": ["<none>"],
            "Invoice": ["Legal-X"],
            "Legal": ["Affidavit", "Dismissal", "Summons/Complaint"],
            "Lien": ["Child Support", "Letter of Guarantee", "Medical-Other", "Medicare/CMS", "Workers Compensation"],
            "Medical": ["Bill", "EOB", "IME/Records Review", "Medical Insurance", "Medicare-Consent",
                       "PIP App", "Record"],
            "Photos": ["Property", "Vehicle"],
            "Policy/Time Limit Demand": ["<none>"],
            "Release": ["Medical Auth", "SIU", "Wage Auth"],
            "Report": ["AAA Loss Report", "CEA Submission Report", "Expert", "IES", "ISO",
                      "LexisNexis", "LexisNexis Information", "Metro", "Officials", "SR1"],
            "Research/Investigation": ["Certified Copy of Policy", "Statement"],
            "Salvage": ["DMV Documents", "Hauler Invoices", "IAA Check", "IAA Invoice", "Move Notice"],
            "SIU": ["<none>"],
            "Subrogation": ["Arbitration - Decision", "Arbitration - Notice", "Demand", "ESH - Demander"],
            "Wage Support": ["Loss of Earnings", "Wage Verification Form"]
        }
        
        st.title("Document Organizer AI")
        st.sidebar.title("Document Organizer AI")
        st.sidebar.subheader("Controls")
        st.write("--------------------------------")
    
    def dashboard(self, stats, dept_counts_df):
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.metric("Total Docs", stats.get("total", 0))
        with c2:
            st.metric("Processed", stats.get("processed", 0))
        with c3:
            st.metric("Pending/Flagged", stats.get("pending", 0))
        with c4:
            st.metric("Top Department", stats.get("top_department", "-"))

        st.subheader("Department Distribution")
        st.bar_chart(dept_counts_df, x="department", y="count", height=220)

        st.subheader("Recent Activity")

    def filters(self, departments, default_department="All"):
        with st.sidebar:
            search_text = st.text_input("Search filename or reason")
            dept = st.selectbox("Filter by department", ["All"] + departments, index=(0 if default_department == "All" else departments.index(default_department) + 1))
            show_flagged = st.checkbox("Only flagged/uncertain", value=False)
            st.write("---")
            st.write("**Classification System**")
            st.write("Documents are classified into:")
            st.write("• **Top-Level Folders**: Main categories")
            st.write("• **Subfolders**: Specific types within each folder")
            st.write("• **<none>**: No specific subfolder applies")
        return {"search": search_text, "department": dept, "flagged": show_flagged}

    def documents_table(self, rows):
        st.subheader("Documents")
        if not rows:
            st.info("No documents to display.")
            return None
        
        # Add subfolder column if it exists in the data
        if rows and "Subfolder" not in rows[0]:
            # Add subfolder column if missing
            for row in rows:
                if "subfolder" in row:
                    row["Subfolder"] = row["subfolder"]
                else:
                    row["Subfolder"] = "<none>"
        
        selected = st.dataframe(
            rows,
            width="stretch",
            hide_index=True
        )
        return selected

    def detail_view(self, doc):
        st.subheader("Document Detail")
        if not doc:
            st.info("Select a document to view details.")
            return
        
        # Updated badge colors to match the classification system from prompt.py
        badge_color = {
            "Appraisal/Receipt": "#FF6B6B",
            "Attorney": "#4ECDC4", 
            "Check": "#45B7D1",
            "Correspondence": "#96CEB4",
            "Demand": "#FFEAA7",
            "Invoice": "#DDA0DD",
            "Legal": "#98D8C8",
            "Lien": "#F7DC6F",
            "Medical": "#BB8FCE",
            "Photos": "#85C1E9",
            "Policy/Time Limit Demand": "#F8C471",
            "Release": "#82E0AA",
            "Report": "#F1948A",
            "Research/Investigation": "#85C1E9",
            "Salvage": "#D7BDE2",
            "SIU": "#A9DFBF",
            "Subrogation": "#F9E79F",
            "Wage Support": "#AED6F1",
            "Unknown": "#BDC3C7"
        }
        
        department = doc.get('department', 'Unknown')
        subfolder = doc.get('subfolder', '<none>')
        
        st.markdown(f"**Filename**: {doc.get('filename','')}  ")
        st.markdown(f"**Department**: <span style='background-color:{badge_color.get(department, '#BDC3C7')}; color: white; padding: 3px 8px; border-radius: 6px;'> {department} </span>", unsafe_allow_html=True)
        
        if subfolder and subfolder != '<none>':
            st.markdown(f"**Subfolder**: <span style='background-color:#E8F4FD; color: #2C3E50; padding: 2px 6px; border-radius: 4px; border: 1px solid #BDC3C7;'> {subfolder} </span>", unsafe_allow_html=True)
        
        st.markdown(f"**Status**: {doc.get('status','-')}")
        with st.expander("Preview / Reasoning"):
            st.write(doc.get("reason", "-"))
            st.code(doc.get("preview", ""))

        # Move to folder functionality
        st.write("---")
        st.subheader("Manual Classification")
        
        col1, col2 = st.columns(2)
        
        with col1:
            selected_folder = st.selectbox(
                "Select Folder",
                options=[""] + list(self.folder_structure.keys()),
                index=0 if doc.get('department') not in self.folder_structure else 
                      list(self.folder_structure.keys()).index(doc.get('department')) + 1,
                key=f"folder_select_{doc.get('id')}"
            )
        
        with col2:
            if selected_folder:
                subfolder_options = self.folder_structure[selected_folder]
                selected_subfolder = st.selectbox(
                    "Select Subfolder",
                    options=subfolder_options,
                    index=0 if doc.get('subfolder') not in subfolder_options else 
                          subfolder_options.index(doc.get('subfolder')),
                    key=f"subfolder_select_{doc.get('id')}"
                )
            else:
                selected_subfolder = "<none>"
        
        # Action buttons
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("Move to Selected Folder", key=f"move_{doc.get('id')}", 
                        disabled=not selected_folder):
                self.move_document(doc.get('id'), selected_folder, selected_subfolder)
                st.success(f"Moved to {selected_folder}/{selected_subfolder}")
                st.rerun()
        
        with col2:
            if st.button("Reclassify with AI", key=f"reclass_{doc.get('id')}"):
                st.info("Reclassification feature coming soon!")
        
        with col3:
            if st.button("Flag for Review", key=f"flag_{doc.get('id')}"):
                self.flag_document(doc.get('id'))
                st.warning("Document flagged for review")
                st.rerun()
    
    def move_document(self, doc_id, new_folder, new_subfolder):
        """Move a document to a new folder classification"""
        if 'records' not in st.session_state:
            return
        
        # Find and update the document
        for record in st.session_state.records:
            if record.get('id') == doc_id:
                old_folder = record.get('department', 'Unknown')
                old_subfolder = record.get('subfolder', '<none>')
                
                # Update the record
                record['department'] = new_folder
                record['subfolder'] = new_subfolder
                record['reason'] = f"Manually moved from {old_folder}/{old_subfolder} to {new_folder}/{new_subfolder}"
                record['status'] = "Done"
                record['flagged'] = False
                
                print(f"📁 Moved document {doc_id} from {old_folder}/{old_subfolder} to {new_folder}/{new_subfolder}")
                break
    
    def flag_document(self, doc_id):
        """Flag a document for review"""
        if 'records' not in st.session_state:
            return
        
        # Find and update the document
        for record in st.session_state.records:
            if record.get('id') == doc_id:
                record['flagged'] = True
                record['status'] = "Flagged"
                record['reason'] = f"Flagged for manual review: {record.get('reason', '')}"
                print(f"🚩 Flagged document {doc_id} for review")
                break
   
