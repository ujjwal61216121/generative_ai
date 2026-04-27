import os
import json
import traceback
import pandas as pd
from dotenv import load_dotenv
import streamlit as st
import re
from langchain_groq import ChatGroq

from src.mcqgenerator.utils import read_file, get_table_data
from src.mcqgenerator.MCQGENERATOR import generate_evaluate_chain

# Load env
load_dotenv()

# Initialize Groq LLM
llm = ChatGroq(
    model="llama-3.1-8b-instant",   # fast + good for MCQs
    temperature=0.7
)

#Load JSON
# with open('/Users/ujjwaljain/Desktop/generative ai/Response.json', 'r') as file:
#     RESPONSE_JSON = json.load(file)   
RESPONSE_JSON = {
  "1": {
    "mcq": "multiple choice question",
    "options": {
      "a": "choice here",
      "b": "choice here",
      "c": "choice here",
      "d": "choice here"
    },
    "correct": "correct answer"
  },
  "2": {
    "mcq": "multiple choice question",
    "options": {
      "a": "choice here",
      "b": "choice here",
      "c": "choice here",
      "d": "choice here"
    },
    "correct": "correct answer"
  },
  "3": {
    "mcq": "multiple choice question",
    "options": {
      "a": "choice here",
      "b": "choice here",
      "c": "choice here",
      "d": "choice here"
    },
    "correct": "correct answer"
  }
}
# Title
st.title("MCQs Creator Application with LangChain + Groq")

# Form
with st.form("user_inputs"):

    uploaded_file = st.file_uploader("Upload a PDF or TXT file")

    mcq_count = st.number_input("No. of MCQs", min_value=3, max_value=50)

    subject = st.text_input("Insert Subject", max_chars=20)

    tone = st.text_input(
        "Complexity Level Of Questions",
        max_chars=20,
        placeholder="Simple"
    )

    button = st.form_submit_button("Create MCQs")

# On Submit
if button and uploaded_file is not None and subject and tone:

    with st.spinner("Generating MCQs..."):

        try:
            text = read_file(uploaded_file)

            # Run chain (Groq)
            response = generate_evaluate_chain.invoke({
                "text": text,
                "number": mcq_count,
                "subject": subject,
                "tone": tone,
                "response_json": json.dumps(RESPONSE_JSON)
            })
            quiz_raw = response["quiz"]   # ✅ correct access

            # ✅ Extract JSON after RESPONSE_JSON
            match = re.search(r'RESPONSE_JSON\s*(\{.*\})', quiz_raw, re.DOTALL)

            if match:
                quiz_dict = json.loads(match.group(1))
            else:
                st.error("JSON not found in response")
                quiz_dict = None
            #print(quiz_dict)
            data = []

            for key, value in quiz_dict.items():
                question = value["mcq"]
                options = value["options"]
                correct_key = value["correct"]

    # format options into one string
                choices = "\n".join([f"{k}: {v}" for k, v in options.items()])

    # get correct answer text
                correct_answer = options.get(correct_key, "")

                data.append({
                    "Question No": key,
                    "MCQ": question,
                    "Options": choices,
                    "Correct Answer": correct_answer
                })

            df = pd.DataFrame(data)
            
            st.subheader("Generated MCQs")
            st.dataframe(df, use_container_width=True)


        except Exception as e:
            traceback.print_exception(type(e), e, e.__traceback__)
            st.error("An error occurred")


