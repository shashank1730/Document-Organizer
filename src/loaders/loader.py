from langchain_community.document_loaders import PyPDFLoader
from langchain_community.document_loaders import DirectoryLoader
from langchain_core.documents import Document
import os
from pathlib import Path


class Loader:
    def __init__(self, directory_path="./data1"):
        self.directory_path = directory_path
        self.docs = []
        self.load_pdfs()
        print(f"Loaded {len(self.docs)} documents")
    
    def load_pdfs(self):
        """Load all PDF files from the directory, combining pages into single documents"""
        pdf_files = list(Path(self.directory_path).glob("**/*.pdf"))
        print(f"Found {len(pdf_files)} PDF files")
        
        for pdf_file in pdf_files:
            try:
                print(f"Loading: {pdf_file}")
                loader = PyPDFLoader(str(pdf_file))
                page_documents = loader.load()
                
                # Combine all pages into a single document
                if page_documents:
                    # Extract text from all pages
                    combined_content = "\n\n".join([doc.page_content for doc in page_documents])
                    
                    # Create a single document with combined content
                    combined_doc = Document(
                        page_content=combined_content,
                        metadata={
                            "source": str(pdf_file),
                            "filename": pdf_file.name,
                            "total_pages": len(page_documents)
                        }
                    )
                    self.docs.append(combined_doc)
                    print(f"  → Combined {len(page_documents)} pages into 1 document")
                
            except Exception as e:
                print(f"Error loading {pdf_file}: {e}")
                continue
        
    



if __name__ == "__main__":
    loader = Loader()

