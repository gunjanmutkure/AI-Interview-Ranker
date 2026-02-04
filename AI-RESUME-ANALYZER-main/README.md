🎤 AI Interview Ranker & Resume Analyzer
AI-Powered Recruitment & Interview Simulation System
AI Interview Ranker is a Streamlit-based intelligent recruitment assistant that analyzes resumes, matches them with job descriptions, conducts an AI-driven interview, tracks candidate performance using time and confidence metrics, and generates a final interview report.
This project was developed as part of a hackathon / academic evaluation to demonstrate practical use of AI, NLP, databases, and real-time UI logic in recruitment automation.

🏆 Project Overview
	• Project Type: AI / Data Science Application
	• Domain: Recruitment Automation
	• Core Idea:
Automate resume screening and simulate a real interview experience using AI.

🚀 What This Project Does (Simple Words)
	1. User uploads a resume (PDF)
	2. User enters a job description
	3. System:
		○ Extracts resume text
		○ Matches resume with job description
		○ Generates a match score
	4. User starts an AI interview
	5. AI:
		○ Asks 8 interview questions
		○ Tracks time spent per question
		○ Evaluates answer length → confidence
	6. At the end:
		○ Shows total interview time
		○ Shows time vs question graph
		○ Generates final interview report

✨ Features Implemented (Exactly What You Built)
📄 Resume Analysis
	• Resume uploaded in PDF format
	• Text extracted using PyPDF2
	• Candidate resume content stored in session

📝 Job Description Matching
	• Resume compared with job description
	• AI generates:
		○ Skills match
		○ Experience relevance
		○ Summary explanation
	• Final match score (%) displayed

🤖 AI Interview System
	• Automatically generates 8 interview questions
	• Question types:
		○ HR
		○ Technical
		○ SQL
		○ Python
	• Questions are generated using LLM (Ollama / HuggingFace)

⏱️ Real Interview Timer
	• Timer starts per question
	• Shows:
		○ Time spent on current question
		○ Suggested time (120 seconds)
	• Tracks:
		○ Time taken for each question
		○ Total interview time

📊 Confidence Evaluation Logic
Confidence is calculated without ML (rule-based, stable):
Answer Length	Confidence
< 30 words	Low
30–120 words	Medium
> 120 words	High

📈 Analytics & Visualization
	• Matplotlib graph:
		○ X-axis → Question number
		○ Y-axis → Time spent (seconds)
	• Helps analyze interview behavior

📄 Interview Report Generation
	• Final report includes:
		○ Question number
		○ Time spent
		○ Confidence level
		○ Candidate answer
	• Downloadable as .txt file

📷 Live Interview Camera (Optional)
	• Uses Streamlit camera input
	• Adds realism to interview simulation
	• Can be turned ON / OFF

🗄️ Database Integration
	• Uses SQLite
	• Stores:
		○ Resume matching data
		○ Interview records
	• Database handled via database.py

🛠️ Tech Stack (Actual)
Layer	Technology
UI	Streamlit
Backend	Python
AI / NLP	Ollama LLM, HuggingFace / OpenAI
Database	SQLite
PDF Parsing	PyPDF2
Visualization	Matplotlib
Environment	python-dotenv

📂 Project Structure (Explained for Viva)
AI-RESUME-ANALYZER/
│
├── agents/
│   ├── resume_extractor.py   → Extracts text from PDF resume
│   ├── matcher.py            → Resume vs JD matching logic
│   ├── shortlister.py        → Final score calculation
│   ├── interview_scheduler.py→ Interview flow & questions
│
├── models/
│   └── llm_client.py         → Connects to LLM (Ollama / HF)
│
├── db/
│   └── database.py           → SQLite database operations
│
├── utils/
│   └── pdf_utils.py          → PDF helper functions
│
├── main.py                   → Complete Streamlit app logic
├── requirements.txt          → Project dependencies
├── resume_analyzer.db        → SQLite DB
└── README.md                 → Project documentation


⚙️ Installation & Run
pip install -r requirements.txt
streamlit run main.py

🧠 Why This Project Is Important
	• Shows real-world use of AI
	• Combines:
		○ NLP
		○ UI state management
		○ Timers
		○ Analytics
	• Demonstrates end-to-end system thinking
	• Interview simulation is very close to real hiring process

👥 Team Contribution
	• Gunjan Sanjay Mutkure
		○ Complete project design
		○ Full backend & frontend development
		○ AI logic, timer logic, confidence logic
		○ Database & report generation
	Other team members contributed in:
		○ Review
		○ Testing
		○ External presentation support

🔮 Future Enhancements
	• AI-based answer quality scoring
	• Star-based ranking system
	• PDF interview report
	• Facial expression analysis
	• Admin dashboard for recruiters

📌 Conclusion
This project successfully demonstrates how AI can automate recruitment tasks, reduce manual effort, and provide structured interview insights using modern Python tools.
