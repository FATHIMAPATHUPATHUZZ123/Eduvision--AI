# E-Learning Platform — Phase-by-Phase Development Plan

> **Project Overview:** A multi-role e-learning platform with three core modules — **Student**, **Instructor**, and **Admin** — supporting AI-powered features such as face recognition, course recommendations, and chatbot interaction.

---

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Backend** | Django (Python) | Server-side logic, routing, ORM, authentication, REST APIs |
| **Frontend** | Tailwind CSS | Utility-first styling, responsive UI design |
| **Database** | SQLite | Lightweight relational database for development and deployment |
| **Auth & Security** | Django Auth + Custom Middleware | Session management, role-based access control |

| **File Handling** | Django Media & FileField | Video uploads, study materials, assignment submissions |
| **Certificate Generation** | ReportLab / WeasyPrint | Programmatic PDF certificate creation |
| **Templating** | Django Templates + Tailwind | Server-rendered HTML with utility class styling |

---

## Module Summary

| Module | Role | Key Responsibility |
|---|---|---|
| Student | Learner | Enroll, learn, submit, get certified |
| Instructor | Educator | Create content, evaluate, manage exams |
| Admin | Platform Owner | Oversee users, content, complaints, system health |

---

## Phase 1 — Foundation & Authentication

**Goal:** Set up the core infrastructure and secure user access for all three roles.

### Student
- [x] Secure registration with credential-based account creation
- [ ] Login system with AI-based face recognition for identity verification
- [ ] Search history retention across sessions (persists after logout)

### Instructor
- [x] Instructor account registration and login
- [x] Profile setup and role assignment

### Admin
- [x] Admin account setup with elevated role and permissions
- [x] User management system — create, update, deactivate student and instructor accounts
- [x] Role and permission configuration across all user types

### Tech Implementation
| Task | Technology |
|---|---|
| User models and roles | Django Custom User Model (`AbstractUser`) |
| Login and registration views | Django Auth views + Django Forms |
| Role-based access control | Django Groups & Permissions |
| Face recognition at login | `face_recognition` library + OpenCV |
| Session and search history | Django Sessions + SQLite (`SearchHistory` model) |
| UI — login and registration pages | Django Templates + Tailwind CSS |
| Database tables | SQLite via Django ORM migrations |

---

## Phase 2 — Course Management & Enrollment

**Goal:** Enable instructors to build courses and students to discover and enroll in them.

### Student
- [x] Course browsing with descriptions, instructor details, and categories
- [x] Structured enrollment workflow (request → confirm → access)

### Instructor
- [x] Course creation with defined structure (modules, sections, topics)
- [x] Course editing and content update capabilities

### Admin
- [x] Course and enrollment oversight dashboard
- [x] Content approval workflow — review courses before they go live
- [x] Platform-wide course listing and status management

### Tech Implementation
| Task | Technology |
|---|---|
| Course and enrollment models | Django ORM — `Course`, `Enrollment`, `Module` models in SQLite |
| Course CRUD operations | Django Class-Based Views (CreateView, UpdateView) |
| Enrollment workflow | Django Forms + custom view logic |
| Content approval status | `status` field (`draft`, `pending`, `published`) on Course model |
| Course listing and search | Django QuerySet filtering + Tailwind-styled cards |
| Admin oversight dashboard | Django Admin panel + custom admin views |

---

## Phase 3 — Learning Materials & Progress Tracking

**Goal:** Deliver content to students and automatically track their learning progress.

### Student
- [x] Access to video lectures after enrollment
- [x] Download of study materials (notes, PDFs, attachments)
- [x] Automatic tracking of video completion (marked as "viewed" only on full watch)

### Instructor
- [x] Upload video lectures to courses
- [x] Upload supplementary study materials (notes, slides, resources)
- [x] Monitor student engagement — track who watched what and completion rates

### Admin
- [x] Monitor platform usage and content delivery performance
- [x] Ensure uploaded content meets quality standards before publishing

