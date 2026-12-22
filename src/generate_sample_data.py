"""Generate the fictional sample dataset used in Week 1.

Creates ``data/jobs.csv`` (24 job posts) and ``data/candidates.csv``
(24 candidate profiles). Every record is invented for learning purposes:
companies are fictional, candidates are anonymous, and there is no real
personal data anywhere in the output.

Run from the repository root:

    python src/generate_sample_data.py
"""

import csv
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# job_id, title, company, location, experience_level, skills, description
JOBS = [
    ("JOB-001", "Junior Python Developer", "TechNova", "Lahore", "Entry",
     "python; git; sql; rest api",
     "Build and maintain Python services and REST APIs for a growing product team."),
    ("JOB-002", "Data Analyst", "DataBridge", "Karachi", "Entry",
     "sql; excel; pandas; data visualization",
     "Clean business data and build dashboards that help managers track sales."),
    ("JOB-003", "Machine Learning Intern", "AI Labs PK", "Remote", "Internship",
     "python; pandas; scikit-learn; statistics",
     "Support the ML team with data preparation and baseline classification models."),
    ("JOB-004", "Frontend Developer", "WebCraft", "Islamabad", "Entry",
     "html; css; javascript; react",
     "Turn Figma designs into responsive React pages for client websites."),
    ("JOB-005", "Backend Developer (FastAPI)", "CloudServe", "Remote", "Mid",
     "python; fastapi; postgresql; docker",
     "Design and ship FastAPI microservices backed by PostgreSQL."),
    ("JOB-006", "Business Intelligence Analyst", "InsightWorks", "Lahore", "Mid",
     "sql; power bi; excel; data modeling",
     "Model warehouse data and publish Power BI reports for operations teams."),
    ("JOB-007", "AI Engineer", "NeuralNest", "Karachi", "Mid",
     "python; machine learning; nlp; embeddings",
     "Build semantic search features using embeddings and ranking models."),
    ("JOB-008", "QA Engineer", "QualityFirst", "Faisalabad", "Entry",
     "manual testing; test cases; jira; selenium",
     "Write test cases and automate regression checks for web applications."),
    ("JOB-009", "DevOps Engineer", "InfraStack", "Remote", "Mid",
     "linux; docker; ci/cd; aws",
     "Own CI/CD pipelines and keep cloud deployments reliable."),
    ("JOB-010", "Data Scientist", "Finlytics", "Karachi", "Mid",
     "python; statistics; machine learning; sql",
     "Analyse transaction data and build fraud detection models."),
    ("JOB-011", "Mobile App Developer", "AppSprint", "Lahore", "Entry",
     "flutter; dart; rest api; git",
     "Develop cross-platform Flutter apps for retail clients."),
    ("JOB-012", "NLP Engineer", "LinguaTech", "Islamabad", "Mid",
     "python; nlp; transformers; pytorch",
     "Fine-tune transformer models for Urdu and English text classification."),
    ("JOB-013", "Database Administrator", "DataVault", "Rawalpindi", "Mid",
     "sql; postgresql; database design; backup",
     "Administer PostgreSQL databases, backups, and query performance."),
    ("JOB-014", "Junior Data Engineer", "PipelinePro", "Remote", "Entry",
     "python; sql; etl; pandas",
     "Build ETL jobs that move data from APIs into the warehouse."),
    ("JOB-015", "UI/UX Designer", "DesignDen", "Lahore", "Entry",
     "figma; ui design; prototyping; user research",
     "Design clean interfaces and test prototypes with real users."),
    ("JOB-016", "Cybersecurity Analyst", "SecureNet", "Islamabad", "Entry",
     "network security; linux; siem; incident response",
     "Monitor alerts and help investigate security incidents."),
    ("JOB-017", "Full Stack Developer", "StartupHub", "Karachi", "Mid",
     "javascript; react; node.js; mongodb",
     "Ship features end to end across a React and Node.js stack."),
    ("JOB-018", "Computer Vision Engineer", "VisionaryAI", "Lahore", "Mid",
     "python; opencv; deep learning; pytorch",
     "Build image inspection models for manufacturing quality control."),
    ("JOB-019", "Technical Support Specialist", "HelpDesk Co", "Multan", "Entry",
     "communication; troubleshooting; ticketing; windows",
     "Resolve customer technical issues by phone, chat, and email."),
    ("JOB-020", "Product Manager (Associate)", "Productly", "Remote", "Entry",
     "product roadmap; user research; analytics; communication",
     "Work with engineers and designers to prioritise the product roadmap."),
    ("JOB-021", "ML Platform Engineer", "ModelOps", "Remote", "Senior",
     "python; docker; kubernetes; mlops",
     "Run model serving infrastructure and monitoring for ML products."),
    ("JOB-022", "Excel Reporting Analyst", "TradeMetrics", "Faisalabad", "Entry",
     "excel; sql; reporting; attention to detail",
     "Prepare weekly sales and inventory reports for management."),
    ("JOB-023", "Python Automation Engineer", "AutoFlow", "Karachi", "Mid",
     "python; selenium; scripting; rest api",
     "Automate repetitive business workflows with Python scripts."),
    ("JOB-024", "Graduate Trainee - Data", "BankData", "Lahore", "Entry",
     "sql; python; excel; statistics",
     "Rotational trainee role across data, risk, and reporting teams."),
]

