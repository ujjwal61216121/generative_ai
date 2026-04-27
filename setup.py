from setuptools import find_packages, setup

setup(
    name='mcqgenerator',
    version='0.0.1',
    author='Ujjwal',
    author_email='ramsethi66@gmail.com',
    install_requires=[
        "langchain",
        "langchain-groq",
        "streamlit",
        "python-dotenv",
        "PyPDF2"
    ],
    packages=find_packages()
)