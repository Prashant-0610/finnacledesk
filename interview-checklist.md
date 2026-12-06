# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.FinnacleDesk is a Finance help desk where the chat page sends messages to a Python handler, which connects to Gemini and MCP tools. It supports handbook search using RAG and employee-specific expense-claim retrieval through the claims tool.

2.FinnacleDesk uses RAG to retrieve the closest Finance handbook passages and provide them to Gemini as context. The found_rule_ids() function ensures that only rule IDs actually retrieved by the search can appear as sources. For example, FIN-099 is not cited if it wasn't found.

3.The agent is not allowed to access another employee's private expense claims or choose whose claims to retrieve. The get_my_expense_claims tool takes no inputs from the AI model and identifies the employee using the trusted asker_id from the request metadata.t his ensures that the tool returns only the claims belonging to the employee who is asking.

4.When the Gemini API call fails, FinnacleDesk tries up to 3 attempts,
waiting 1 second and then 2 seconds between attempts.
If all attempts fail, it raises GeminiAPIError, which the handler
converts into a friendly error message.

5.We use synthetic employee and expense-claim data, along with relevant handbook information retrieved through Chroma. API keys stay in .env, and employee identity comes from trusted request metadata rather than the user's message.

6.FinnacleDesk uses a Chroma vector database to store handbook rule embeddings. It uses cosine distance to find the most similar passages to an employee's question, converts distance into a similarity score, and returns the closest rules first.

7.The cost depends on the input and output tokens used.
My first test used 44 input tokens and 37 output tokens,
and took 1.47 seconds. The actual token usage is obtained
from Gemini's usage_metadata and the cost is tracked in LangSmith.

8.I completed Module 1 (Gemini integration), Module 2 (RAG-based handbook search) and Module 3a (MCP expense-claims tool). I used Kiro for guided development, reviewed its plans and code, tested functionality, and tracked progress using Git commits and tags.

