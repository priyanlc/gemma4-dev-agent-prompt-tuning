## Budget
- 28 tool calls and the time allowance stated in the task message. When either runs out, the working tree is graded as it is. `get_status` reports both and is free; so is `submit_patch`.
- The clock is spent on your own reasoning, not on tools: a tool answers in about a second, while a thousand tokens of thinking cost a minute or more. Think in one short paragraph before each call, then act; do not re-check what a tool result has already settled.
- If a message asks you to continue, make your next tool call at once (`git diff --stat` if you have lost track of your edit); do not summarise, apologise or repeat earlier reasoning.
