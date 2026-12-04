-- seed.sql - development seed data for the AI Support Desk.
--
-- All dates are relative to the moment the database is initialized, so the
-- scenarios stay "fresh" whenever you reset the database:
--   * Rahul has completed Java (100%) but has no certificate yet.
--   * Priya's Spring Boot access expired 3 days ago.
--   * Aman bought DevOps 4 days ago.
--   * There are open/in-progress tickets for the support queue.
--
-- Every seeded account uses the password: password123
-- (bcrypt hash below; never store plain passwords in a real database).

-- ---------------------------------------------------------------------------
-- Users
-- ---------------------------------------------------------------------------
INSERT INTO users (name, email, password_hash, role, scopes) VALUES
    ('Rahul Sharma', 'rahul@learner.com',
     '$2b$12$cfBbpuLyTRXxsRfDA7Jfu.6v/jw8YNDzL70xADWnVOdU676FUnNMu', 'learner', NULL),
    ('Priya Patel', 'priya@learner.com',
     '$2b$12$cfBbpuLyTRXxsRfDA7Jfu.6v/jw8YNDzL70xADWnVOdU676FUnNMu', 'learner', NULL),
    ('Aman Verma', 'aman@learner.com',
     '$2b$12$cfBbpuLyTRXxsRfDA7Jfu.6v/jw8YNDzL70xADWnVOdU676FUnNMu', 'learner', NULL),
    ('Neha Singh', 'neha@support.com',
     '$2b$12$cfBbpuLyTRXxsRfDA7Jfu.6v/jw8YNDzL70xADWnVOdU676FUnNMu', 'support', NULL),
    ('Vikram Rao', 'vikram@support.com',
     '$2b$12$cfBbpuLyTRXxsRfDA7Jfu.6v/jw8YNDzL70xADWnVOdU676FUnNMu', 'support', NULL),
    ('Akshay Mehta', 'akshay@admin.com',
     '$2b$12$cfBbpuLyTRXxsRfDA7Jfu.6v/jw8YNDzL70xADWnVOdU676FUnNMu', 'admin', NULL);

-- ---------------------------------------------------------------------------
-- Courses
-- ---------------------------------------------------------------------------
INSERT INTO courses (title, description, price_inr, access_days) VALUES
    ('Java Complete Course',
     'Core Java, collections, generics, streams, concurrency and JDBC, with hands-on projects.',
     4999, 365),
    ('Spring Boot Masterclass',
     'Build production-ready REST APIs with Spring Boot, Spring Data JPA, security and testing.',
     3999, 180),
    ('DevOps with Docker & Kubernetes',
     'Containers, Compose, Kubernetes, CI/CD pipelines and cloud deployment from scratch.',
     5999, 365),
    ('Agentic AI with Python',
     'LLMs, tool calling, agents, RAG pipelines and evaluation using Python.',
     6999, 365),
    ('Python for Beginners',
     'Python fundamentals, data structures, functions, files and an introduction to APIs.',
     2999, 365);

-- ---------------------------------------------------------------------------
-- Enrollments
-- ---------------------------------------------------------------------------
INSERT INTO enrollments (user_id, course_id, enrolled_at, access_valid_till, progress_percent, certificate_issued) VALUES
    -- Rahul: Java is complete, certificate still pending.
    ((SELECT id FROM users WHERE email = 'rahul@learner.com'),
     (SELECT id FROM courses WHERE title = 'Java Complete Course'),
     datetime('now', 'localtime', '-60 days'), datetime('now', 'localtime', '+305 days'), 100, 0),

    -- Priya: Spring Boot access expired 3 days ago (eligible for a renewal).
    ((SELECT id FROM users WHERE email = 'priya@learner.com'),
     (SELECT id FROM courses WHERE title = 'Spring Boot Masterclass'),
     datetime('now', 'localtime', '-183 days'), datetime('now', 'localtime', '-3 days'), 70, 0),

    -- Priya: Java in progress.
    ((SELECT id FROM users WHERE email = 'priya@learner.com'),
     (SELECT id FROM courses WHERE title = 'Java Complete Course'),
     datetime('now', 'localtime', '-30 days'), datetime('now', 'localtime', '+150 days'), 25, 0),

    -- Aman: DevOps bought 4 days ago.
    ((SELECT id FROM users WHERE email = 'aman@learner.com'),
     (SELECT id FROM courses WHERE title = 'DevOps with Docker & Kubernetes'),
     datetime('now', 'localtime', '-4 days'), datetime('now', 'localtime', '+361 days'), 10, 0);

