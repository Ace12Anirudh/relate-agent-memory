from memory_store import AgentGraphMemory


def main() -> None:
    memory = AgentGraphMemory("./agent_memory.rl")

    memory.remember_fact("Alice", "User", "PREFERS_LANGUAGE", "Python", "Technology")
    memory.remember_fact("Alice", "User", "WORKS_ON", "Apollo Search", "Project")
    memory.remember_fact("Apollo Search", "Project", "USES_DB", "Relate", "Database")
    memory.remember_fact("Apollo Search", "Project", "DEPLOYED_ON", "Kubernetes", "Infrastructure")
    memory.remember_fact("Relate", "Database", "SPEAKS", "Cypher 25", "QueryLanguage")

    print("--- Multi-hop Memory Recall for 'Alice' ---")
    results = memory.recall_context("Alice", hops=2)
    for row in results:
        hops_str = " -> ".join(row["path_relations"])
        print(f"{row['source']} --[{hops_str}]--> {row['related_entity']} ({row['related_type']})")

    memory.close()


if __name__ == "__main__":
    main()