### Tech Implementation
| Task | Technology |
|---|---|
| Video and material upload | Django `FileField` / `VideoField` + media storage |
| File serving | Django `MEDIA_URL` + `MEDIA_ROOT` settings |
| Video completion tracking | JavaScript `ended` event → Django API endpoint → SQLite (`VideoProgress` model) |
| Progress display | Django Template rendering of progress data |
| Instructor upload forms | Django ModelForms + Tailwind styled file inputs |
| Engagement dashboard | Django ORM aggregation queries + Tailwind tables |

---

## Phase 4 — Assignments & Examinations

**Goal:** Allow instructors to assess students through assignments and online exams.

### Student
- [x] Assignment upload and submission through the platform
- [x] Attend online quizzes and tests
- [x] Receive instant, automated results after exam completion

### Instructor
- [x] Create and manage quizzes, tests, and assessments
- [x] Review and grade submitted assignments
- [x] Set exam availability, duration, and scoring rules

### Admin
- [x] Oversee all assessment activity across the platform
- [x] Ensure proper functioning of the exam module
- [x] Monitor submission records and evaluation integrity

### Tech Implementation
| Task | Technology |
|---|---|
| Assignment submission | Django `FileField` + `Submission` model in SQLite |
| Assignment grading | Instructor-facing Django form to enter grade and feedback |
| Quiz/exam models | `Exam`, `Question`, `Choice`, `StudentAnswer` models in SQLite |
| Exam timer | JavaScript countdown timer on frontend |
| Auto-evaluation | Django view logic — compare answers on form submit |
| Instant results display | Django Template + Tailwind result card |
| Exam access control | Django view decorator checking enrollment and eligibility |

---

## Phase 5 — Certification System

**Goal:** Implement the end-to-end certificate request, approval, and download flow.

### Student
- [ ] Eligibility check — all videos watched and all assignments submitted
- [ ] Certificate request submission to instructor
- [ ] Download of digitally generated certificate upon approval

### Instructor
- [ ] Review student completion status before approving requests
- [ ] Approve or reject certificate requests with reasons
- [ ] Trigger digital certificate generation on approval

### Admin
- [ ] Monitor certification activity across courses
- [ ] Audit and ensure certification integrity and proper record keeping

### Tech Implementation
| Task | Technology |
|---|---|
| Eligibility check logic | Django ORM query — verify all `VideoProgress` and `Submission` records complete |
| Certificate request model | `CertificateRequest` model with status field in SQLite |
| Approval workflow | Instructor view to approve/reject with reason |
| PDF certificate generation | ReportLab or WeasyPrint — dynamically filled with student name, course, date |
| Certificate download | Django `FileResponse` to serve generated PDF |
| Certificate record keeping | `Certificate` model storing file path and approval date in SQLite |

---

## Phase 6 — Issue Reporting & Resolution

**Goal:** Establish a structured feedback loop for reporting and fixing content problems.

### Student
- Report issues on video content — poor quality, incorrect content, technical errors
- Provide reason/description with each report

### Instructor
- View reported issues linked to their course content
- Fix or improve video lectures based on student feedback
- Resolve and close reported issues

### Admin
- View detailed reports with reasons provided by students
- Communicate with instructors to ensure timely resolution
- Track open vs resolved issues and enforce resolution timelines

### Tech Implementation
| Task | Technology |
|---|---|
| Issue report model | `IssueReport` model — fields: video, student, reason, status, timestamp in SQLite |
| Issue submission form | Django ModelForm + Tailwind modal/form UI |
| Instructor issue dashboard | Django filtered QuerySet by instructor's courses |
| Issue status update | Django view to mark issue as resolved |
| Admin report view | Django admin + custom list view with filtering |
| Communication trail | `IssueComment` model for admin-instructor thread in SQLite |

---

## Phase 7 — Reviews, Ratings & AI Recommendations

**Goal:** Enable course feedback and deliver personalized course recommendations using AI.

