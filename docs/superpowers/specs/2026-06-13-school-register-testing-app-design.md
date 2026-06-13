# School Register Testing Application - Design Specification

**Date:** 2026-06-13  
**Project:** School Register for Testing  
**Purpose:** Playwright testing training application with intentional bugs

## Overview

This application is a training tool for learning Playwright testing. It simulates a school register system with role-based access control and contains intentional bugs (both frontend and backend) that testers will discover and write tests for.

**Key Characteristics:**
- Realistic enough to be interesting
- Clear bug categories that teach specific testing concepts
- Two versions: bugged and fixed (separate Docker images)
- Bug catalog with difficulty levels for progressive learning

---

## Section 1: Architecture & Project Structure

### Repository Layout

```
school_register_for_testing/
├── backend/              # FastAPI application
│   ├── app/
│   │   ├── main.py      # FastAPI app entry point
│   │   ├── models.py    # SQLAlchemy models
│   │   ├── schemas.py   # Pydantic schemas for API
│   │   ├── auth.py      # Authentication logic
│   │   ├── routers/     # API endpoints by domain
│   │   │   ├── students.py
│   │   │   ├── classes.py
│   │   │   ├── grades.py
│   │   │   ├── attendance.py
│   │   │   ├── homework.py
│   │   │   └── notes.py
│   │   └── database.py  # DB connection
│   ├── seed/            # Data seeding scripts
│   │   └── seed_data.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/            # React application
│   ├── src/
│   │   ├── components/  # Reusable UI components
│   │   ├── pages/       # Page-level components
│   │   ├── services/    # API client
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   ├── vite.config.js
│   └── Dockerfile
├── docs/
│   ├── API.md          # API documentation
│   └── INSTRUCTOR_GUIDE.md  # Bug catalog (hidden from testers)
├── docker-compose.yml
└── README.md           # Setup instructions, minimal info
```

### Docker Setup

**Three containers:**
- **backend**: FastAPI on port 8000
- **frontend**: Vite dev server on port 5173
- **mysql**: MySQL 8.0 on port 3306

**Environment Variables:**
- `VERSION=fixed|bugged` - Controls which Docker image tag to use
- `SEED_SIZE=small|medium|large` - Controls seed data generation

**Docker image tags:**
- `school-register-backend:fixed` and `school-register-backend:bugged`
- `school-register-frontend:fixed` and `school-register-frontend:bugged`

### Branching Strategy

- **main branch** = fixed version (clean, correct implementation)
- **bugged branch** = contains intentional bugs
- Students clone and checkout the branch they need
- Bug catalog references commit hashes where bugs were introduced

**Workflow:**
1. Develop complete, correct implementation on `main` branch
2. Create `bugged` branch from `main`
3. Introduce bugs one commit at a time on `bugged` branch
4. Each bug commit message: "Bug XXX-YY: [brief description]"
5. Document in INSTRUCTOR_GUIDE.md with commit hashes

**Benefits of Git Branch Approach:**
- Easy to compare versions (`git diff main bugged`)
- Single source of truth for documentation
- Simpler for students to clone and use
- Bug catalog can reference specific commits/diffs
- Great for teaching code review skills

---

## Section 2: Data Model & Relationships

### Core Entities

**User** (authentication base)
- `id` (Primary Key)
- `username` (unique)
- `password_hash`
- `role` (enum: admin/teacher/parent)

Role determines permissions across the application.

**Student**
- `id` (Primary Key)
- `first_name`
- `last_name`
- `class_id` (Foreign Key to Class)

Belongs to one Class.

**Parent**
- `id` (Primary Key)
- `user_id` (Foreign Key to User)

**Parent-Student Relationship** (many-to-many)
- A parent can have multiple children
- Join table: `parent_student` with `parent_id` and `student_id`

**Teacher**
- `id` (Primary Key)
- `user_id` (Foreign Key to User)

**Class**
- `id` (Primary Key)
- `name` (e.g., "Class 3A")
- `year` (e.g., 2026)

Has many Students.

