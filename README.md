# Relate Agent Memory (Neo4j Embedded Graph + MCP)

A lightweight, zero-server **AI Agent Graph Memory** built with [Relate by Neo4j](https://relatedb.ai/). Stores multi-hop entity relationships locally in a single `.rl` file, exposes them over **Bolt**, **HTTP**, and **Model Context Protocol (MCP)**, and syncs subgraphs to **Neo4j AuraDB**.
![Relate Agent Memory](screenshots/relate-poster.png)

## Features

- **Embedded Single-File Storage:** Runs locally via `relate-db` (`agent_memory.rl`) with zero external database setup.
- **Multi-Hop Graph Recall:** Upserts typed entities and relationships in Cypher and traverses $N$-hop context paths for AI agents.
- **Multi-Protocol Serving:** Exposes local graph memory simultaneously over **Bolt + WebSockets** (`7687`), **HTTP Query API v2** (`7474`), and **MCP** (`stdio` or HTTP `8000`).
- **Cloud Sync to Neo4j Aura:** Push local agent memory to a free or production Neo4j AuraDB instance in one command.

## How it uses Relate

This project runs Relate in **single-file mode** (`./agent_memory.rl`), keeping the entire agent knowledge graph self-contained, version-controllable, and portable with zero database server setup. Using `relate-db` in Python and the `relate` CLI, the same `.rl` file handles embedded Cypher upserts and multi-hop traversals, serves live Bolt/HTTP/MCP endpoints via `relate serve`, and syncs local agent memory to Neo4j AuraDB via `relate push`.

## Project Structure

```text
relate-agent-memory/
├── .gitignore
├── README.md
├── requirements.txt
├── mcp_config.json
└── src/
    ├── __init__.py
    ├── memory_store.py
    └── demo.py
```

## Quickstart

### 1. Install the Relate CLI

- macOS / Linux:

```bash
curl -sSfL https://relatedb.ai/install.sh | bash
```

- Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://relatedb.ai/install.ps1 | iex"
```

### 2. Install Python Dependencies and Seed the Graph

```bash
python -m venv .venv
source .venv/bin/activate  # Windows Git Bash: source .venv/Scripts/activate
pip install -r requirements.txt
python src/demo.py
```

### 3. Serve Over Bolt, HTTP, and MCP

Start the local Relate server to expose Bolt + WebSockets, HTTP Query API v2, and streamable HTTP MCP:

```bash
relate serve --database ./agent_memory.rl --bolt 7687 --http 7474 --mcp 8000 --auth relate:password
```

- **Visual Graph Exploration (Neo4j Browser):** Open [browser.neo4j.io](https://browser.neo4j.io/), connect to `bolt://127.0.0.1:7687` with username `relate` and password `password`, and run:

```cypher
MATCH (n)-[r]->(m) RETURN n, r, m
```
```cypher
MATCH path = (a:Entity {name: 'Alice'})-[r*1..3]->(b:Entity) RETURN a.name, [rel IN relationships(path) | type(rel)] AS path, b.name, b.type
```

- **HTTP Query API v2:**

```bash
curl -u relate:password -X POST http://127.0.0.1:7474/db/neo4j/query/v2 \
  -H "Content-Type: application/json" \
  -d '{"statement": "MATCH (a)-[r]->(b) RETURN a.name, type(r), b.name"}'
```

### 4. Connect an AI Coding Agent via MCP (`stdio`)

Copy the contents of `mcp_config.json` into your MCP client configuration (Claude Code, Cursor, Windsurf, or Gemini CLI) so your agent can query and update the graph directly:

```json
{
  "mcpServers": {
    "relate-agent-memory": {
      "command": "relate",
      "args": [
        "serve",
        "--mcp",
        "stdio",
        "--database",
        "./agent_memory.rl"
      ]
    }
  }
}
```

### 5. Push Local Memory to Neo4j AuraDB

1. Create a `neo4j.env` file in the project root (ignored by `.gitignore`):

```env
NEO4J_URI=neo4j+s://<your-aura-id>.databases.neo4j.io
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=<your-aura-password>
NEO4J_DATABASE=neo4j
```

2. Push your local `.rl` graph to Aura:

```bash
relate push --to neo4j.env --database ./agent_memory.rl
```

## Screenshots and Demo

Screenshots of the Neo4j AuraDB instance after pushing local memory:

1. **Aura database after connection** — confirms the AuraDB instance is connected and reachable.
   ![Aura connection](screenshots/aura-connection.png)

2. **Aura database after running a query** — shows the synced graph returned by a Cypher query (e.g. `MATCH (n)-[r]->(m) RETURN n, r, m`).
   ![Aura query result](screenshots/aura-query.png)

3. **Demo Video** - shows demo which is upload to vimeo

[![Watch the Demo Video](https://vimeo.com/1254208214?fl=tl&fe=ec)](https://vimeo.com/1254208214?fl=tl&fe=ec)