import os
import glob
from typing import List, Dict
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
import chromadb
from chromadb.config import Settings
import logging
from pypdf import PdfReader

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CVProcessor:
    def __init__(self, cvs_folder: str = "CVs", chunk_size: int = 1000, chunk_overlap: int = 200):
        self.cvs_folder = cvs_folder
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
        )
        
        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(path="./chroma_db")
        self.collection_name = "cv_collection"
        
        # Create or get collection
        try:
            self.collection = self.chroma_client.get_collection(name=self.collection_name)
            logger.info(f"Loaded existing collection: {self.collection_name}")
        except:
            self.collection = self.chroma_client.create_collection(name=self.collection_name)
            logger.info(f"Created new collection: {self.collection_name}")
    
    def load_cvs(self) -> List[Document]:
        """Load all CV files from the CVs folder."""
        documents = []
        
        # Support PDF files
        pdf_files = glob.glob(os.path.join(self.cvs_folder, "*.pdf"))
        
        for file_path in pdf_files:
            try:
                reader = PdfReader(file_path)
                content = ""
                for page in reader.pages:
                    content += page.extract_text() + "\n"
                
                # Extract candidate name from filename
                filename = os.path.basename(file_path)
                # Assuming filename format like 'John_Doe_Fullstack_CV.pdf'
                candidate_name = filename.replace("_CV.pdf", "").replace("_", " ")
                
                # Create document with metadata
                doc = Document(
                    page_content=content,
                    metadata={
                        "source": file_path,
                        "candidate_name": candidate_name,
                        "filename": filename
                    }
                )
                documents.append(doc)
                logger.info(f"Loaded CV: {candidate_name}")
                
            except Exception as e:
                logger.error(f"Error loading {file_path}: {str(e)}")
        
        return documents
    
    def chunk_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into chunks while preserving metadata."""
        chunked_docs = []
        
        for doc in documents:
            chunks = self.text_splitter.split_text(doc.page_content)
            
            for i, chunk in enumerate(chunks):
                chunked_doc = Document(
                    page_content=chunk,
                    metadata={
                        **doc.metadata,
                        "chunk_id": i,
                        "total_chunks": len(chunks)
                    }
                )
                chunked_docs.append(chunked_doc)
        
        logger.info(f"Created {len(chunked_docs)} chunks from {len(documents)} documents")
        return chunked_docs
    
    def store_in_chroma(self, documents: List[Document]):
        """Store documents in ChromaDB."""
        try:
            # Check if collection has any documents and clear if needed
            try:
                count = self.collection.count()
                if count > 0:
                    # Get all IDs and delete them
                    all_data = self.collection.get()
                    if all_data["ids"]:
                        self.collection.delete(ids=all_data["ids"])
                        logger.info(f"Cleared {count} existing documents from collection")
            except Exception as e:
                logger.warning(f"Could not clear collection: {str(e)}")
            
            # Prepare data for ChromaDB
            texts = [doc.page_content for doc in documents]
            metadatas = [doc.metadata for doc in documents]
            ids = [f'{doc.metadata["candidate_name"]}_{doc.metadata.get("chunk_id", 0)}' for doc in documents]
            
            # Add documents to collection
            self.collection.add(
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Stored {len(documents)} documents in ChromaDB")
            
        except Exception as e:
            logger.error(f"Error storing documents in ChromaDB: {str(e)}")
            raise
    
    def process_cvs(self):
        """Complete CV processing pipeline."""
        logger.info("Starting CV processing pipeline...")
        
        # Load CVs
        documents = self.load_cvs()
        if not documents:
            logger.warning("No CV documents found!")
            return
        
        # Chunk documents
        chunked_docs = self.chunk_documents(documents)
        
        # Store in ChromaDB
        self.store_in_chroma(chunked_docs)
        
        logger.info("CV processing pipeline completed successfully!")
    
    def search_cvs(self, query: str, n_results: int = 5) -> List[Dict]:
        """Search for relevant CV chunks based on query."""
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            # Format results
            formatted_results = []
            for i in range(len(results["documents"][0])):
                result = {
                    "document": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i] if "distances" in results else None
                }
                formatted_results.append(result)
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching CVs: {str(e)}")
            return []

if __name__ == "__main__":
    # Test the CV processor
    processor = CVProcessor()
    processor.process_cvs()
    
    # Test search
    results = processor.search_cvs("fullstack developer", n_results=3)
    for result in results:
        print(f"Candidate: {result['metadata']['candidate_name']}")
        print(f"Content: {result['document'][:200]}...")
        print("---")