**Subject**
- `id` (Primary Key)
- `name` (e.g., "Math", "English", "Science")

**ClassSubject** (assignment table)
- `id` (Primary Key)
- `class_id` (Foreign Key to Class)
- `subject_id` (Foreign Key to Subject)
- `teacher_id` (Foreign Key to Teacher)

Maps which teacher teaches which subject to which class. This is the authorization boundary for teachers.

**Grade**
- `id` (Primary Key)
- `student_id` (Foreign Key to Student)
- `class_subject_id` (Foreign Key to ClassSubject)
- `value` (string: e.g., "A", "B+", or numeric like "95")
- `date` (date)

Links student to specific subject in specific class.

**Attendance**
- `id` (Primary Key)
- `student_id` (Foreign Key to Student)
- `class_id` (Foreign Key to Class)
- `date` (date)
- `status` (enum: present/absent/late)

**Homework**
- `id` (Primary Key)
- `class_subject_id` (Foreign Key to ClassSubject)
- `title`
- `description` (text)
- `due_date` (date)

Assigned to a class for a specific subject.

**Note**
- `id` (Primary Key)
- `student_id` (Foreign Key to Student)
- `teacher_id` (Foreign Key to Teacher)
- `content` (text)
- `date` (date)

Teacher notes about individual students.

### Key Authorization Rules

**Admin:**
- Full access to all endpoints
- Can create, read, update, delete all entities

**Teacher:**
- Can only access/modify data for ClassSubjects they're assigned to
- Can add/modify: Grades, Attendance, Homework, Notes
- Read access to: Students in their classes, Class details, Subject details
- Cannot: Create/delete students, create/delete classes

**Parent:**
- Read-only permissions
- Can only view data for their own children (linked via Parent-Student relationship)
- Can view: Grades, Attendance, Homework for their children
- Cannot: Modify anything, view other students' data

---

## Section 3: Backend API Design

### Technology Stack

- **FastAPI** with uvicorn server
- **SQLAlchemy ORM** for database operations
- **Pydantic** for request/response validation
- **Basic Auth** with SHA-256 hashing (simple, not production-grade)
- **MySQL connector** (pymysql or mysqlclient)

### Authentication Flow

- HTTP Basic Auth headers on all endpoints (except health check)
- Middleware extracts credentials from `Authorization` header
- Validates username/password against User table
- Returns 401 if invalid credentials
- Attaches user context (user object with role) to request if valid
- Subsequent authorization checks use the attached user context

### API Structure (RESTful)

**Authentication:**
- `GET /api/auth/me` - Get current user info (username, role)

**Students:**
- `GET /api/students` - List students (filtered by role permissions)
- `GET /api/students/{id}` - Get student details
- `POST /api/students` - Create student (admin only)
- `PUT /api/students/{id}` - Update student (admin only)
- `DELETE /api/students/{id}` - Delete student (admin only)

**Classes:**
- `GET /api/classes` - List classes
- `GET /api/classes/{id}` - Get class with students
- `POST /api/classes` - Create class (admin only)
- `PUT /api/classes/{id}` - Update class (admin only)
- `DELETE /api/classes/{id}` - Delete class (admin only)

**Subjects:**
- `GET /api/subjects` - List all subjects
- `GET /api/subjects/{id}` - Get subject details
- `POST /api/subjects` - Create subject (admin only)

**ClassSubjects (Teacher Assignments):**
- `GET /api/class-subjects` - List assignments (filtered by role)
- `POST /api/class-subjects` - Assign teacher to class+subject (admin only)
- `DELETE /api/class-subjects/{id}` - Remove assignment (admin only)

**Grades:**
- `GET /api/grades?student_id=X&class_id=Y` - List grades (role-filtered)
- `GET /api/grades/{id}` - Get specific grade
- `POST /api/grades` - Add grade (teacher for their classes, admin)
- `PUT /api/grades/{id}` - Update grade (teacher for their classes, admin)
- `DELETE /api/grades/{id}` - Delete grade (admin only - bugged version allows teachers/parents)

