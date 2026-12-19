# Project Progress - Sajha Share (placeholder name)

## Stack
Python 3.12 or newer, Django 6.1.3, Django Templates, HTML, CSS, JavaScript, Bootstrap 5.3.3 (bundled in static/vendor, no internet needed), SQLite, Pillow.

## Current state: Draft 6
Every member-facing feature now runs on the real database. There is no sample data left on the member side.

### Features running fully (real database)
1. Accounts: register (with ID documents), login by email, logout, My Profile, Edit Profile (with profile photo and "About me"), change password, forgot password with a reset link by email (printed in the terminal during development)
2. ID review: admin checks the private documents in /admin/, approves or rejects; photos are deleted after the decision
3. Lending: list an item with photos, edit, hide/show, delete (own listings only)
4. Browsing: homepage, Browse (search, filters, sort, pages), item page with gallery, public member profile
5. Borrowing: send request (date checks), owner approves/rejects, borrower cancels, agreement signing by both, handover with condition record, return with condition record, item marked lent out and available again, overlap check, history
6. Messages: one conversation per borrow request, only for the two members; closed when the request ends; the other member gets a notification
7. Reviews: after a returned borrowing, the borrower and the owner can each review the other once (1 to 5 stars and a comment); shown on profiles with the average rating
8. Reports: members can report a listing, a member, an I Need request or a borrowing (damage dispute); staff are notified; staff set the status (Open, Reviewed, Dismissed) and a note in /admin/; the member sees the result under My Reports and gets a notification
9. Notifications: in-app, with an unread count in the header
10. I Need: post, edit, close or mark fulfilled, browse with filters, expired requests hidden, "I can help" offers (sent as a notification)
11. Item alerts: create and delete alerts; a listing that matches an alert notifies the member; dashboard recommendations use alerts, past borrowing and area
12. Administration: the real Django admin at /admin/ (members and ID review, categories, areas, items, borrow requests, messages, reviews, reports, I Need requests, alerts, notifications). /panel/ now redirects to /admin/.

### Not used any more (kept, can be deleted later)
adminpanel/ app, templates/admin_panel/, static/css/admin.css, core/sample_data.py (REPORTS, VERIFICATIONS), helpers is_admin and admin_login_needed, core/views.py demo_action, templates/components/preview_note.html.

## Database models
accounts.User (now with photo and bio); core.Area, Category, Notification; items.Item, ItemPhoto, Alert; needs.NeedRequest; borrowing.BorrowRequest, borrowing.Message; feedback.Review, feedback.Report

## Design (Draft 6 redesign)
Friendly and colourful: cream background, white rounded cards with soft shadows, pill buttons, green with marigold and clay accents, dark green footer. Drawn pictures in `static/images/` (hero scene, category icons, step and trust icons, logo, demo item pictures). Nothing is loaded from the internet.

## Setup after pulling
pip install -r requirements.txt, python manage.py migrate, python manage.py seed_data, python manage.py seed_demo_data (optional), python manage.py createsuperuser.
Older databases upgrade with migrate.

## Pending
- Email verification at registration (optional)
- Real photos, final name, production settings (DEBUG off, media serving, secret key)
- Delete the unused panel files listed above
