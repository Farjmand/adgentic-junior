# Interview Exercise

Let's build a toy replica of Adgentic!

We are going to build a text-only agent system that will research and propose
advertising campaigns for a given prompt (i.e. "create an advertising campaign
for the Italian launch of the new 2026 electric car from Mercedes").

You have complete freedom on the stack: language, framework, how the agents
talk to each other, where prompts live, all of it. Pick whatever you want —
just be ready to talk through why.

The system should have a supervisor agent that will receive the user prompt,
as well as the following agents:

| Agent      | Task                                                            |
| ---------- | --------------------------------------------------------------- |
| Research   | Gather market data and transform it into actionable insights    |
| Compliance | Ensure brand safety and legal certainty across relevant markets |
| Creative   | Turn strategy into storytelling that resonates with audiences   |
| Brand      | Ensure tone and consistency with brand identity and values      |