**Attendance:**
- `GET /api/attendance?student_id=X&class_id=Y&date=YYYY-MM-DD` - List attendance records
- `POST /api/attendance` - Mark attendance (teacher for their classes, admin)
- `PUT /api/attendance/{id}` - Update attendance (teacher for their classes, admin)
- `DELETE /api/attendance/{id}` - Delete attendance (admin only)

**Homework:**
- `GET /api/homework?class_subject_id=X` - List homework assignments
- `GET /api/homework/{id}` - Get homework details
- `POST /api/homework` - Create homework (teacher for their class-subjects, admin)
- `PUT /api/homework/{id}` - Update homework (teacher for their class-subjects, admin)
- `DELETE /api/homework/{id}` - Delete homework (admin only)

**Notes:**
- `GET /api/notes?student_id=X` - List notes for a student (role-filtered)
- `POST /api/notes` - Add note (teacher for students in their classes, admin)
- `PUT /api/notes/{id}` - Update note (teacher who created it, admin)
- `DELETE /api/notes/{id}` - Delete note (admin only)

### Error Handling

**Status Codes:**
- `200 OK` - Successful request
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid input data
- `401 Unauthorized` - Authentication failed (invalid credentials)
- `403 Forbidden` - Authorization failed (valid user, insufficient permissions)
- `404 Not Found` - Resource doesn't exist
- `422 Unprocessable Entity` - Validation errors (Pydantic validation failures)
- `500 Internal Server Error` - Unexpected server error

**Response Format:**

Success:
```json
{
  "data": { ... },
  "error": null
}
```

Error:
```json
{
  "data": null,
  "error": {
    "message": "Human-readable error message",
    "code": "ERROR_CODE"
  }
}
```

### Authorization Implementation

Each protected endpoint includes authorization logic:
1. Extract current user from request context
2. Check role-based permissions
3. For teacher role: verify ClassSubject assignment
4. For parent role: verify student relationship
5. Return 403 if authorization fails

---

## Section 4: Frontend UI Design

### Technology Stack

- **React 18** with Vite
- **React Router** for navigation
- **CSS Modules** for component styling
- **Fetch API** for backend calls (wrapped in service layer)

### Page Structure (Hybrid SPA)

**Login Page** (`/login`)
- Simple form: username + password
- Stores credentials in sessionStorage for Basic Auth headers
- Redirects to role-appropriate dashboard on success
- Shows error message on authentication failure

**Dashboard** (`/dashboard`)
- Role-specific landing page
- **Admin**: Links to manage all entities (students, classes, teachers, subjects)
- **Teacher**: Shows assigned classes, quick actions for grades/attendance
- **Parent**: Shows children's summary info (recent grades, attendance)

**Main Views:**
- `/students` - Student list/detail (filterable by class)
- `/classes` - Class list with subject assignments
- `/grades` - Grade management (table view, filterable by student/class/subject)
- `/attendance` - Attendance tracking (calendar/list view)
- `/homework` - Homework list for classes
- `/notes` - Student notes (teacher view)

### Component Structure

**Shared Components:**
- `Button` - Reusable button with variants (primary, secondary, danger)
- `Table` - Data table with sorting/filtering
- `Form` - Form wrapper with validation display
- `Input` - Text input with label and error display
- `Select` - Dropdown select
- `Modal` - Modal dialog
- `NavBar` - Navigation bar with role-based menu items
- `LoadingSpinner` - Loading indicator

**Page-Specific Components:**
- Located in `/src/pages/`
- Each page has its own component (e.g., `GradesPage`, `StudentsPage`)
- Role-based rendering: show/hide actions based on user role

### State Management

- **React Context** for auth state (current user, role, credentials)
- **Component-level state** for forms and UI interactions
- No complex state library needed for this scope

### Styling Approach

- **CSS Modules** for scoped component styles
- **Simple color scheme**: Neutral background with accent colors for actions
- **Clean forms and data tables**: Clear labels, consistent spacing
- **Basic loading states**: Spinners during async operations
- **Error messages**: User-friendly error display (not just console logs)
- **Responsive layout**: Works on desktop, acceptable on tablet

