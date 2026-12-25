# Course map: Production GenAI on Bedrock

Exam: AWS Certified Generative AI Developer - Professional (AIP-C01). Guide read 2026-12-25; read it again before delivery.
Case: Brackenhall Clinics (constructed). Outline approved 2026-12-25; learners write the agent loop themselves, no AgentCore in the lab.

| Session | Exam tasks | Status |
|---|---|---|
| 1 Which model, and says who? | 1.2, 2.4, 4.1, part of 5.1 | built |
| 2 Answer from the leaflets | 1.4, 1.5 | built |
| 3 An assistant that can act | 2.1, part of 2.3 | built |
| 4 Safe enough for patients | 3.1, 3.2 | built |
| 5 Good, fast and cheap enough | 4.1, 4.2, 5.1 | built |
| 6 From request to demo + 60-minute live build | 1.6, 4.3, 5.2 | built |
| AWS lab: a real model | - | built, never deployed to a real account |

## Facts used in session 1 (read 2026-12-25)
- Converse: one format for all Bedrock models that support messages. Needs `bedrock:InvokeModel`; there is no Converse permission.
- 429 ThrottlingException = account quota. 503 ServiceUnavailable = capacity. AWS advises growing waits with random jitter.
- Legacy models: new customers cannot start to use them. After the end-of-life date, requests fail; no automatic move.
- Cross-Region inference: geographic or global; no extra routing charge; stored abuse-detection data can sit in the destination Region.
- Prices: AWS price list published 2026-12-23, us-east-1, on demand.
- Lab risk: AWS lists Nova Lite (v1) end of life as "no sooner than 5 December 2025". Check its state again before building the lab.

## Links instead of repeats
Learn Evals (marking answers), AWS and AI Launchpad session 6 (growing waits), Learn RAG (session 2), AI Red Team (session 4).

## Not covered
Training or changing a model with your own data; voice.

## Facts used in sessions 2 to 6 and the lab (read 2026-12-25)
- Guardrails: the prompt attack filter does not check tool results or tool definitions. The private details filter skips tool requests, tool results and definitions.
- Grounding limit 0 to 0.99; 0.7 is a reasonable start; 100,000 / 1,000 / 5,000 characters.
- S3 Vectors with Knowledge Bases: search by meaning only. Managed knowledge bases always use both kinds of search.
- Prompt caching: identical start, minimum length by model (Nova Lite 1K), often 5 minutes. Nova Lite reads reused text at a quarter of the price, batch is half.
- Nova Lite has no Flex tier. Prompt routing: one model family, English only.
- Bedrock Agents Classic closed to new customers 30 July 2026. AgentCore: Paid plan only.
- Free plan page names Bedrock and S3, not S3 Vectors. So the core lab searches inside the function, and the Knowledge Base is optional.
- New accounts can have lower Bedrock limits than the published ones.
