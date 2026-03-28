# OpenEnv: Email Triage Simulator

A real-world task environment for AI agents to learn email triage, prioritization, and automated response handling following the OpenEnv specification.

## Environment Description

This environment simulates the daily task of a Customer Support agent or an automated triage system. An agent receives an incoming email and must perform three key actions:
1.  **Categorization**: Assign the email to a specific department (Support, Billing, Technical, etc.).
2.  **Prioritization**: Determine the urgency of the request (Low to Urgent).
3.  **Action/Response**: Draft a response or specify an internal action (e.g., "Refund processed").

## Action Space

The action space is a typed object with the following fields:
- `category`: `enum(['Support', 'Billing', 'Technical', 'Spam', 'Feature Request'])`
- `priority`: `enum(['Low', 'Medium', 'High', 'Urgent'])`
- `action_taken`: `string` (optional)
- `response_draft`: `string` (optional)

## Observation Space

The observation space provides the agent with the following context:
- `email_id`: Unique identifier for the email.
- `sender`: Email address of the sender.
- `subject`: Subject line of the email.
- `body`: Full content of the email.
- `timestamp`: Time the email was received.
- `history`: List of previous actions taken in the current episode.

## Tasks & Difficulty

1.  **Simple Support Request (Easy)**: A basic "forgot password" email. Requires correct category and medium priority.
2.  **Billing Dispute (Medium)**: A double-charge complaint. Requires billing category, high priority, and a mention of "refund" in the action.
3.  **Critical Technical Bug (Hard)**: A system-wide crash report. Requires technical category, urgent priority, and "escalation" in the action.

## Setup & Usage

### Local Development
1.  Install dependencies: `npm install`
2.  Start the environment: `npm run dev`
3.  Access the dashboard at `http://localhost:3000`

### OpenEnv API
- `POST /reset`: Reset the environment to a specific task.
- `POST /step`: Submit an action and receive the next observation and reward.
- `GET /state`: Get the current internal state of the environment.
- `GET /tasks`: List all available tasks and their action schemas.
- `GET /baseline`: Run the built-in inference script to get baseline scores.

## Baseline Scores

The baseline agent (using Gemini 3 Flash) typically achieves the following scores:
- **Easy**: 1.0/1.0
- **Medium**: 0.8/1.0
- **Hard**: 0.7/1.0