### Navigation Flow

1. User lands on `/login`
2. After successful login, redirect to `/dashboard`
3. Dashboard shows role-specific navigation
4. Users can navigate between main views via NavBar
5. Logout clears sessionStorage and redirects to `/login`

### API Service Layer

Located in `/src/services/api.js`:
- Wraps fetch calls to backend
- Adds Basic Auth headers from sessionStorage
- Handles common error responses (401, 403, 404)
- Provides typed methods for each API endpoint
- Example: `getStudents()`, `createGrade(data)`, `updateAttendance(id, data)`

---

## Section 5: Bug Implementation Strategy

### Bug Categories & Examples (8-12 total bugs)

**Beginner Level (3-4 bugs):**

1. **UI-01: Parent Edit Button Visible**
   - Parent role can see "Edit" button on grades page
   - Button should be hidden for parent role
   - Easy to spot in UI, simple DOM check test

2. **UI-02: Form Validation Missing**
   - Homework creation form accepts empty title
   - Should require title before submission
   - Basic form validation test

3. **API-01: Missing Authentication Check**
   - GET `/api/students/{id}` endpoint doesn't verify authentication
   - Should return 401 for unauthenticated requests
   - Tests API security basics

4. **UI-03: Success Message Persists**
   - Success message doesn't clear after adding attendance
   - Should clear when navigating away or after timeout
   - Tests UI state management

**Intermediate Level (3-4 bugs):**

1. **API-02: Teacher Authorization Bypass**
   - Teacher can access grades for classes they don't teach
   - Should return 403 for unauthorized class access
   - Tests role-based authorization logic

2. **UI-04: Class Dropdown Broken**
   - Teacher can't switch between assigned classes in dropdown
   - Dropdown state doesn't update properly
   - Tests React state handling

3. **API-03: Duplicate Name Constraint**
   - Database rejects students with same first_name + last_name
   - Should allow duplicate names (different students can share names)
   - Tests realistic data constraints

4. **UI-05: Future Date Allowed**
   - Attendance date picker allows selecting future dates
   - Should restrict to past and present dates only
   - Tests input validation edge cases

**Advanced Level (2-4 bugs):**

1. **API-04: Parent Delete Permission**
   - Parent user can DELETE grades via API despite frontend hiding button
   - API should return 403 for parent role on DELETE
   - Tests frontend vs backend security (critical concept)

2. **API-05: Race Condition**
   - Creating multiple grades simultaneously causes data corruption
   - Should handle concurrent requests properly
   - Tests advanced API behavior

3. **UI-06: Filter State Leak**
   - Grade filtering by class doesn't reset when switching students
   - Shows incorrect filtered results
   - Tests complex UI state interactions

4. **API-06: Cross-Class Attendance Modification**
   - Teacher can modify attendance for students not in their classes
   - Should verify student belongs to teacher's assigned class
   - Tests multi-level authorization logic

### Bug Implementation Approach

1. Develop complete, correct implementation on `main` branch
2. Create `bugged` branch from `main`
3. Introduce bugs one commit at a time on `bugged` branch
4. Each commit message format: `Bug XXX-YY: [brief description]`
5. Keep bugs realistic - avoid contrived scenarios
6. Ensure each bug is discoverable through testing

### Instructor Guide Structure

Located in `docs/INSTRUCTOR_GUIDE.md`:

```markdown
# Bug Catalog - Instructor Guide

**WARNING: Contains spoilers for testing exercises. For instructors only.**

## Overview
This document catalogs all intentional bugs in the bugged version of the application.
Each bug is designed to teach specific testing concepts and techniques.

## Beginner Bugs

### UI-01: Parent Edit Button Visible
- **Difficulty**: Beginner
- **Location**: `frontend/src/pages/Grades.jsx:45`
- **Type**: Frontend / Role-based rendering
- **Issue**: Edit button renders for all roles instead of checking user role
- **Expected Behavior**: Button should only render for admin and teacher roles
- **Actual Behavior**: Button visible to parent users
- **Commit**: [hash]
- **Test Hints**: 
  - Log in as parent user
  - Navigate to grades page
  - Check DOM for presence of edit button
  - Button should not exist in DOM for parent role

[... similar structure for each bug ...]
```

