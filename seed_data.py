from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
AUTH = ("neo4j", "password123")

def seed_database():
    with GraphDatabase.driver(URI, auth=AUTH) as driver:
        query = """
        // --- NODES (The Entities) ---
        // Here we define 'Sarah' as a Node with label :Patient
        MERGE (p:Patient {id: "P-101", name: "Sarah Connor", dob: "1985-05-12", gender: "F"})
    
        // Define the Diseases (Conditions)
        MERGE (c1:Condition {name: "Type 2 Diabetes", icd10: "E11"})
        MERGE (c2:Condition {name: "Hypertension", icd10: "I10"})
        MERGE (c3:Condition {name: "Bipolar Disorder", icd10: "F31"})

        // Define the Medications
        MERGE (m1:Medication {name: "Metformin", dosage: "500mg"})
        MERGE (m2:Medication {name: "Lisinopril", dosage: "10mg"})
        MERGE (m3:Medication {name: "Lithium Carbonate", dosage: "300mg"})

        // --- RELATIONSHIPS (The Edges) ---
        // This is the core of GraphRAG. We link entities together.
        
        // Sarah HAS these conditions
        MERGE (p)-[:HAS_CONDITION {diagnosed_date: "2020-01-15"}]->(c1)
        MERGE (p)-[:HAS_CONDITION {diagnosed_date: "2021-06-20"}]->(c2)
        MERGE (p)-[:HAS_CONDITION {diagnosed_date: "2025-02-01"}]->(c3)

        // Sarah TAKES these meds
        MERGE (p)-[:TAKES {start_date: "2020-02-01"}]->(m1)
        MERGE (p)-[:TAKES {start_date: "2021-07-01"}]->(m2)
        
        // The DANGEROUS prescription (New event)
        MERGE (p)-[:PRESCRIBED {date: "2025-02-08", status: "Active"}]->(m3)

        // --- KNOWLEDGE (The Logic) ---
        // We hardcode the medical interaction into the graph.
        // Later, your AI agent will "read" this edge to find the danger.
        MERGE (m2)-[:INTERACTS_WITH {
            severity: "Major", 
            description: "Lisinopril may increase serum lithium levels, leading to toxicity."
        }]->(m3)
        """
        
        try:
            with driver.session() as session:
                session.run(query)
                print("Database Seeded")
        except Exception as e:
            print(f"Error seeding database: {e}")
        finally:
            driver.close()

if __name__ == "__main__":
    seed_database()