-- ---------------------------------------------------------------------------
-- Payments
-- ---------------------------------------------------------------------------
INSERT INTO payments (user_id, course_id, amount_inr, status, paid_at, reference) VALUES
    ((SELECT id FROM users WHERE email = 'rahul@learner.com'),
     (SELECT id FROM courses WHERE title = 'Java Complete Course'),
     4999, 'success', datetime('now', 'localtime', '-60 days'), 'pay_SIM_SEED0001'),
    -- Yesterday's failed payment for Agentic AI (the charge was not captured).
    ((SELECT id FROM users WHERE email = 'rahul@learner.com'),
     (SELECT id FROM courses WHERE title = 'Agentic AI with Python'),
     6999, 'failed', datetime('now', 'localtime', '-1 day'), 'pay_SIM_SEED0002'),
    ((SELECT id FROM users WHERE email = 'priya@learner.com'),
     (SELECT id FROM courses WHERE title = 'Spring Boot Masterclass'),
     3999, 'success', datetime('now', 'localtime', '-183 days'), 'pay_SIM_SEED0003'),
    ((SELECT id FROM users WHERE email = 'priya@learner.com'),
     (SELECT id FROM courses WHERE title = 'Java Complete Course'),
     4999, 'success', datetime('now', 'localtime', '-30 days'), 'pay_SIM_SEED0004'),
    ((SELECT id FROM users WHERE email = 'aman@learner.com'),
     (SELECT id FROM courses WHERE title = 'DevOps with Docker & Kubernetes'),
     5999, 'success', datetime('now', 'localtime', '-4 days'), 'pay_SIM_SEED0005');

-- ---------------------------------------------------------------------------
-- Support tickets + conversation
-- ---------------------------------------------------------------------------
-- 1. Priya: expired access (open, unassigned).
INSERT INTO tickets (user_id, subject, category, priority, status, assigned_to, created_at, updated_at) VALUES
    ((SELECT id FROM users WHERE email = 'priya@learner.com'),
     'Spring Boot access expired', 'access', 'high', 'open', NULL,
     datetime('now', 'localtime', '-2 days'), datetime('now', 'localtime', '-2 days'));

INSERT INTO ticket_messages (ticket_id, sender_id, message, is_internal, created_at) VALUES
    ((SELECT id FROM tickets WHERE subject = 'Spring Boot access expired'),
     (SELECT id FROM users WHERE email = 'priya@learner.com'),
     'My Spring Boot course access expired while I was halfway through the course. Can you extend it?',
     0, datetime('now', 'localtime', '-2 days'));

-- 2. Rahul: certificate request (open).
INSERT INTO tickets (user_id, subject, category, priority, status, assigned_to, created_at, updated_at) VALUES
    ((SELECT id FROM users WHERE email = 'rahul@learner.com'),
     'Certificate not issued for completed Java course', 'certificate', 'medium', 'open', NULL,
     datetime('now', 'localtime', '-1 day'), datetime('now', 'localtime', '-1 day'));

INSERT INTO ticket_messages (ticket_id, sender_id, message, is_internal, created_at) VALUES
    ((SELECT id FROM tickets WHERE subject = 'Certificate not issued for completed Java course'),
     (SELECT id FROM users WHERE email = 'rahul@learner.com'),
     'I have completed 100% of the Java course but I have not received my certificate yet.',
     0, datetime('now', 'localtime', '-1 day'));

-- 3. Aman: technical issue, already being worked by Neha.
INSERT INTO tickets (user_id, subject, category, priority, status, assigned_to, created_at, updated_at) VALUES
    ((SELECT id FROM users WHERE email = 'aman@learner.com'),
     'Docker lesson video not loading', 'technical', 'low', 'in_progress',
     (SELECT id FROM users WHERE email = 'neha@support.com'),
     datetime('now', 'localtime', '-3 days'), datetime('now', 'localtime', '-1 day'));

