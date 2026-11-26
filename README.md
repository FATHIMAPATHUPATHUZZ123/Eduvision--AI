# Eduvision AI 🎓

**Eduvision AI** is an AI-powered online learning platform developed using Python and Django. It provides an interactive environment where students can explore courses, enroll in learning programs, attend exams, submit assignments, and track their learning progress.

The platform also provides instructors with tools to manage courses and evaluate student performance, while administrators can monitor platform activities.

## 🚀 Features

### 👨‍🎓 Student
- User registration and login.
- Face recognition-based authentication.
- Browse and enroll in courses.
- Watch educational videos.
- Track video learning progress.
- Attend online examinations.
- Submit PDF assignments.
- AI-assisted assignment evaluation.
- View grades and feedback.
- Download course completion certificates.
- Rate and review courses.
- Receive notifications.
- Get personalized course recommendations.
- FAQ chatbot assistance.

### 👨‍🏫 Instructor
- Manage courses and course content.
- Monitor student enrollments.
- Review student assignments.
- Evaluate assignments and provide feedback.
- Approve course completion certificates.

### 🛠️ Admin
- Monitor registered users.
- View courses and enrollments.
- View platform statistics and graphs.
- Monitor complaints and reports.
- Review login attempts.

## 🤖 AI Technologies

- **Face Recognition:** Used for user registration and login authentication.
- **NLP-Based Assignment Evaluation:** Uses Sentence Transformers and cosine similarity to assist in evaluating selected PDF assignments.
- **Plagiarism Similarity Checking:** Uses text similarity techniques.
- **Course Recommendation:** Rule-based recommendations using student interests, preferences, search history, and enrollments.
- **FAQ Chatbot:** Uses TF-IDF, cosine similarity, and WordNet for answering frequently asked questions.

## 💻 Technologies Used

| Category | Technologies |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS, JavaScript |
| UI Frameworks | Bootstrap, Tailwind CSS |
| Database | SQLite |
| AI / Machine Learning Libraries | Face Recognition, OpenCV, NumPy, Scikit-learn |
| NLP | Sentence Transformers, NLTK |
| PDF Processing | PyPDF2 |
| Version Control | Git, GitHub |

## 📂 Project Structure

```text
Eduvision-AI/
│
├── accounts/
├── AI/
├── courses/
├── eduvision/
├── templates/
├── static/
├── media/
├── saved_models/
│
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/FATHIMAPATHUPATHUZZ123/Eduvision--AI.git
```

### 2. Navigate to the project folder

```bash
cd Eduvision--AI
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root directory.

Add the following variables:

```env
DJANGO_SECRET_KEY=your-secret-key
DEBUG=True
RAZORPAY_KEY_ID=your-razorpay-key-id
RAZORPAY_KEY_SECRET=your-razorpay-secret
```

Replace the placeholder values with your own credentials.

**Important:** Never upload your `.env` file or secret credentials to GitHub.

### 7. Apply database migrations

```bash
python manage.py migrate
```

### 8. Create an administrator account

```bash
python manage.py createsuperuser
```

### 9. Run the development server

```bash
python manage.py runserver
```

Open your browser and visit:

http://127.0.0.1:8000/

## 🔐 Security

- Environment variables are used to store sensitive credentials.
- User authentication and role-based access control.
- Face recognition-based login authentication.
- Sensitive files and user-uploaded data are excluded from version control.

## 🎯 Project Objective

The main objective of Eduvision AI is to enhance the online learning experience through AI-assisted evaluation, face recognition authentication, personalized course recommendations, and interactive learning features.

## 👩‍💻 Developed By

**Fathima S**

MCA Project

---

⭐ If you find this project interesting, feel free to explore the repository!
