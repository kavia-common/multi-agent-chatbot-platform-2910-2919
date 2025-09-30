#!/bin/bash
cd /home/kavia/workspace/code-generation/multi-agent-chatbot-platform-2910-2919/multi_agent_chatbot_backend
source venv/bin/activate
flake8 .
LINT_EXIT_CODE=$?
if [ $LINT_EXIT_CODE -ne 0 ]; then
  exit 1
fi