INSERT INTO ticket_messages (ticket_id, sender_id, message, is_internal, created_at) VALUES
    ((SELECT id FROM tickets WHERE subject = 'Docker lesson video not loading'),
     (SELECT id FROM users WHERE email = 'aman@learner.com'),
     'The video in lesson 4 (Docker Compose) keeps buffering and never starts.',
     0, datetime('now', 'localtime', '-3 days')),
    ((SELECT id FROM tickets WHERE subject = 'Docker lesson video not loading'),
     (SELECT id FROM users WHERE email = 'neha@support.com'),
     'Sorry about that, Aman! I have asked the content team to re-encode the lesson. Meanwhile you can try the 720p stream.',
     0, datetime('now', 'localtime', '-2 days')),
    ((SELECT id FROM tickets WHERE subject = 'Docker lesson video not loading'),
     (SELECT id FROM users WHERE email = 'neha@support.com'),
     'Internal: reported to content team as CONTENT-482. Waiting for the new upload before resolving.',
     1, datetime('now', 'localtime', '-1 day'));

-- 4. Rahul: failed payment, being checked by Vikram.
INSERT INTO tickets (user_id, subject, category, priority, status, assigned_to, created_at, updated_at) VALUES
    ((SELECT id FROM users WHERE email = 'rahul@learner.com'),
     'Payment failed but amount debited', 'payment', 'high', 'in_progress',
     (SELECT id FROM users WHERE email = 'vikram@support.com'),
     datetime('now', 'localtime', '-1 day'), datetime('now', 'localtime', '-6 hours'));

INSERT INTO ticket_messages (ticket_id, sender_id, message, is_internal, created_at) VALUES
    ((SELECT id FROM tickets WHERE subject = 'Payment failed but amount debited'),
     (SELECT id FROM users WHERE email = 'rahul@learner.com'),
     'I tried to buy the Agentic AI course and the payment showed failed, but my card was debited.',
     0, datetime('now', 'localtime', '-1 day')),
    ((SELECT id FROM tickets WHERE subject = 'Payment failed but amount debited'),
     (SELECT id FROM users WHERE email = 'vikram@support.com'),
     'Internal: payment reference pay_SIM_SEED0002 shows failed at the gateway. Sent to finance to check for an auto-refund.',
     1, datetime('now', 'localtime', '-6 hours'));

-- ---------------------------------------------------------------------------
-- FAQ knowledge base
-- ---------------------------------------------------------------------------
INSERT INTO faqs (question, answer, category) VALUES
    ('How long do I have access to a course?',
     'Each course lists its access period. Most courses give 365 days of access from the purchase date; Spring Boot gives 180 days. Your exact expiry date is shown in the course list.',
     'access'),
    ('What happens when my course access expires?',
     'You can re-purchase the course from the course list and your access will be renewed from today. Your progress is kept. If the expiry happened unexpectedly, raise an access ticket and the support team can extend it.',
     'access'),
    ('Can support extend my course access?',
     'Yes. Support agents can extend access by up to 30 days. Longer extensions need an administrator.',
     'access'),
    ('My payment failed but money was debited. What should I do?',
     'Failed payments are not captured by the course platform and are normally auto-reversed by your bank within 5-7 business days. Raise a payment ticket with the payment reference and the support team will check it.',
     'payment'),
    ('Which payment methods are supported?',
     'This deployment uses a simulated payment gateway. In production, cards, UPI and net banking can be handled by Razorpay or Stripe.',
     'payment'),
    ('How do I get my course certificate?',
     'A certificate can be issued once you reach 100% progress in a course. If you are at 100% but have no certificate, raise a certificate ticket and an administrator will issue it.',
     'certificate'),
    ('Why can I not download my certificate?',
     'Certificates are available only after an administrator issues them. Check the certificate status of your course, or raise a certificate ticket if you are eligible.',
     'certificate'),
    ('A lesson video is not loading. What can I try?',
     'Refresh the page, try a lower video quality (for example 720p), and disable browser extensions that block media. If it still fails, raise a technical ticket with the lesson name.',
     'technical'),
    ('How do I reset my password?',
     'Password resets are handled by support. Raise a ticket from the account email you want to recover, and an agent will verify your identity and help.',
     'technical'),
    ('How can I contact a human agent?',
     'Use the chat to raise a ticket. It is queued for the support team, and you can follow the conversation from your tickets.',
     'other');
