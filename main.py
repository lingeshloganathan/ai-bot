# from langchain_community.document_loaders import PyPDFLoader
# from langchain.text_splitter import CharacterTextSplitter
# from langchain_community.embeddings import FakeEmbeddings
# from langchain_core.language_models.llms import LLM
# from langchain_core.vectorstores import VectorStore
# from langchain_core.documents import Document
# from pydantic import Field
# from typing import Any, List, Optional, Dict
# import os
# import requests
# import numpy as np
# from dotenv import load_dotenv

# load_dotenv()

# # -------------------------------------------------
# # Utility Classes
# # -------------------------------------------------

# class SimpleVectorStore(VectorStore):
#     """
#     Simple Vector Store using Numpy to avoid FAISS DLL errors on some systems.
#     Keeps vectors in memory and performs dot-product similarity search.
#     """
#     def __init__(self, embedding_function):
#         self.embedding_function = embedding_function
#         self.vectors = None
#         self.documents = []

#     def add_texts(self, texts, metadatas=None, **kwargs):
#         embeddings = self.embedding_function.embed_documents(texts)
#         new_vectors = np.array(embeddings)
        
#         if self.vectors is None:
#             self.vectors = new_vectors
#         else:
#             self.vectors = np.vstack([self.vectors, new_vectors])
        
#         for i, text in enumerate(texts):
#             meta = metadatas[i] if metadatas else {}
#             self.documents.append(Document(page_content=text, metadata=meta))
#         return [str(i) for i in range(len(self.documents))]

#     def similarity_search(self, query, k=4, **kwargs):
#         if self.vectors is None or len(self.vectors) == 0:
#             return []
            
#         query_emb = np.array(self.embedding_function.embed_query(query))
        
#         # Cosine similarity logic
#         norms = np.linalg.norm(self.vectors, axis=1)
#         norms[norms == 0] = 1e-10
#         normalized_vectors = self.vectors / norms[:, np.newaxis]
        
#         query_norm = np.linalg.norm(query_emb)
#         if query_norm == 0:
#             query_norm = 1e-10
#         normalized_query = query_emb / query_norm
        
#         scores = np.dot(normalized_vectors, normalized_query)
#         top_k_indices = np.argsort(scores)[::-1][:k]
        
#         results = []
#         for idx in top_k_indices:
#             results.append(self.documents[idx])
#         return results
    
#     @classmethod
#     def from_texts(cls, texts, embedding, metadatas=None, **kwargs):
#         store = cls(embedding)
#         store.add_texts(texts, metadatas=metadatas, **kwargs)
#         return store

#     @classmethod
#     def from_documents(cls, documents, embedding, **kwargs):
#         store = cls(embedding)
#         store.add_documents(documents)
#         return store

# class OpenRouterLLM(LLM):
#     """
#     Custom LLM for OpenRouter to avoid 'openai' package dependency.
#     Supports basic fallback logic for free models.
#     """
#     api_key: str = Field(..., alias="api_key")
#     model: str = "google/gemini-2.0-flash-exp:free"
#     fallback_models: List[str] = [
#         "mistralai/mistral-7b-instruct:free",
#         "microsoft/phi-3-mini-128k-instruct:free",
#         "allenai/olmo-3.1-32b-think:free",
#         "openchat/openchat-7b:free"
#     ]
#     api_url: str = "https://openrouter.ai/api/v1/chat/completions"

#     @property
#     def _llm_type(self) -> str:
#         return "openrouter"

#     def _call(
#         self,
#         prompt: str,
#         stop: Optional[List[str]] = None,
#         run_manager: Optional[Any] = None,
#         **kwargs: Any,
#     ) -> str:
#         headers = {
#             "Authorization": f"Bearer {self.api_key}",
#             "Content-Type": "application/json",
#             "HTTP-Referer": "https://localhost:3000",
#             "X-Title": "LangChain Helper"
#         }
        
#         # Combine primary model + fallbacks
#         candidate_models = [self.model] + self.fallback_models
        
#         last_exception = None
        
#         for model_name in candidate_models:
#             print(f"Trying model: {model_name}...")
#             data = {
#                 "model": model_name,
#                 "messages": [{"role": "user", "content": prompt}],
#             }
#             try:
#                 response = requests.post(self.api_url, headers=headers, json=data)
#                 response.raise_for_status()
#                 # If successful, return immediately
#                 return response.json()["choices"][0]["message"]["content"]
#             except requests.exceptions.HTTPError as e:
#                 print(f"Model {model_name} failed: {e}")
#                 # print(f"Response Body: {response.text}") # Optional: debug
#                 last_exception = e
#                 # Continue to next model
                
