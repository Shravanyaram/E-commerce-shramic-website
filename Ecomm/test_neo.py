from neo4j import GraphDatabase

driver=GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j","Admin@123"))

with driver.session() as session:
    result=session.run("return 'connection suscces' as message")
    print(result.single()["message"])
driver.close()