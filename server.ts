import express from "express";
import path from "path";
import dotenv from "dotenv";
import { createServer as createViteServer } from "vite";
import { EmailTriageEnv, ActionSchema } from "./src/env/EmailTriageEnv.ts";

dotenv.config();

const app = express();
const PORT = 3000;
const env = new EmailTriageEnv();

app.use(express.json());

// OpenEnv API Endpoints
app.post("/reset", (req, res) => {
  const taskId = req.body.task_id;
  const observation = env.reset(taskId);
  res.json(observation);
});

app.post("/step", (req, res) => {
  try {
    const action = ActionSchema.parse(req.body.action);
    const result = env.step(action);
    res.json(result);
  } catch (error: any) {
    res.status(400).json({ error: error.message });
  }
});

app.get("/state", (req, res) => {
  res.json(env.getState());
});

app.get("/tasks", (req, res) => {
  const tasks = env.getTasks().map(t => ({
    id: t.id,
    name: t.name,
    difficulty: t.difficulty,
    description: t.description,
    action_schema: {
      category: ['Support', 'Billing', 'Technical', 'Spam', 'Feature Request', 'Multilingual'],
      priority: ['Low', 'Medium', 'High', 'Urgent'],
      sentiment: ['Positive', 'Neutral', 'Negative'],
      action_taken: 'string (optional)',
      response_draft: 'string (optional)'
    }
  }));
  res.json(tasks);
});

app.get("/grader", (req, res) => {
  const state = env.getState();
  res.json({ score: state.total_reward });
});

// Vite middleware for development
async function startServer() {
  if (process.env.NODE_ENV !== "production") {
    const vite = await createViteServer({
      server: { middlewareMode: true },
      appType: "spa",
    });
    app.use(vite.middlewares);
  } else {
    const distPath = path.join(process.cwd(), 'dist');
    app.use(express.static(distPath));
    app.get('*', (req, res) => {
      res.sendFile(path.join(distPath, 'index.html'));
    });
  }

  app.listen(PORT, "0.0.0.0", () => {
    console.log(`Server running on http://localhost:${PORT}`);
  });
}

startServer();
