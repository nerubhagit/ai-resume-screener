import boto3
import json
from PyPDF2 import PdfReader

comprehend = boto3.client('comprehend', region_name='us-east-1')
bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')

STOP_WORDS = {'a', 'an', 'the', 'and', 'or', 'in', 'of', 'to',
              'is', 'are', 'was', 'with', 'for', 'on', 'at', 'by',
              'plus', 'related', 'candidate', 'field'}

# ✅ Read resume from PDF
def read_pdf(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    print(f"✅ Successfully read PDF: {file_path}")
    return text

# Job Description
job_text = """
We are looking for a Data Scientist with 5+ years of experience.
The candidate must know Python, machine learning, and deep learning.
Experience with AWS and NLP is a plus.
Must have a Masters degree in Computer Science or related field.
Strong leadership and team management skills required.
"""

# Read resume from PDF
resume_text = read_pdf("sample_resume.pdf")

print("\n=== RESUME TEXT EXTRACTED FROM PDF ===")
print(resume_text[:500])  # Print first 500 chars to verify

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

resume_phrases = get_key_phrases(resume_text)
job_phrases = get_key_phrases(job_text)

matches = []
unmatched = []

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

print("\n=== MATCHING PHRASES ===")
for match in sorted(matches):
    print(f"✅ {match}")

print("\n=== MISSING FROM RESUME ===")
for miss in sorted(unmatched):
    print(f"❌ {miss}")

print(f"\n=== MATCH SCORE: {score}% ===")

# Build prompt for Bedrock
prompt = f"""
You are a professional HR recruiter.
Based on the analysis below, write a short 3-4 sentence candidate summary.

Match Score: {score}%
Matched Skills: {', '.join(sorted(matches))}
Missing Skills: {', '.join(sorted(unmatched))}

Resume: {resume_text}
Job Description: {job_text}

Write a professional summary of this candidate's fit for the role.
"""

# Call Bedrock
print("\n=== AI SUMMARY (Powered by Amazon Bedrock) ===")
try:
    response = bedrock.invoke_model(
        modelId='us.anthropic.claude-haiku-4-5-20251001-v1:0',
        body=json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 300,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        })
    )
    result = json.loads(response['body'].read())
    print(result['content'][0]['text'])

except Exception as e:
    print(f"❌ Bedrock Error: {str(e)}")