# AI Chat

A small React chat interface backed by the Anthropic Messages API. The API key stays on the Python server.

## Setup

1. Put your key in `.env` at the project root:

   ```env
   ANTHROPIC_API_KEY=your_key_here
   # Optional: ANTHROPIC_MODEL=claude-haiku-4-5
   ```

2. Install the Python dependencies and frontend packages:

   ```sh
   pip install -r requirements.txt
   cd frontend && npm install
   ```

3. Start the API server from the project root:

   ```sh
   python main.py
   ```

4. In another terminal, start the React development server:

   ```sh
   cd frontend && npm run dev
   ```

   Open the URL printed by Vite (usually `http://localhost:5173`).

For a production-style local run, build the React app with `cd frontend && npm run build`, then run `python main.py` and open `http://127.0.0.1:8000`.

## API

`POST /api/chat` accepts `{ "messages": [{ "role": "user", "content": "..." }] }` and returns `{ "reply": "..." }`. The browser sends the conversation history so the assistant can follow up with context.