#         # If all failed
#         raise last_exception or Exception("All models failed")
    
#     @property
#     def _identifying_params(self) -> Dict[str, Any]:
#         return {"model": self.model}

# # -------------------------------------------------
# # 1. Load PDF
# # -------------------------------------------------
# loader = PyPDFLoader("AI.pdf")
# documents = loader.load()
# print(f"Loaded {len(documents)} pages")

# # -------------------------------------------------
# # 2. Split text
# # -------------------------------------------------
# splitter = CharacterTextSplitter(
#     chunk_size=1000,
#     chunk_overlap=0
# )
# docs = splitter.split_documents(documents)
# print(f"Split into {len(docs)} chunks")

# # -------------------------------------------------
# # 3. Embeddings (Fake/Random due to Quota Limits)
# # -------------------------------------------------
# # WARNING: Google GenAI Daily Quota exceeded. 
# # Using FakeEmbeddings to demonstrate the pipeline runs. 
# # Retrieval will be generic/random since real embeddings are quota-limited/broken.
# embeddings = FakeEmbeddings(size=768)

# # -------------------------------------------------
# # 4. Vector store
# # -------------------------------------------------
# print("Creating SimpleVectorStore index (Numpy)...")
# vector_store = SimpleVectorStore.from_documents(docs, embeddings)
# print("Index created")

# # -------------------------------------------------
# # 5. LLM (OpenRouter Custom)
# # -------------------------------------------------
# llm = OpenRouterLLM(
#     api_key=os.getenv("OPENROUTER_API_KEY"),
#     model="google/gemini-2.0-flash-exp:free" 
# )

# # -------------------------------------------------
# # 6. Ask question
# # -------------------------------------------------
# query = "tell about the subset of artificial intelligence?"

# retrieved_docs = vector_store.similarity_search(query, k=3)
# context = "\n\n".join(doc.page_content for doc in retrieved_docs)

# prompt = f"""
# Answer the question using the context below.

# Context:
# {context}

# Question:
# {query}
# """

# response = llm.invoke(prompt)
# print("\nResponse:")
# print(response)



import os
import requests
from dotenv import load_dotenv
from typing import List

from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.embeddings import FakeEmbeddings
from langchain_core.documents import Document

import numpy as np

# -------------------------------------------------
# Load env
# -------------------------------------------------
load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# -------------------------------------------------
# Simple vector search helpers
# -------------------------------------------------
def embed_texts(texts: List[str], embedder):
    return np.array(embedder.embed_documents(texts))

def embed_query(text: str, embedder):
    return np.array(embedder.embed_query(text))

def cosine_search(query_vec, doc_vecs, docs, k=3):
    scores = np.dot(doc_vecs, query_vec)
    top_k = np.argsort(scores)[::-1][:k]
    return [docs[i] for i in top_k]

# -------------------------------------------------
# OpenRouter call (simple)
# -------------------------------------------------
def call_openrouter(prompt: str, model="mistralai/mistral-7b-instruct:free"):
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
    }
    res = requests.post(url, headers=headers, json=payload)
    res.raise_for_status()
    return res.json()["choices"][0]["message"]["content"]

# -------------------------------------------------
# 1. Load PDF
# -------------------------------------------------
loader = PyPDFLoader("AI.pdf")
pages = loader.load()
print(f"Loaded {len(pages)} pages")

# -------------------------------------------------
# 2. Split text
# -------------------------------------------------
splitter = CharacterTextSplitter(chunk_size=2000, chunk_overlap=0)
docs: List[Document] = splitter.split_documents(pages)
texts = [d.page_content for d in docs]
print(f"Split into {len(texts)} chunks")

# -------------------------------------------------
# 3. Fake embeddings (no quota issues)
# -------------------------------------------------
embeddings = FakeEmbeddings(size=768)
doc_vectors = embed_texts(texts, embeddings)

# -------------------------------------------------
# 4. Query
# -------------------------------------------------
query = "Tell about the types of Artificial Intelligence"
query_vec = embed_query(query, embeddings)

top_docs = cosine_search(query_vec, doc_vectors, docs, k=3)
context = "\n\n".join(d.page_content for d in top_docs)

# -------------------------------------------------
# 5. Prompt + LLM
# -------------------------------------------------
prompt = f"""
You are a web assistant.

Here is the current webpage:
Title: {{title}}
URL: {{url}}

Visible text:
{{visibleText}}

Interactive elements:
{{elements}}

User goal:
{{user_query}}

Your task:
1. Understand the page
2. Decide if the goal is possible
3. If yes, return a SAFE action plan in JSON
4. Do NOT execute anything

"""

response = call_openrouter(prompt)
print("\nResponse:\n")
print(response)
