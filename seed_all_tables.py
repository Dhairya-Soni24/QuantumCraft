import os
import sys
from dotenv import load_dotenv

sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from supabase import create_client, Client
from backend.config import settings
from backend.curriculum_data import STARTER_COURSES, STARTER_LESSONS

def seed_database():
    print("Initializing Supabase Client...")
    supabase: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_ROLE_KEY)

    # 1. COURSES (offline ids are dropped; Postgres assigns UUIDs)
    course_ids = {}
    for course in STARTER_COURSES:
        c = {k: v for k, v in course.items() if k != "id"}
        existing = supabase.table("courses").select("*").eq("title", c["title"]).execute()
        if existing.data:
            c_id = existing.data[0]["id"]
            print(f"Course '{c['title']}' exists (ID: {c_id})")
        else:
            res = supabase.table("courses").insert(c).execute()
            c_id = res.data[0]["id"]
            print(f"Inserted course '{c['title']}' (ID: {c_id})")
        course_ids[course["id"]] = c_id

    # 2. LESSONS
    lessons_data = [
        {**{k: v for k, v in lesson.items() if k != "id"}, "course_id": course_ids[lesson["course_id"]]}
        for lesson in STARTER_LESSONS
    ]

    for lesson in lessons_data:
        existing = supabase.table("lessons").select("*").eq("title", lesson["title"]).eq("course_id", lesson["course_id"]).execute()
        if existing.data:
            print(f"Lesson '{lesson['title']}' already exists. Skipping.")
        else:
            supabase.table("lessons").insert(lesson).execute()
            print(f"Inserted lesson '{lesson['title']}'")

    # 3. CHALLENGES
    challenges_data = [
        {
            "title": "Quantum Bit Flip (|1⟩ State)",
            "description": "Transform the ground state |0⟩ into the excited state |1⟩ using a Pauli-X gate.",
            "difficulty": "beginner",
            "points": 20,
            "target_state_vector": "[[0.0, 0.0], [1.0, 0.0]]",
            "target_counts": {"1": 1024}
        },
        {
            "title": "Create a Bell State (|Φ⁺⟩)",
            "description": "Construct a 2-qubit circuit that produces the maximally entangled state (|00⟩ + |11⟩)/√2 using Hadamard and CNOT gates.",
            "difficulty": "beginner",
            "points": 50,
            "target_state_vector": "[[0.707106, 0.0], [0.0, 0.0], [0.0, 0.0], [0.707106, 0.0]]",
            "target_counts": {"00": 512, "11": 512}
        },
        {
            "title": "Superposition Phase Flip (|-⟩ State)",
            "description": "Create the negative superposition state (|0⟩ - |1⟩)/√2 with a 180-degree relative phase using single-qubit gates.",
            "difficulty": "intermediate",
            "points": 40,
            "target_state_vector": "[[0.707106, 0.0], [-0.707106, 0.0]]",
            "target_counts": {"0": 512, "1": 512}
        },
        {
            "title": "Synthesize the 3-Qubit GHZ State",
            "description": "Create the tripartite Greenberger–Horne–Zeilinger (GHZ) state (|000⟩ + |111⟩)/√2 across 3 qubits using Hadamard and cascaded CNOT gates.",
            "difficulty": "intermediate",
            "points": 75,
            "target_state_vector": "[[0.707106, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.707106, 0.0]]",
            "target_counts": {"000": 512, "111": 512}
        },
        {
            "title": "Grover 2-Qubit Search Oracle",
            "description": "Implement a 2-qubit Grover search algorithm to mark and amplify the target state |11⟩ to 100% probability using an Oracle and Diffuser.",
            "difficulty": "advanced",
            "points": 100,
            "target_state_vector": "[[0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [1.0, 0.0]]",
            "target_counts": {"11": 1024}
        }
    ]

    for chal in challenges_data:
        existing = supabase.table("challenges").select("*").eq("title", chal["title"]).execute()
        if existing.data:
            print(f"Challenge already exists. Skipping.")
        else:
            supabase.table("challenges").insert(chal).execute()
            print("Inserted challenge successfully.")

    print("\nDatabase successfully seeded with Courses, Lessons, and Challenges!")

if __name__ == "__main__":
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding='utf-8')
    load_dotenv()
    seed_database()
