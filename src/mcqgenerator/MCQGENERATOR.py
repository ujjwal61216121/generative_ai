
import os
import json
import pandas as pd
import re
from dotenv import load_dotenv
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda

# ------------------ ENV SETUP ------------------
load_dotenv()
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")

# ------------------ LLM ------------------
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.5
)







template = """
Text: {text}

You are an expert MCQ maker.

Create {number} multiple choice questions for {subject} students in {tone} tone.

IMPORTANT:
- Return ONLY JSON
- No explanation
- No extra text
- Follow this format strictly

### RESPONSE_JSON
{response_json}
"""

quiz_generation_prompt = PromptTemplate(
    input_variables=["text", "number", "subject", "tone", "response_json"],
    template=template
)

quiz_chain = quiz_generation_prompt | llm | StrOutputParser()


# ------------------ REVIEW ------------------

template2 = """
You are an expert English grammarian.

Evaluate the following quiz for {subject} students.

Give:
1. Complexity analysis (max 50 words)
2. Improve questions if needed

Quiz:
{quiz}
"""

quiz_evaluation_prompt = PromptTemplate(
    input_variables=["quiz", "subject"],
    template=template2
)

review_chain = quiz_evaluation_prompt | llm | StrOutputParser()


# ------------------ FINAL CHAIN ------------------

def build_output(x):
    return {
        "quiz": x["quiz"],       # keep quiz JSON string
        "review": x["review"]    # add review text
    }

generate_evaluate_chain = (
    RunnablePassthrough()
    | {
        "quiz": quiz_chain,
        "subject": lambda x: x["subject"]
    }
    | RunnablePassthrough()
    | {
        "quiz": lambda x: x["quiz"],
        "review": review_chain
    }
    | RunnableLambda(build_output)
)