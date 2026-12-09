<a href="https://melihyalcinkaya.com">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/neofetch-dark.svg">
    <img alt="Terminal running neofetch for Eyyüp Melih Yalçınkaya, computer engineer: backend and system optimisation with C#, .NET 8, Python, PostgreSQL, Redis, Qdrant, RabbitMQ and Docker" src="assets/neofetch-light.svg" width="100%">
  </picture>
</a>

<p align="center">
  <a href="https://melihyalcinkaya.com"><code>melihyalcinkaya.com</code></a> ·
  <a href="https://melihyalcinkaya.com/en/projects/akdeniz-cse-chatbot"><code>case studies</code></a> ·
  <a href="https://www.linkedin.com/in/eyy%C3%BCp-melih-yal%C3%A7%C4%B1nkaya-3347a2256/"><code>linkedin</code></a>
</p>

Computer engineer (Akdeniz University) working on backend and system optimisation with .NET, Python and Docker. I describe myself as a bridge between AI and deterministic systems: the model can be clever, the plumbing around it has to be predictable.

### `$ tail -f chat.akdeniz.edu.tr`

I was on the team behind [chat.akdeniz.edu.tr](https://chat.akdeniz.edu.tr), a RAG assistant served from Akdeniz University's own AI server. My parts: a Redis semantic cache, a RabbitMQ request queue with retry and dead letter queues, token streaming over Redis Streams, and the move from pgvector to Qdrant.

<a href="https://melihyalcinkaya.com/en/projects/akdeniz-cse-chatbot">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logs-dark.svg">
    <img alt="Terminal log of a question passing through the Akdeniz University chat assistant: API, semantic cache miss, RabbitMQ queue, FastAPI, Qdrant search, vLLM and token streaming over Redis Streams; a second question with the same meaning is answered from the cache" src="assets/logs-light.svg" width="100%">
  </picture>
</a>

<sub>The second question uses different words for the same thing, so the semantic cache answers it without calling the model. Click the log for the interactive walkthrough.</sub>

### `$ ls ~/projects`

<p>
  <a href="https://melihyalcinkaya.com/en/projects/vaultpane"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-vaultpane-dark.svg"><img alt="Vaultpane: finds the databases running in Docker and shows what's inside, without sending raw data to AI" src="assets/card-vaultpane-light.svg" width="49%"></picture></a>
  <a href="https://melihyalcinkaya.com/en/projects/public-transportation"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-transport-dark.svg"><img alt="Public Transportation Management: card payments over RabbitMQ, an API gateway and live vehicle positions in .NET 8" src="assets/card-transport-light.svg" width="49%"></picture></a>
</p>
<p>
  <a href="https://melihyalcinkaya.com/en/projects/traffic-cvd"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-traffic-cvd-dark.svg"><img alt="Traffic CVD: finds traffic lights with YOLO and recolours them for colour-blind drivers" src="assets/card-traffic-cvd-light.svg" width="49%"></picture></a>
  <a href="https://melihyalcinkaya.com/en/projects/vefat-takip"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-vefat-takip-dark.svg"><img alt="Vefat Takip: hourly scraper on GitHub Actions with duplicate-free records and email alerts" src="assets/card-vefat-takip-light.svg" width="49%"></picture></a>
</p>

### `$ cat stack.yaml`

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stack-yaml-dark.svg">
  <img alt="Backend: C#, .NET 8, Python, FastAPI, Flask. Data: PostgreSQL, Redis, Qdrant, pgvector, RabbitMQ. AI: RAG, vLLM, semantic cache, YOLO, OpenCV. Ops: Docker, GitHub Actions, Linux, Next.js" src="assets/stack-yaml-light.svg" width="100%">
</picture>

### `$ git log --graph`

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/eyyupmelihyalcinkaya/eyyupmelihyalcinkaya/output/snake-dark.svg">
  <img alt="A snake eating this year's contribution graph" src="https://raw.githubusercontent.com/eyyupmelihyalcinkaya/eyyupmelihyalcinkaya/output/snake-light.svg" width="100%">
</picture>

<sub>Terminal panels drawn by <a href="scripts/build.py"><code>scripts/build.py</code></a>; the snake is redrawn every day by a GitHub Action.</sub>
