# AI Resume Screener 🤖

An AI-powered web application that analyzes PDF resumes against job descriptions.

## Features
- Upload any PDF resume
- Paste any job description
- Get instant match score
- AI-generated HR candidate summary

## Tech Stack
- Python & Flask (Web Framework)
- Amazon Comprehend (NLP & Key Phrase Extraction)
- Amazon Bedrock - Claude Haiku 4.5 (AI Summary Generation)
- PyPDF2 (PDF Reading)

## How to Run
1. Install dependencies: `pip3 install flask boto3 pypdf2`
2. Configure AWS CLI: `aws configure`
3. Run the app: `python3 app.py`
4. Open browser: `http://127.0.0.1:5000`

## Project Demo
Upload a PDF resume, paste a job description and click Analyze Resume
to get an AI-powered match score and candidate summary.
