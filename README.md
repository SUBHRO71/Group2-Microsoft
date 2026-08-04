# Campus Event Management System

## Overview
A university organizes various campus events—such as technical workshops, hackathons, placement sessions, club activities, and cultural programmes—that vary in duration, expected participation, venue requirements, and organizational needs. 

Currently, events are coordinated through messages, spreadsheets, and informal communication. As volume grows, the university faces conflicting venue requests, venues selected without considering suitability or capacity, limited visibility into request status, delays in reviewing and confirming events, venues remaining unavailable after cancellations, temporary unavailability due to maintenance or renovation, and different stakeholders requiring different information and capabilities.

This project is a working prototype of a Campus Event Management System built to address these challenges. The solution supports a meaningful campus event lifecycle, from an initial request to an appropriate outcome, with consistent business rules and workflows.

---

## Business Conditions & Workflows
The system operates based on the following foundational business conditions:

1. **Event Definition:** An event is associated with a defined start date-time, end date-time, and venue.
2. **Venue Availability:** A venue must not be committed to overlapping active event requests or confirmed events.
3. **Conflict Prevention:** A conflicting request must be prevented before it is submitted.
4. **Operational Restrictions:** A venue may be unavailable because of maintenance, renovation, or another operational restriction.
5. **Approval Process:** A successfully submitted event request must pass through a review process before it becomes a confirmed event.
6. **Rejection Handling:** A rejected request is considered closed. Rejecting an event request releases the associated venue commitment so the venue becomes available for another valid request during that period. To submit revised event information, the requester must create a new request.
7. **Cancellations:** An appropriate end user must be able to cancel a confirmed event. Cancelling an event must release the associated venue commitment.
8. **No Partial Bookings:** Partial bookings, split bookings, and automatic alternative venue suggestions are not required.
9. **Clear Communication:** If the selected venue cannot satisfy the request, the request must not proceed, and the system communicates the reason clearly.

---

## Initial Campus Data
The system is pre-loaded with the following initial venue data:

| Venue | Type | Capacity | Current Information |
| :--- | :--- | :--- | :--- |
| **Seminar Hall A** | Seminar Hall | 120 | Confirmed event on 4 Aug 2026, 10:00-12:00 |
| **Main Auditorium** | Auditorium | 500 | Available |
| **Conference Room C** | Conference Room | 40 | Blocked for renovation on 4 Aug 2026, 09:00-18:00 |
| **Central Amphitheatre** | Open Venue | 300 | Available |
| **Innovation Lab** | Computer Lab | 60 | Confirmed event on 6 Aug 2026, 14:00-17:00 |

*Note: Data persistence is managed via lightweight local approaches (e.g., in-memory, local files, JSON, CSV, or SQLite).*

---

## Backend & Business Logic

The backend logic handles CSV operations and enforces all business rules to ensure system integrity.

### Validation Functions
- `validate_time(start, end)`: Checks that the start time is strictly before the end time.
- `venue_exists(venue_name)`: Verifies the requested venue exists in the system.
- `check_capacity(venue_name, attendees)`: Compares the venue capacity against expected participants (Venue Capacity >= Expected Participants).
- `check_maintenance(venue_name, start, end)`: Returns True if the venue is under maintenance during the requested time, otherwise False.
- `check_booking_conflict(venue_name, start, end)`: Checks for conflicts with both **Confirmed Events** and **Pending Requests**, as pending requests also reserve the venue.

### Workflow Functions
- **Submit Request:** `submit_request(title, organizer, venue, attendees, start, end)`
  - Flow: validate_time &rarr; venue_exists &rarr; capacity &rarr; maintenance &rarr; conflict &rarr; save request &rarr; Status = Pending
- **Approve Request:** `approve_request(request_id)`
  - Flow: Find Pending Request &rarr; Create Confirmed Event &rarr; Update Request Status = Approved
- **Reject Request:** `reject_request(request_id)`
  - Status = Rejected. Since only Pending requests reserve venues, rejecting automatically frees the slot.