Each bug entry includes:
- Difficulty level and type
- Exact file location (file:line)
- Clear description of expected vs actual behavior
- Commit hash for reference
- Test hints (what to verify, not exact test code)
- Related bugs (if any)

### Progressive Learning Path

**Week 1 (Beginners):** UI-01, UI-02, API-01  
Focus on basic DOM checks, form validation, and simple API authentication.

**Week 2 (Intermediate):** UI-03, API-02, UI-04  
Introduce authorization logic, state management, and more complex scenarios.

**Week 3 (Advanced):** API-03, UI-05, API-04  
Cover edge cases, security concerns, and frontend/backend security gaps.

**Week 4 (Advanced):** API-05, API-06, UI-06  
Tackle race conditions, complex authorization, and advanced state bugs.

---

## Section 6: Docker & Environment Configuration

### Docker Compose Setup

```yaml
version: '3.8'

services:
  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: rootpass
      MYSQL_DATABASE: school_register
      MYSQL_USER: school_user
      MYSQL_PASSWORD: school_pass
    volumes:
      - mysql_data:/var/lib/mysql
    ports:
      - "3306:3306"
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]
      timeout: 5s
      retries: 10

  backend:
    build: ./backend
    image: school-register-backend:${VERSION:-fixed}
    environment:
      DATABASE_URL: mysql+pymysql://school_user:school_pass@mysql:3306/school_register
      SEED_SIZE: ${SEED_SIZE:-small}
    ports:
      - "8000:8000"
    depends_on:
      mysql:
        condition: service_healthy
    command: >
      sh -c "python seed/seed_data.py && uvicorn app.main:app --host 0.0.0.0 --port 8000"

  frontend:
    build: ./frontend
    image: school-register-frontend:${VERSION:-fixed}
    environment:
      VITE_API_URL: http://localhost:8000
    ports:
      - "5173:5173"
    depends_on:
      - backend
    command: npm run dev -- --host

volumes:
  mysql_data:
```

### Environment Variables

**VERSION** (fixed | bugged)
- Controls which Docker image tag to use
- Default: `fixed`
- Usage: `VERSION=bugged docker-compose up`

**SEED_SIZE** (small | medium | large)
- Controls seed data generation
- Default: `small`
- Details:
  - **small**: 2 classes, 10 students, 2 teachers, 2 parents, basic grades/attendance
  - **medium**: 4 classes, 30 students, 5 teachers, 4 parents, semester of data
  - **large**: 8 classes, 60 students, 10 teachers, 8 parents, full year of data

### Seed Data Script

Located in `backend/seed/seed_data.py`:

**Behavior:**
- Runs on backend startup (before uvicorn)
- Reads `SEED_SIZE` environment variable
- Creates predefined users with known credentials
- Generates realistic but predictable test data
- Idempotent: checks if data exists, skips if already seeded
- Logs seeding progress to stdout

**Predefined Users:**
- Admin: `admin` / `admin123`
- Teachers: `teacher1` / `pass123`, `teacher2` / `pass123`, etc.
- Parents: `parent1` / `pass123`, `parent2` / `pass123`, etc.

**Data Generation:**
- Students with realistic names
- Clear teacher-to-class-subject assignments
- Clear parent-to-student relationships
- Grades distributed across students and subjects
- Attendance records for past dates
- Homework assignments with due dates
- Teacher notes for some students

### Usage Commands

**Run fixed version with small dataset:**
```bash
VERSION=fixed SEED_SIZE=small docker-compose up
```

**Run bugged version with medium dataset:**
```bash
VERSION=bugged SEED_SIZE=medium docker-compose up
```

**Build specific version:**
```bash
docker-compose build --build-arg VERSION=bugged
```

