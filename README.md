# Intelligent Insider Threat Detection System

This repository contains an enterprise-grade Proof-of-Concept (PoC) for a Zero-Trust Insider Threat Detection System. It leverages Unsupervised Machine Learning (Isolation Forests, One-Class SVMs, and PCA Autoencoders) to profile user behavior and automatically enforce security responses based on quantitative risk scoring.

## 1. System Architecture Diagram

```mermaid
graph TD
    A[User Endpoints / Activity Simulator] -->|Telemetry (Logins, DB, Files)| B(Security Logger & Interceptor)
    B --> C{Zero-Trust Policy Gate}
    
    C -- Blocked --> D[Access Denied / MFA Challenge]
    C -- Allowed --> E(Activity Database)
    
    E -->|Continuous Feed| F[Unsupervised ML Engine]
    
    subgraph Machine Learning Pipeline
        F1(Isolation Forest - Rare Actions)
        F2(One-Class SVM - Baseline Deviation)
        F3(PCA Autoencoder - Action Sequences)
        F1 & F2 & F3 --> F
    end
    
    F -->|Anomaly Score (0.0 - 1.0)| G(Automated Risk Scoring Engine)
    G -->|Update Base Risk| H[(PostgreSQL / SQLite Database)]
    
    G --> I{Severity Router}
    I -- Low --> J(Log Action Only)
    I -- Medium --> K(Generate SOC Alert)
    I -- High --> L(Force Immediate MFA)
    I -- Critical --> M(Lock Account & Forensic Logging)
    
    H --> N[Web UI Dashboard]
    subgraph Web Dashboards
        N1(Admin / CISO View)
        N2(Analyst Triage Queue)
        N3(User Behavioral Analytics)
        N4(Forensic Immutable Logs)
    end
    N --> N1 & N2 & N3 & N4
```

## 2. Database Schema

The system uses SQLAlchemy ORM mappings to abstract the database details (compatible with SQLite/PostgreSQL/MySQL).

### `User` Table (users)
Profiles the employee, their trust level, and authentication standards.
*   `id` (PK, int)
*   `username` (str, unique), `password_hash` (str)
*   `role` (enum: user, analyst, admin)
*   `risk_score` (float, 0.0 - 1.0)
*   `mfa_enabled` (bool), `is_locked` (bool)
*   *Relationships:* `activities`, `alerts`, `audit_logs`

### `Activity` Table (activities)
Records every singular monitored event by the user (the core ML feed).
*   `id` (PK, int)
*   `user_id` (FK, int)
*   `activity_type` (str) - e.g., 'login', 'db_query', 'file_download_large'
*   `resource`, `command`, `ip_address`, `session_duration`
*   `hour_of_day`, `is_after_hours` (Boolean Contextual Features)
*   `anomaly_score` (float, ML output), `is_anomalous` (bool)

### `Alert` Table (alerts)
Generated asynchronously when the `Anomaly Model` trips thresholds.
*   `id` (PK, int), `user_id` (FK), `activity_id` (FK)
*   `severity` (enum: Low, Medium, High, Critical)
*   `explanation` (text), `anomaly_score` (float)
*   `status` (enum: Open, Investigating, Resolved, False Positive)
*   `auto_response_taken` (bool), `auto_response_action` (str)

### `AuditLog` Table (audit_logs)
Append-only immutable event ledger. Securely hashes records to prevent tampering.
*   `id` (PK, int)
*   `actor` (str), `event_type` (str), `severity` (str)
*   `timestamp` (datetime)
*   `integrity_hash` (str, SHA-256 footprint)

## 3. Backend API Design & Workflow

The backend uses Flask Blueprints. It is conceptually strictly separated between Authentication, Activity Monitoring, ML inference, and Dashboard UIs.

1.  **POST `/user/action` (Simulated Endpoint):** User requests an action (e.g., download db).
2.  **`@zero_trust_required` (Decorator Router):** Before serving the endpoint, Flask checks `user.risk_score`.
    *   If score > `0.75`: Returns `403 Abort` and forces lockout.
    *   If score > `0.50`: Restricts access until `user.mfa_enabled` challenge is passed.
3.  **Payload intercepted by `security_logging/monitor.py`:** Logs the activity object.
4.  **Inference via `AnomalyDetector.predict()`:** The `Activity` row features are scaled via pandas, fed to the Pickled Scikit-Learn Ensemble, and a mean normalized score `0.0 to 1.0` is returned.
5.  **`assess_and_respond()` (Risk Engine):** Dynamically alters the user's base stringency and auto-enforces MFA or Lockout if the score crosses the Medium/High triggers.
6.  **`AuditLog.log()`:** Writes terminal completion event with SHA-256 hash formatting.

## 4. Machine Learning Workflow
The backend ML engine uses fully *unsupervised* profiling, meaning it does not need a database of "known bad" actions to detect threats. It simply learns what is "normal" for your organization and flags deviations.

1.  **Feature Extraction Phase (`ml/anomaly_model.py`):** Converts string commands, endpoints, and timestamps into floating numeric vectors (Time constraints, Action Booleans, Session Lengths).
2.  **Model Ensemble:**
    *   **Isolation Forest:** Extremely capable of isolating highly variant behavior vectors (e.g., executing a command never seen before in the feature space).
    *   **One-Class SVM:** Fits a strict baseline boundary encompassing the "normal" interactions cluster. Excellent for slight deviations (e.g., standard tasks at 3:00 AM).
3.  **Consensus:** The scores of the models are scaled by standard distribution and averaged out to form the 0-1 `anomaly_score`.

## 5. Security Best Practices Configured
*   **Immutable Forensics:** `AuditLog` items generate a cryptographically secure SHA-256 hash using the `json.dumps()` of standard dictionary properties. If an attacker modifies the SQLite file, `log.verify_integrity()` will fail immediately in the forensic panel.
*   **Enforced CSRF Protection:** All Post routes require `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">` validation.
*   **Zero-Trust:** Using the custom `@zero_trust_required` wrapper on routes strictly checks ML-driven Trust thresholds instead of just static role checks.
*   **Bcrypt Hashing:** Stored passwords utilize modern blowfish salting configurations.

## 6. How and Where to Demo
The project acts as a fully self-contained web package mimicking an Enterprise CISO Product.

1. Execute `flask seed` to generate realistic dummy objects, alerts, and locked/trusted users.
2. Log in as an **Admin (`admin`)**: Show the dashboard, User Behavior Analytics mapping charts, and forensics log filtering by 'Critical' tags to observe immutable ledgers.
3. Log in as a **Normal User (`jsmith`)**: Use the simulated "Terminal Console" internally on the web page to execute anomalous downloads and query datasets.
4. Switch briefly to the **Analyst (`analyst`)**: Demonstrate how the SOC Queue received instantaneous alerts and tracked the System Auto-Responses seamlessly stemming from `jsmith`'s anomalous requests.
