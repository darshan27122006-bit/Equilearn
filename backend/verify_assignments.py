
import requests
import json
import os

BASE_URL = "http://127.0.0.1:5000/api"

def test():
    print(f">>> Testing login at {BASE_URL}/auth/login")
    login_data = {
        "email": "teacher@mlassistant.com",
        "password": "teacher123"
    }
    url = f"{BASE_URL}/auth/login"
    print(f"POST to {url}")
    r = requests.post(url, json=login_data)
    print(f"Login Status: {r.status_code}")
    if r.status_code != 200:
        print(f"Login failed: {r.text}")
        return

    data = r.json()
    token = data.get("token")
    headers = {"Authorization": f"Bearer {token}"}

    print("\n>>> 2. Get Classrooms")
    r = requests.get(f"{BASE_URL}/classrooms", headers=headers)
    print(f"Classrooms Status: {r.status_code}")
    classrooms = r.json()
    print(f"Number of classrooms: {len(classrooms)}")
    if len(classrooms) == 0:
        print("No classrooms found.")
        return
    classroom_id = classrooms[0]['id']

    print("\n>>> 3. Create Assignment")
    files = {'file': ('test_assignment.txt', 'Assignment content')}
    # IMPORTANT: The user requested 'classroom_id', 'title', 'description'
    data = {
        "classroom_id": classroom_id,
        "title": "New Assignment 1",
        "description": "This is a study assignment."
    }
    r = requests.post(f"{BASE_URL}/assignments", data=data, files=files)
    print(f"Create Assignment Status: {r.status_code}")
    if r.status_code == 201:
        res = r.json()
        assignment_id = res.get("assignment", {}).get("id")
        print(f"Assignment created: {assignment_id}")
    else:
        print(f"Creation failed: {r.text}")
        return

    print("\n>>> 4. Get Assignments (Student)")
    # Using student token
    r_student = requests.post(f"{BASE_URL}/auth/login", json={"email": "student@mlassistant.com", "password": "student123"})
    s_token = r_student.json().get("token")
    s_headers = {"Authorization": f"Bearer {s_token}"}
    
    r = requests.get(f"{BASE_URL}/assignments?classroom_id={classroom_id}", headers=s_headers)
    print(f"Get Assignments Status: {r.status_code}")
    if r.status_code == 200:
        assignments = r.json()
        print(f"Assignments found: {len(assignments)}")
    
    print("\n>>> 5. Submit Assignment")
    files = {'file': ('submission.txt', 'Student submission content')}
    data = {
        "assignment_id": assignment_id,
        "student_id": "student-001"
    }
    # Testing without headers to confirm auth is no longer blocking
    r = requests.post(f"{BASE_URL}/submissions", data=data, files=files)
    print(f"Submit Assignment Status: {r.status_code}")
    if r.status_code == 201:
        print("Submission successful")
    else:
        print(f"Submission failed: {r.text}")

    print("\n>>> 5b. Check Submission Status")
    r = requests.get(f"{BASE_URL}/submissions/check?assignment_id={assignment_id}&student_id=student-001")
    print(f"Check Status Code: {r.status_code}")
    if r.status_code == 200:
        print(f"Check Result: {r.json()}")

    print("\n>>> 6. Teacher View Submissions")
    r = requests.get(f"{BASE_URL}/submissions?assignment_id={assignment_id}")
    print(f"Teacher View Status: {r.status_code}")
    if r.status_code == 200:
        submissions = r.json()
        print(f"Submissions found: {len(submissions)}")
        print(json.dumps(submissions, indent=2))

if __name__ == "__main__":
    test()
