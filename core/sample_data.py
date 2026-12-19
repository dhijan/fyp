# Sample data for the screens that are still previews (reports, admin verification).
# Everything else now comes from the database.

CONDITIONS = ['Like new', 'Good', 'Fair']


def find_by_id(data_list, wanted_id):
    for row in data_list:
        if row['id'] == wanted_id:
            return row
    return None


REPORTS = [
    {'id': 5, 'kind': 'Damage dispute', 'target': 'Extension cord loan: Aarav Sharma and Ramesh Shrestha', 'reason': 'Item was damaged or lost', 'details': 'The cord was returned with a damaged plug. The two members cannot agree on the repair.', 'reported_by': 'Aarav Sharma', 'date': '18 Nov 2026', 'status': 'Open', 'badge': 'warning'},
    {'id': 1, 'kind': 'Listing', 'target': 'Folding table', 'reason': 'Description does not match the item', 'details': 'The photo shows a different table from the one described.', 'reported_by': 'Anita Gurung', 'date': '15 Nov 2026', 'status': 'Open', 'badge': 'warning'},
    {'id': 2, 'kind': 'User', 'target': 'Bikash Thapa', 'reason': 'Did not return an item', 'details': 'The item was due last week and messages are not answered.', 'reported_by': 'Sita Maharjan', 'date': '12 Nov 2026', 'status': 'Reviewed', 'badge': 'success'},
    {'id': 3, 'kind': 'I Need request', 'target': 'Looking for a paint roller and tray', 'reason': 'Inappropriate content', 'details': 'The request text includes unrelated advertising.', 'reported_by': 'Maya Tamang', 'date': '10 Nov 2026', 'status': 'Open', 'badge': 'warning'},
    {'id': 4, 'kind': 'Listing', 'target': 'Step stool', 'reason': 'Other', 'details': 'Not sure it is safe to use.', 'reported_by': 'Ramesh Shrestha', 'date': '5 Nov 2026', 'status': 'Dismissed', 'badge': 'secondary'},
]


VERIFICATIONS = [
    {'id': 1, 'name': 'Anita Gurung', 'email': 'anita@example.com', 'area': 'Lalitpur', 'submitted': '18 Nov 2026', 'status': 'Pending', 'badge': 'warning', 'reason': ''},
    {'id': 2, 'name': 'Nabin Karki', 'email': 'nabin@example.com', 'area': 'Kathmandu', 'submitted': '19 Nov 2026', 'status': 'Pending', 'badge': 'warning', 'reason': ''},
    {'id': 3, 'name': 'Maya Tamang', 'email': 'maya@example.com', 'area': 'Bhaktapur', 'submitted': '10 Jun 2026', 'status': 'Approved', 'badge': 'success', 'reason': ''},
    {'id': 4, 'name': 'Sunil Rai', 'email': 'sunil@example.com', 'area': 'Bhaktapur', 'submitted': '12 Nov 2026', 'status': 'Rejected', 'badge': 'danger', 'reason': 'The citizenship photo was not clear enough to read.'},
]
