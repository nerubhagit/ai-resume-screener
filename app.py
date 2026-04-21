from flask import Flask, request, render_template_string
import boto3
import json
from PyPDF2 import PdfReader
import os

app = Flask(__name__)

comprehend = boto3.client('comprehend', region_name='us-east-1')
bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')

STOP_WORDS = {'a', 'an', 'the', 'and', 'or', 'in', 'of', 'to',
              'is', 'are', 'was', 'with', 'for', 'on', 'at', 'by',
              'plus', 'related', 'candidate', 'field'}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>AI Resume Screener</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 40px auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        h1 {
            color: #232f3e;
            text-align: center;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 30px;
        }
        .card {
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }
        label {
            font-weight: bold;
            display: block;
            margin-bottom: 8px;
            color: #333;
        }
        textarea {
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 14px;
            box-sizing: border-box;
        }
        input[type="file"] {
            padding: 10px;
            border: 2px dashed #ff9900;
            border-radius: 5px;
            width: 100%;
            box-sizing: border-box;
            background: #fff8f0;
        }
        button {
            background-color: #ff9900;
            color: white;
            border: none;
            padding: 12px 30px;
            font-size: 16px;
            border-radius: 5px;
            cursor: pointer;
            width: 100%;
            margin-top: 10px;
        }
        button:hover {
            background-color: #e68900;
        }
        .score {
            font-size: 48px;
            font-weight: bold;
            text-align: center;
            color: #232f3e;
        }
        .score-label {
            text-align: center;
            color: #666;
            margin-bottom: 20px;
        }
        .match { color: #2e7d32; }
        .missing { color: #c62828; }
        .summary {
            background: #f0f7ff;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid #0066cc;
            line-height: 1.6;
        }
        .aws-badge {
            text-align: center;
            color: #999;
            font-size: 12px;
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <h1>🤖 AI Resume Screener</h1>
    <p class="subtitle">Powered by Amazon Comprehend & Amazon Bedrock</p>

    <div class="card">
        <form method="POST" enctype="multipart/form-data">
            <label>📄 Upload Resume (PDF)</label>
            <input type="file" name="resume" accept=".pdf" required>
            <br><br>
            <label>📋 Job Description</label>
            <textarea name="job_description" rows="8" 
                placeholder="Paste the job description here...">{{ job_description }}</textarea>
            <button type="submit">🔍 Analyze Resume</button>
        </form>
    </div>

    {% if score is not none %}
    <div class="card">
        <div class="score">{{ score }}%</div>
        <div class="score-label">Match Score</div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px;">
            <div>
                <h3 class="match">✅ Matched Skills</h3>
                {% for match in matches %}
                    <p class="match">✅ {{ match }}</p>
                {% endfor %}
            </div>
            <div>
                <h3 class="missing">❌ Missing Skills</h3>
                {% for miss in unmatched %}
                    <p class="missing">❌ {{ miss }}</p>
                {% endfor %}
            </div>
        </div>
    </div>

    <div class="card">
        <h3>🤖 AI Summary</h3>
        <div class="summary">{{ summary }}</div>
    </div>

    <p class="aws-badge">Powered by AWS Comprehend & Amazon Bedrock Claude Haiku 4.5</p>
    {% endif %}
</body>
</html>
"""

def read_pdf(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

def get_key_phrases(text):
    response = comprehend.detect_key_phrases(
        Text=text,
        LanguageCode='en'
    )
    phrases = set()
    for phrase in response['KeyPhrases']:
        phrase_text = phrase['Text'].lower()
        if ',' in phrase_text:
            parts = [p.strip() for p in phrase_text.split(',')]
            phrases.update(parts)
        else:
            phrases.add(phrase_text)
    return phrases

@app.route('/', methods=['GET', 'POST'])
def index():
    score = None
    matches = []
    unmatched = []
    summary = ""
    job_description = """We are looking for a Data Scientist with 5+ years of experience.
The candidate must know Python, machine learning, and deep learning.
Experience with AWS and NLP is a plus.
Must have a Masters degree in Computer Science or related field.
Strong leadership and team management skills required."""

    if request.method == 'POST':
        # Read uploaded PDF
        resume_file = request.files['resume']
        job_description = request.form['job_description']

        resume_text = read_pdf(resume_file)

        # Get key phrases
        resume_phrases = get_key_phrases(resume_text)
        job_phrases = get_key_phrases(job_description)

        # Match phrases
        for job_phrase in job_phrases:
            found = False
            for resume_phrase in resume_phrases:
                job_words = set(job_phrase.split()) - STOP_WORDS
                resume_words = set(resume_phrase.split()) - STOP_WORDS
                if job_words and resume_words and job_words.intersection(resume_words):
                    matches.append(job_phrase)
                    found = True
                    break
            if not found:
                unmatched.append(job_phrase)

        score = round((len(matches) / len(job_phrases)) * 100, 1)

        # Bedrock summary
        prompt = f"""
You are a professional HR recruiter.
Write a short 3-4 sentence candidate summary.

Match Score: {score}%
Matched Skills: {', '.join(sorted(matches))}
Missing Skills: {', '.join(sorted(unmatched))}
Resume: {resume_text}
Job Description: {job_description}

Write a professional summary of this candidate's fit for the role.
"""
        try:
            response = bedrock.invoke_model(
                modelId='us.anthropic.claude-haiku-4-5-20251001-v1:0',
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 300,
                    "messages": [{"role": "user", "content": prompt}]
                })
            )
            result = json.loads(response['body'].read())
            summary = result['content'][0]['text']
        except Exception as e:
            summary = f"Error generating summary: {str(e)}"

    return render_template_string(HTML_TEMPLATE,
                                   score=score,
                                   matches=sorted(matches),
                                   unmatched=sorted(unmatched),
                                   summary=summary,
                                   job_description=job_description)

if __name__ == '__main__':
    app.run(debug=True)