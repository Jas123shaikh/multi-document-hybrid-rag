import streamlit as st
import requests
st.set_page_config(page_title=" Multi-Document RAG System")
st.title(" Multi-Document Hybrid RAG Assistant")
st.write("Upload your documents-PDF,TXT,DOCX.,then ask question from them")

#backend url
API_URL="http://localhost:8000"
ASK_URL=f"{API_URL}/ask"
UPLOAD_URL=f"{API_URL}/upload-document"

#upload section
uploaded_file=st.file_uploader("Choose a file", type=["pdf","txt","docx"])
if uploaded_file is not None:
    if st.button("Upload"):
        with st.spinner("Uploading..."):
            try:
                files={"file":(uploaded_file.name,uploaded_file.getvalue())}
                res= requests.post(UPLOAD_URL,files=files,timeout=60)
                data=res.json()
                if res.status_code==200:
                    st.success("Document uploaded successfully!")
                    st.write(data)
                else:
                    st.error(f"Upload failed:{data}")
            except Exception as e:
                st.error(f"Could not connect to backend:{e}")            

st.divider()                

#ask section
st.subheader("Ask Question")
question = st.text_input("Enter your question:",placeholder="What is mentioned in the document about skills?")

if st.button("ASK"):
    if not question:
        st.warning("Please enter a question first!")
    else:
        with st.spinner("Thinking..."):
            try:
                res= requests.post(ASK_URL,json={"question":question},timeout=180)
                data= res.json()

                st.subheader("Answer:")
                st.write(data.get("answer","No answer found"))

                st.subheader("Sources:")
                sources = data.get("sources",[])
                if sources:
                    for s in sources:
                        st.write(f"-{s}")
                else:
                    st.write("No sources found")
            except Exception as e:
                st.error(f"Could not connect to backend:{e}")

if st.button("Clear"):
    st.rerun()                



