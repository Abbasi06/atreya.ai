import os
from langchain_core.tools import Tool
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

URI = os.getenv("MED_GRAPH_DB_URL")
AUTH = os.getenv("MED_GRAPH_AUTH")

@Tool
def get_patient_records(patient_name : str):
    """
    Retrieves the medical history (Conditions, Medications, and KNOWN INTERACTIONS) 
    for a specific patient by name from the Knowledge Graph.
    """
    with GraphDatabase.driver(URI, auth=AUTH) as driver:
        query = """
        MATCH (p:Patient {name: $name})
        OPTIONAL MATCH (p)-[:HAS_CONDITION]->(c:Condition)
        OPTIONAL MATCH (p)-[:TAKES|PRESCRIBED]->(m:Medication)
        
        // Crucial: Check for interactions between their meds
        OPTIONAL MATCH (m)-[r:INTERACTS_WITH]-(m2:Medication)
        WHERE (p)-[:TAKES|PRESCRIBED]->(m2)
        
        RETURN 
            p.name as Patient, 
            collect(DISTINCT c.name) as Conditions, 
            collect(DISTINCT m.name) as Medications,
            collect(DISTINCT m.name + " <--> " + m2.name + ": " + r.description) as Interactions
        """
        with driver.session() as session:
            result = session.run(query, name=patient_name).single()
        driver.close()

        if not result:
            return f"No records found for {patient_name}"
        
        return f"""
        Patient Record for {result['Patient']}:
        - Conditions: {', '.join(result['Conditions'])}
        - Medications: {', '.join(result['Medications'])}
        - Interactions: {', '.join(result['Interactions'])}
        """



    