**Stop and clean up:**
```bash
docker-compose down -v  # -v removes volumes (database data)
```

### Dockerfile Structure

**Backend Dockerfile:**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Frontend Dockerfile:**
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json .
RUN npm install
COPY . .
EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host"]
```

---

## Section 7: Testing & Documentation

### API Documentation (docs/API.md)

**Structure:**
Organized by resource with clear examples for each endpoint.

**Format for each endpoint:**
- HTTP method and path
- Required authentication/authorization
- Request parameters (query params, path params)
- Request body example (JSON)
- Response example (success case)
- Error response examples (401, 403, 404, etc.)

**Example Entry:**

### POST /api/grades

**Authentication**: Required (Basic Auth)  
**Authorization**: Admin or Teacher (for their assigned classes only)

**Request Body:**
```json
{
  "student_id": 1,
  "class_subject_id": 5,
  "value": "A",
  "date": "2026-06-13"
}
```

**Success Response (201):**
```json
{
  "data": {
    "id": 42,
    "student_id": 1,
    "class_subject_id": 5,
    "value": "A",
    "date": "2026-06-13"
  },
  "error": null
}
```

**Error Responses:**
- 401: Invalid credentials
- 403: Teacher not assigned to this class
- 422: Invalid request data

### README.md (Student-Facing)

**Contents:**
1. **Project Overview**
   - What this application is
   - Purpose: Playwright testing training
   - Not for production use

2. **Quick Start**
   ```bash
   # Clone the repository
   git clone <repo-url>
   cd school_register_for_testing
   
   # Run fixed version
   VERSION=fixed SEED_SIZE=small docker-compose up
   
   # Run bugged version (for testing practice)
   VERSION=bugged SEED_SIZE=medium docker-compose up
   ```

3. **Default Credentials**
   - Admin: `admin` / `admin123`
   - Teacher 1: `teacher1` / `pass123`
   - Teacher 2: `teacher2` / `pass123`
   - Parent 1: `parent1` / `pass123`
   - Parent 2: `parent2` / `pass123`

4. **Accessing the Application**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Documentation: See docs/API.md

5. **Available Seed Data Sizes**
   - small, medium, large (see Docker section for details)

6. **No Bug Spoilers**
   - Intentionally omits any mention of specific bugs
   - Discovery-based learning approach

### INSTRUCTOR_GUIDE.md (Hidden from Students)

**Location:** `docs/INSTRUCTOR_GUIDE.md`

**Contents:**
1. **Warning Header**
   - Clear indication this contains spoilers
   - For instructors only

2. **Complete Bug Catalog**
   - Each bug with detailed information (see Section 5)
   - Organized by difficulty level
   - Test hints for each bug

3. **Progressive Curriculum Suggestions**
   - Week-by-week bug progression
   - Which bugs to assign together
   - Learning objectives for each bug

4. **Expected Test Coverage Areas**
   - Authentication testing
   - Authorization testing (role-based access)
   - Form validation
   - API endpoint testing
   - UI state management
   - Race conditions and edge cases
   - Security testing (frontend vs backend)

5. **Teaching Notes**
   - Common pitfalls students encounter
   - Discussion points for each bug
   - Real-world analogies

### Seed Data Credentials Mapping

**Teachers to Classes:**
- teacher1: Teaches Math to Class 3A, Science to Class 3B
- teacher2: Teaches English to Class 3A, Math to Class 4A

**Parents to Students:**
- parent1: Children are "John Smith" (Class 3A) and "Jane Smith" (Class 3B)
- parent2: Children are "Alice Johnson" (Class 3A)

Clear, documented, predictable relationships for easy test data setup.

### Error Handling Patterns

**Backend:**
- Structured error responses with clear messages
- Consistent error codes
- Proper HTTP status codes
- Detailed validation error messages from Pydantic

**Frontend:**
- User-friendly error display (not just console logs)
- Error messages shown in UI near relevant components
- Network errors handled gracefully ("Unable to connect to server")
- Loading states for all async operations
- Form validation feedback inline

