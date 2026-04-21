from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def create_resume():
    c = canvas.Canvas("sample_resume.pdf", pagesize=letter)
    width, height = letter

    # Name and Title
    c.setFont("Helvetica-Bold", 20)
    c.drawString(200, 750, "Sarah Johnson")

    c.setFont("Helvetica", 12)
    c.drawString(180, 730, "Senior Machine Learning Engineer")
    c.drawString(200, 715, "sarah.johnson@email.com")

    # Line
    c.line(50, 705, 560, 705)

    # Summary
    c.setFont("Helvetica-Bold", 13)
    c.drawString(50, 688, "Summary")
    c.setFont("Helvetica", 11)
    c.drawString(50, 672, "Machine Learning Engineer with 7 years of experience building")
    c.drawString(50, 658, "scalable AI systems. Expert in Python, TensorFlow, and AWS.")

    # Line
    c.line(50, 645, 560, 645)

    # Experience
    c.setFont("Helvetica-Bold", 13)
    c.drawString(50, 628, "Experience")

    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, 612, "Machine Learning Engineer — Netflix, San Francisco")
    c.setFont("Helvetica", 11)
    c.drawString(50, 597, "2020 - Present")
    c.drawString(50, 582, "- Built recommendation systems using deep learning and NLP")
    c.drawString(50, 567, "- Led a team of 8 engineers delivering projects worth 5 million dollars")
    c.drawString(50, 552, "- Deployed models on AWS SageMaker and optimized for scale")

    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, 532, "Data Scientist — Uber, New York")
    c.setFont("Helvetica", 11)
    c.drawString(50, 517, "2017 - 2020")
    c.drawString(50, 502, "- Developed machine learning models for pricing optimization")
    c.drawString(50, 487, "- Used Python, Spark, and TensorFlow for large scale data processing")

    # Line
    c.line(50, 472, 560, 472)

    # Education
    c.setFont("Helvetica-Bold", 13)
    c.drawString(50, 455, "Education")
    c.setFont("Helvetica", 11)
    c.drawString(50, 439, "Masters in Computer Science — MIT, 2017")
    c.drawString(50, 424, "Bachelors in Mathematics — UCLA, 2015")

    # Line
    c.line(50, 410, 560, 410)

    # Skills
    c.setFont("Helvetica-Bold", 13)
    c.drawString(50, 393, "Skills")
    c.setFont("Helvetica", 11)
    c.drawString(50, 377, "Python, TensorFlow, PyTorch, AWS, SageMaker, NLP, Deep Learning,")
    c.drawString(50, 362, "Machine Learning, Spark, SQL, Docker, Kubernetes, Leadership")

    c.save()
    print("✅ sample_resume.pdf created successfully!")

create_resume()