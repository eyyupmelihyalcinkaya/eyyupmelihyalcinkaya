<a href="https://melihyalcinkaya.com">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
    <img alt="Eyyüp Melih Yalçınkaya: computer engineer, backend and system optimisation" src="assets/header-light.svg" width="100%">
  </picture>
</a>

<p align="center">
  <a href="https://melihyalcinkaya.com"><b>melihyalcinkaya.com</b></a> ·
  <a href="https://melihyalcinkaya.com/en/projects/akdeniz-cse-chatbot">case studies</a> ·
  <a href="https://www.linkedin.com/in/eyy%C3%BCp-melih-yal%C3%A7%C4%B1nkaya-3347a2256/">LinkedIn</a>
</p>

Computer engineer (Akdeniz University) working on backend and system optimisation with .NET, Python and Docker. I describe myself as a bridge between AI and deterministic systems: the model can be clever, the plumbing around it has to be predictable.

### Where I spend most of my time

I was on the team behind [chat.akdeniz.edu.tr](https://chat.akdeniz.edu.tr), a RAG assistant served from Akdeniz University's own AI server. My parts: a Redis semantic cache, a RabbitMQ request queue with retry and dead letter queues, token streaming over Redis Streams, and the move from pgvector to Qdrant.

<a href="https://melihyalcinkaya.com/en/projects/akdeniz-cse-chatbot">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/pipeline-dark.svg">
    <img alt="Animated diagram: a question goes from the browser through the .NET API, the semantic cache and the RabbitMQ queue to FastAPI, Qdrant and vLLM, and the answer streams back token by token over Redis Streams" src="assets/pipeline-light.svg" width="100%">
  </picture>
</a>

<sub>Click the diagram for the interactive walkthrough, with a cache you can query and a queue you can break.</sub>

### Projects

<p>
  <a href="https://melihyalcinkaya.com/en/projects/vaultpane"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-radar-dark.svg"><img alt="Vaultpane: finds the databases running in Docker and shows what's inside, without sending raw data to AI" src="assets/card-radar-light.svg" width="49%"></picture></a>
  <a href="https://melihyalcinkaya.com/en/projects/public-transportation"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-route-dark.svg"><img alt="Public Transportation Management: card payments over RabbitMQ, an API gateway and live vehicle positions in .NET 8" src="assets/card-route-light.svg" width="49%"></picture></a>
</p>
<p>
  <a href="https://melihyalcinkaya.com/en/projects/traffic-cvd"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-light-dark.svg"><img alt="Traffic CVD: finds traffic lights with YOLO and recolours them for colour-blind drivers" src="assets/card-light-light.svg" width="49%"></picture></a>
  <a href="https://melihyalcinkaya.com/en/projects/vefat-takip"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-clock-dark.svg"><img alt="Vefat Takip: hourly scraper on GitHub Actions with duplicate-free records and email alerts" src="assets/card-clock-light.svg" width="49%"></picture></a>
</p>

### Stack

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stack-dark.svg">
  <img alt="Backend: C#, .NET 8, Python, FastAPI, Flask. Data: PostgreSQL, Redis, Qdrant, pgvector, RabbitMQ. AI: RAG, vLLM, semantic cache, YOLO, OpenCV. Ops: Docker, GitHub Actions, Linux, Next.js" src="assets/stack-light.svg" width="100%">
</picture>

### Contributions

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/eyyupmelihyalcinkaya/eyyupmelihyalcinkaya/output/snake-dark.svg">
  <img alt="A snake eating this year's contribution graph" src="https://raw.githubusercontent.com/eyyupmelihyalcinkaya/eyyupmelihyalcinkaya/output/snake-light.svg" width="100%">
</picture>

<sub>The images in this README are drawn by [scripts/build.py](scripts/build.py) in the style of my portfolio; the snake is redrawn every day by a GitHub Action.</sub>
