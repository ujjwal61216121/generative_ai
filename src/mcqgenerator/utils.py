
import PyPDF2
import json
import traceback
import re

# ------------------ FILE READER ------------------

def read_file(file):
    if file.name.endswith(".pdf"):
        try:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""

            for page in pdf_reader.pages:
                text += page.extract_text() or ""

            return text.strip()

        except Exception:
            raise Exception("Error reading the PDF file")

    elif file.name.endswith(".txt"):
        return file.read().decode("utf-8").strip()

    else:
        raise Exception("Unsupported file format. Only PDF and TXT supported.")


# ------------------ JSON EXTRACTOR ------------------

def extract_json(text):
    """Safely extract JSON from LLM output"""
    try:
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            return json.loads(match.group())
    except Exception:
        return None


# ------------------ TABLE FORMATTER ------------------

def get_table_data(quiz_input):
    try:
        # ✅ Step 1: Handle string input (LLM output)
        if isinstance(quiz_input, str):
            quiz_dict = extract_json(quiz_input)
        else:
            quiz_dict = quiz_input

        if not quiz_dict:
            raise Exception("Invalid JSON format")

        quiz_table_data = []

        # ✅ NEW FORMAT (list-based)
        if "questions" in quiz_dict:
            for value in quiz_dict["questions"]:
                mcq = value.get("question", "")

                options_list = value.get("options", [])
                options = " | ".join(
                    [f"{chr(97+i)}: {opt}" for i, opt in enumerate(options_list)]
                )

                correct = value.get("correct", "")

                quiz_table_data.append({
                    "MCQ": mcq,
                    "Choices": options,
                    "Correct": correct
                })

        # ✅ OLD FORMAT (dict-based)
        else:
            for key, value in quiz_dict.items():
                mcq = value.get("mcq") or value.get("question", "")

                options_dict = value.get("options", {})

                # Normalize options
                if isinstance(options_dict, dict):
                    options = " | ".join(
                        [f"{k}: {v}" for k, v in options_dict.items()]
                    )
                    correct = options_dict.get(value.get("correct", ""), "")
                else:
                    options = " | ".join(
                        [f"{chr(97+i)}: {opt}" for i, opt in enumerate(options_dict)]
                    )
                    correct = value.get("correct", "")

                quiz_table_data.append({
                    "MCQ": mcq,
                    "Choices": options,
                    "Correct": correct
                })

        return quiz_table_data

    except Exception as e:
        print("❌ Error processing quiz data")
        traceback.print_exception(type(e), e, e.__traceback__)
        return []