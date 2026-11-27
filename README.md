# Build in public: AI agents for banking, fintech & insurance

I'm building RAG systems and AI agents in public for 10 weeks (23 Nov 2026 – 31 Jan 2027).
Each day gets a commit, each week ships a project.

## Projects

| # | Project | Status |
| --- | --- | --- |
| 0 | Prompt playground (tokens, effort levels, context window) | In progress |
| W | Bank statement / invoice extractor (PDF → JSON) | Planned |
| 1 | RBI regulations assistant (RAG with citations) | Planned |
| 2 | Credit research agent (LangGraph) | Planned |
| 3 | Multi-agent loan application processor (MCP) | Planned |
| 4 | Bank customer-support agent (deployed) | Planned |

## Day log

| Day | Date | What I did | What I learned |
| --- | --- | --- | --- |
| 1 | 24 Nov 2026 | First API call, prompt playground | [fill in] |

## Run the playground

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env      # then paste your API key into .env

python day01_first_call.py
python playground.py tokens "Know your customer" "अपने ग्राहक को जानें" '{"pan": "ABCDE1234F"}'
python playground.py compare "A customer's PAN name is 'R. Kumar' but the Aadhaar says 'Ravi Kumar'. Should KYC pass? Explain briefly." --efforts low medium high --runs 2
python playground.py context --pages 120
```

## Follow along

LinkedIn: [YOUR-LINKEDIN] · X: [YOUR-X]