# candidate_id, headline, location, experience_years, education, skills, summary
CANDIDATES = [
    ("CAND-001", "CS Graduate - Python Developer", "Lahore", 1, "BS Computer Science",
     "python; git; sql; html",
     "Recent graduate who built two Flask projects and enjoys backend work."),
    ("CAND-002", "Aspiring Data Analyst", "Karachi", 1, "BS Statistics",
     "sql; excel; pandas; statistics",
     "Comfortable cleaning data in pandas and presenting findings in Excel."),
    ("CAND-003", "ML Enthusiast", "Faisalabad", 0, "BS Computer Science",
     "python; scikit-learn; pandas; machine learning",
     "Final-year student with course projects in classification and clustering."),
    ("CAND-004", "Frontend Developer", "Islamabad", 2, "BS Software Engineering",
     "html; css; javascript; react",
     "Two years building responsive marketing sites and dashboards."),
    ("CAND-005", "Backend Developer", "Remote", 3, "BS Computer Science",
     "python; fastapi; postgresql; rest api",
     "Shipped FastAPI services for a logistics startup."),
    ("CAND-006", "BI Analyst", "Lahore", 2, "BBA",
     "power bi; sql; excel; data visualization",
     "Builds Power BI dashboards for sales and inventory teams."),
    ("CAND-007", "AI Engineer", "Karachi", 3, "MS Data Science",
     "python; nlp; embeddings; machine learning",
     "Worked on semantic search for a document management product."),
    ("CAND-008", "QA Tester", "Faisalabad", 1, "BS Information Technology",
     "manual testing; test cases; jira",
     "Detail-oriented tester learning Selenium automation."),
    ("CAND-009", "DevOps Engineer", "Remote", 3, "BS Computer Engineering",
     "linux; docker; aws; ci/cd",
     "Automates deployments and monitors cloud infrastructure."),
    ("CAND-010", "Data Scientist", "Karachi", 4, "MS Statistics",
     "python; statistics; machine learning; sql",
     "Built churn and fraud models for financial services data."),
    ("CAND-011", "Flutter Developer", "Lahore", 2, "BS Software Engineering",
     "flutter; dart; git; rest api",
     "Published two Flutter apps for local retail businesses."),
    ("CAND-012", "NLP Researcher", "Islamabad", 2, "MS Computer Science",
     "python; transformers; pytorch; nlp",
     "Research on Urdu text classification with transformer models."),
    ("CAND-013", "Database Administrator", "Rawalpindi", 4, "BS Computer Science",
     "postgresql; sql; database design; linux",
     "Manages production databases and query optimisation."),
    ("CAND-014", "Junior Data Engineer", "Multan", 1, "BS Data Science",
     "python; etl; sql; pandas",
     "Built ETL pipelines from public APIs during an internship."),
    ("CAND-015", "UI/UX Designer", "Lahore", 2, "BFA Graphic Design",
     "figma; ui design; prototyping",
     "Designs mobile-first interfaces and interactive prototypes."),
    ("CAND-016", "Cybersecurity Analyst", "Islamabad", 2, "BS Cyber Security",
     "network security; linux; siem",
     "SOC analyst experienced with alert triage and reporting."),
    ("CAND-017", "Full Stack Developer", "Karachi", 3, "BS Computer Science",
     "react; node.js; mongodb; javascript",
     "Builds complete web products from database to interface."),
    ("CAND-018", "Computer Vision Engineer", "Lahore", 3, "MS Artificial Intelligence",
     "python; opencv; pytorch; deep learning",
     "Developed defect-detection models for factory images."),
    ("CAND-019", "Support Specialist", "Multan", 1, "BA",
     "communication; troubleshooting; ticketing",
     "Friendly support agent with strong problem-solving skills."),
    ("CAND-020", "Associate Product Manager", "Remote", 1, "BBA Marketing",
     "user research; analytics; communication; excel",
     "Runs user interviews and tracks product metrics."),
    ("CAND-021", "MLOps Engineer", "Remote", 5, "BS Computer Science",
     "kubernetes; docker; mlops; python",
     "Deploys and monitors ML models at scale."),
    ("CAND-022", "Reporting Analyst", "Faisalabad", 1, "BCom",
     "excel; reporting; sql; attention to detail",
     "Prepares accurate weekly reports for a trading company."),
    ("CAND-023", "Automation Engineer", "Karachi", 2, "BS Software Engineering",
     "python; selenium; scripting; git",
     "Automates browser testing and data-entry workflows."),
    ("CAND-024", "Data Trainee Candidate", "Lahore", 0, "BS Economics",
     "excel; statistics; sql; python",
     "Fresh graduate eager to start a career in data."),
]

JOB_FIELDS = ["job_id", "title", "company", "location",
              "experience_level", "skills", "description"]
CANDIDATE_FIELDS = ["candidate_id", "headline", "location",
                    "experience_years", "education", "skills", "summary"]


def write_csv(path: Path, fields: list, rows: list) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(fields)
        writer.writerows(rows)
    print(f"Wrote {len(rows)} records to {path}")


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    write_csv(DATA_DIR / "jobs.csv", JOB_FIELDS, JOBS)
    write_csv(DATA_DIR / "candidates.csv", CANDIDATE_FIELDS, CANDIDATES)


if __name__ == "__main__":
    main()