- **Cancel Event:** `cancel_event(event_id)`
  - Event Status &rarr; Cancelled. The venue becomes available.

### Venue Availability & Status
- **Get Available Venues:** `get_available_venues(start, end, attendees)`
  - Returns all venues satisfying: Capacity, No maintenance, and No conflict.
- **Get Venue Status:** `get_venue_status(venue_name)`
  - Returns: Available, Occupied, or Under Maintenance.

### Dashboard
- `dashboard_stats()`: Returns system-wide statistics (e.g., pending, approved, cancelled, available, maintenance counts).

---

## Project Structure

```text
Campus-Event-Management/
│
├── app.py                      # Streamlit entry point
├── requirements.txt
├── README.md
│
├── data/                       # CSV files
│   ├── venues.csv
│   ├── requests.csv
│   ├── events.csv
│   └── maintenance.csv
│
├── pages/                      # Streamlit pages
│   ├── dashboard.py
│   ├── user.py
│   ├── admin.py
│   ├── venue_status.py
│   └── maintenance.py
│
├── backend/                    # Business Logic
│   ├── __init__.py
│   ├── event_service.py
│   ├── validation.py
│   ├── venue_service.py
│   └── dashboard_service.py
│
├── storage/                    # CSV Operations
│   ├── __init__.py
│   ├── venue_storage.py
│   ├── request_storage.py
│   ├── event_storage.py
│   └── maintenance_storage.py
│
├── models/                     # Data Models (optional)
│   ├── event.py
│   ├── request.py
│   └── venue.py
│
└── utils/
    ├── constants.py
    ├── helpers.py
    └── datetime_utils.py
```

---

## Technical Constraints & Scope
- **Time Limit:** 90 minutes to complete.
- **Technology Stack:** Locally runnable prototype with a UI (Streamlit). Python is the preferred language. Persistence is managed via CSV files.
- **Restrictions:** No cloud deployment, external APIs, paid services, complex infrastructure, or access to university production systems.
- **Authentication:** Optional. (If implemented, reasons for prioritization are documented).
- **Collaboration:** Meaningful and incremental collaboration reflected in a shared GitHub repository.

---

## Deliverables
1. **Working Prototype:** A locally runnable application demonstrating a meaningful event management lifecycle with connected workflows, consistent handling of states, business validations, and conflict handling.
2. **GitHub Repository:** Contains source code, run instructions (prerequisites, startup, setup), documented assumptions, scope prioritized, features excluded, important trade-offs, and known limitations.
3. **Two-Slide Consulting Pitch:**
   - *Slide 1 (Problem Understanding):* Stakeholders/personas, workflows prioritized, business rules, assumptions, and scope selected.
   - *Slide 2 (Solution & Engineering Decisions):* High-level approach, design decisions, trade-offs, testing validation, known limitations, and next steps.
4. **Final Demonstration:** Covering the business problem, stakeholders, the working app, successful end-to-end scenarios, invalid/conflict handling, design choices, and team member contributions.

---

## AI Usage Policy
This is an open-book, AI-assisted software engineering challenge. Use of AI tools (GitHub Copilot, Copilot Chat, Claude, GPT-based models) is permitted and encouraged. However, the team remains fully responsible for understanding the problem, identifying requirements, choosing the design, validating generated code, and explaining every submitted artefact.

---

## Evaluation Criteria
- **Problem Understanding (20%):** Identification of stakeholders, workflows, business rules, and scope.
- **Implementation & Completeness (20%):** Functional workflows, well-structured and explainable code.
- **AI Usage (20%):** Effective leveraging of AI for design, code, iteration, and validation.
- **Collaboration & Communication (20%):** Team collaboration and clarity of the consulting pitch.
- **Quiz (20%):** Hackathon quiz conducted earlier.

---

## Bonus Feature
Once core functionalities operate flawlessly, an additional capability (such as notifications, analytics, calendar integration, or smart suggestions) may be implemented to genuinely enhance the system for a campus community.
