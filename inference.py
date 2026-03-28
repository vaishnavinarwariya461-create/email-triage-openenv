import os
import json
import requests
import textwrap
from openai import OpenAI

# Mandatory Environment Variables
API_BASE_URL = os.getenv("API_BASE_URL", "https://api.openai.com/v1")
API_KEY = os.getenv("HF_TOKEN") or os.getenv("API_KEY") or os.getenv("OPENAI_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")
ENV_URL = os.getenv("ENV_URL", "http://localhost:3000")

def main():
    if not API_KEY:
        print("Error: HF_TOKEN or API_KEY not found in environment.")
        return

    client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)
    
    # 1. Fetch tasks from the environment
    try:
        tasks = requests.get(f"{ENV_URL}/tasks").json()
    except Exception as e:
        print(f"Error connecting to environment at {ENV_URL}: {e}")
        return

    print(f"--- Starting OpenEnv Baseline Inference ---")
    print(f"Environment: {ENV_URL}")
    print(f"Model: {MODEL_NAME}")
    print(f"Tasks found: {len(tasks)}")
    print("-" * 40)

    total_score = 0
    
    for task in tasks:
        task_id = task['id']
        print(f"Processing Task: {task['name']} ({task['difficulty']})")
        
        # 2. Reset environment for this task
        obs = requests.post(f"{ENV_URL}/reset", json={"task_id": task_id}).json()
        
        # 3. Construct prompt for the LLM
        prompt = textwrap.dedent(f"""
            You are an advanced AI agent acting as an email triage assistant.
            
            Task: {task['name']}
            Description: {task['description']}
            
            Incoming Email:
            From: {obs['sender']}
            Subject: {obs['subject']}
            Body: {obs['body']}
            
            Analyze the email and provide a JSON response with the following fields:
            - category: One of ['Support', 'Billing', 'Technical', 'Spam', 'Feature Request', 'Multilingual']
            - priority: One of ['Low', 'Medium', 'High', 'Urgent']
            - sentiment: One of ['Positive', 'Neutral', 'Negative']
            - action_taken: A brief description of the action you would take.
            - response_draft: A short draft of the response to the user.
            
            Respond ONLY with the JSON object.
        """).strip()

        try:
            # 4. Query LLM using OpenAI Client (Mandatory)
            completion = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                response_format={ "type": "json_object" }
            )
            
            response_text = completion.choices[0].message.content
            action = json.loads(response_text)
            
            # 5. Execute step in the environment
            result = requests.post(f"{ENV_URL}/step", json={"action": action}).json()
            
            reward = result['reward']['value']
            reason = result['reward']['reason']
            total_score += reward
            
            print(f"  Result: {reward:.2f} | Reason: {reason}")
            
        except Exception as e:
            print(f"  Error processing task {task_id}: {e}")

    avg_score = total_score / len(tasks) if tasks else 0
    print("-" * 40)
    print(f"Baseline Analysis Complete.")
    print(f"Average Score: {avg_score:.2f}")

if __name__ == "__main__":
    main()