### Student
- Rate and review completed courses (visible to other students)
- Receive AI-powered course recommendations based on interests, enrollments, and performance

### Instructor
- View ratings and reviews on their courses
- Use feedback insights to improve content quality

### Admin
- Monitor review content for policy violations
- Ensure review system integrity

### Tech Implementation
| Task | Technology |
|---|---|
| Review and rating model | `CourseReview` model — fields: rating (1–5), comment, student, course in SQLite |
| Review submission | Django Form with star rating widget (Tailwind styled) |
| Average rating calculation | Django ORM `Avg()` aggregation |
| Recommendation engine | Scikit-learn (collaborative filtering or content-based) using SQLite enrollment and performance data |
| Recommendation display | Django Template — "Recommended for You" section with Tailwind cards |
| Review moderation | Admin view with approve/hide actions |

---

## Phase 8 — Chatbot & Query Handling

**Goal:** Provide AI-assisted support and enable instructor-student communication.

### Student
- Interact with AI chatbot for platform navigation, doubts, and general support
- Submit queries to instructors through the platform

### Instructor
- Respond to student queries directly
- Participate in chatbot integration for subject-specific support

### Admin
- Handle complaints submitted by students
- Monitor chatbot interactions for quality and accuracy
- Escalate unresolved issues to relevant instructors

### Tech Implementation
| Task | Technology |
|---|---|
| Chatbot integration | Dialogflow webhook → Django view endpoint or custom NLP model |
| Chat UI | Tailwind CSS floating chat widget with JavaScript fetch |
| Query/message model | `StudentQuery` model — fields: student, instructor, message, reply, timestamp in SQLite |
| Instructor reply view | Django form-based reply interface |
| Complaint submission | `Complaint` model linked to student + admin view in SQLite |
| Complaint management | Django admin list view with status tracking |

---

## Phase 9 — Monitoring, Analytics & Maintenance

**Goal:** Give all roles visibility into platform health, performance, and data.

### Student
- Personal learning dashboard — enrolled courses, progress, exam results, certificate status

### Instructor
- Student progress monitoring — engagement metrics, completion rates, grades

### Admin
- System monitoring — uptime, performance, security
- Report analysis — video issues, complaint trends, user activity
- Platform maintenance and scalability

### Tech Implementation
| Task | Technology |
|---|---|
| Student dashboard | Django view aggregating progress, results, certificates — Tailwind dashboard UI |
| Instructor analytics | Django ORM aggregations — completion %, avg grade per course |
| Admin system dashboard | Django Admin + custom management views |
| Activity logs | Django signals → `ActivityLog` model in SQLite |
| Performance monitoring | Django logging middleware |
| Database optimization | SQLite indexing on frequently queried fields (enrollments, progress, submissions) |
| Deployment readiness | Django `settings.py` environment split (dev/prod), static file handling via `whitenoise` |

---

## Phase Roadmap Summary

| Phase | Focus Area | Key Technologies |
|---|---|---|
| Phase 1 | Foundation & Authentication | Django Auth, face_recognition, SQLite, Tailwind |
| Phase 2 | Course Management & Enrollment | Django ORM, CBVs, Tailwind cards |
| Phase 3 | Learning Materials & Progress Tracking | Django FileField, JS video events, SQLite |
| Phase 4 | Assignments & Examinations | Django Forms, JS timer, ORM auto-eval |
| Phase 5 | Certification System | ReportLab / WeasyPrint, Django FileResponse |
| Phase 6 | Issue Reporting & Resolution | Django ModelForms, ORM filtering, SQLite |
| Phase 7 | Reviews, Ratings & AI Recommendations | Scikit-learn, ORM Avg(), Tailwind UI |
| Phase 8 | Chatbot & Query Handling | Dialogflow / NLP, Django views, Tailwind chat |
| Phase 9 | Monitoring, Analytics & Maintenance | Django Admin, ORM aggregations, logging |

---

*Document prepared for internal development planning. Each phase should be followed by testing, feedback review, and sign-off before proceeding to the next.*
