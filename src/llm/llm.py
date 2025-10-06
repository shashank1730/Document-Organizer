import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_ollama import ChatOllama

from dotenv import load_dotenv




class Googlellm:
    def __init__(self):
        load_dotenv('.env')
        self.api_key = os.getenv("GOOGLE_API_KEY")

    def get_llm_model(self):
        try:
            '''
                llm = ChatGoogleGenerativeAI(
                    model="gemini-2.5-flash",
                    google_api_key=self.api_key,
                    temperature = 0,
                    
                )
            '''
            llm = ChatOllama(
            model="gpt-oss:20b",
            temperature=0,
            # other params...
        )
            #print(llm.invoke("Hello, how are you?"))
        except Exception as e:
            raise ValueError(f"Error Occured With Exception : {e}")
        
        return llm

if __name__ == "__main__":
    llm = Googlellm()
    llm.get_llm_model()
        
        