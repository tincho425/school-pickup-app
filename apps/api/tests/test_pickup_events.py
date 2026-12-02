

async def test_health(client):
  resp = await client.get("/health")
  assert resp.status_code == 200
  
async def test_pickup_event_rejected_without_can_pickup(client):
  school_data = {"name": "Test School", "address": "123 Test St", "city": "Testville", "state": "TS", "zip_code": "12345"}
  
  school_resp = await client.post("/schools/", json=school_data)
  assert school_resp.status_code == 201
  school_id = school_resp.json()["id"]
  
  # Create a student and a guardian
  student_data = {"name": "Test Student", "email_address": "test@student.com", "phone_number": "1234567890", "school_id": school_id}
  guardian_data = {"name": "Test Guardian", "email": "test@guardian.com", "phone_number": "0987654321"}

  student_resp = await client.post("/students/", json=student_data)
  assert student_resp.status_code == 201
  student_id = student_resp.json()["id"]
  
  guardian_resp = await client.post("/guardians/", json=guardian_data)
  assert guardian_resp.status_code == 201
  guardian_id = guardian_resp.json()["id"]
  
  # Link the guardian to the student with can_pickup=False
  link_data = {"guardian_id": guardian_id, "can_pickup": False}
  link_resp = await client.post(f"/students/{student_id}/guardians", json=link_data)
  assert link_resp.status_code == 201
  
  # Attempt to create a pickup event with this guardian
  pickup_event_data = {
      "student_id": student_id,
      "guardian_id": guardian_id,
      "pickup_time": "2024-06-01T10:00:00Z",
      "pickup_location": "Front Gate"
  }
  
  pickup_event_resp = await client.post("/pickup-events/", json=pickup_event_data)
  
  # Assert that the response status code is 403 Forbidden
  assert pickup_event_resp.status_code == 403
  
async def test_pickup_event_allowed_with_can_pickup(client):
  school_data = {"name": "Test School", "address": "123 Test St", "city": "Testville", "state": "TS", "zip_code": "12345"}
  school_resp = await client.post("/schools/", json=school_data)
  assert school_resp.status_code == 201
  school_id = school_resp.json()["id"]

  # Create a student and a guardian
  student_data = {"name": "Test Student", "email_address": "test@student.com", "phone_number": "1234567890", "school_id": school_id}
  guardian_data = {"name": "Test Guardian", "email": "test@guardian.com", "phone_number": "0987654321"}
  
  student_resp = await client.post("/students/", json=student_data)
  assert student_resp.status_code == 201
  student_id = student_resp.json()["id"]
  
  guardian_resp = await client.post("/guardians/", json=guardian_data)
  assert guardian_resp.status_code == 201
  guardian_id = guardian_resp.json()["id"]
  
  # Link the guardian to the student with can_pickup=True
  link_data = {"guardian_id": guardian_id, "can_pickup": True}
  link_resp = await client.post(f"/students/{student_id}/guardians", json=link_data)
  assert link_resp.status_code == 201
  
  # Attempt to create a pickup event with this guardian
  pickup_event_data = {
      "student_id": student_id,
      "guardian_id": guardian_id,
      "pickup_time": "2024-06-01T10:00:00Z",
      "pickup_location": "Front Gate"
  }
  
  pickup_event_resp = await client.post("/pickup-events/", json=pickup_event_data)
  
  # Assert that the response status code is 201 Created
  assert pickup_event_resp.status_code == 201