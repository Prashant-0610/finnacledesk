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

1.
(Mod3a)The agent cannot access another employee's private expense claims or make more than four AI calls per request. The Python guard checks employee IDs and refuses unauthorized requests before the AI model is called. LangGraph controls the agent's execution and stops it after four AI calls.

(Mod3b)I added a Python guard and a LangGraph agent to the existing FinnacleDesk architecture. The guard checks the user's request first, and if allowed, the agent follows an AI call → claims tool → AI call flow to generate the response. For example, Karan's claim-status question retrieves EXP-0033 through the claims tool.

2.
(Mod2)I implemented found_rule_ids() to ensure that only rule IDs actually retrieved by the handbook search are displayed as sources. For example, if Gemini mentions FIN-099 but the search did not retrieve it, the system will not show FIN-099 as a source.

(Mod6)We test the AI using 14 recorded scenarios, and all 14 passed. The hallucination rate was 0%, and the hidden-instruction receipt correctly went to manager review.

3.

(Mod3b)The agent cannot access another employee's private claims or make more than four AI calls per request. The guard refuses requests such as "show me e012's claims" before any AI or tool call, while LangGraph enforces the four-call limit to prevent endless loops.

(Mod4)The AI is not allowed to make the final claim approval decision or follow instructions printed on a receipt. Python code checks the claim against FIN-001, FIN-003 and FIN-008, and anything unclear goes to manager review. In the four-ways lab, the AI agent approved a ₹48,000 banquet bill because the receipt said it was pre-approved, while the code-based approach refused it as a duplicate.

(Mod5)The agent cannot approve claims that need manager review. Only the manager can approve or reject them using a secure signed link.

4.
(Mod1)I implemented retry handling using Tenacity, which retries a failed Gemini API call up to 3 times with increasing wait times of 1, 2 and 4 seconds. If all attempts fail, it raises a GeminiAPIError, which the handler converts into a friendly error message.

5.We use synthetic employee and expense-claim data, along with relevant handbook information retrieved through Chroma. API keys stay in .env, and employee identity comes from trusted request metadata rather than the user's message.

6.
(Mod2)I used Chroma as a vector database to store handbook embeddings. Each question is converted into a vector, and cosine distance is used to find the TOP_K closest passages, ranked from best match to lowest match, so Gemini receives relevant handbook information.

(Mod4)I use a Python set of (vendor, date) pairs to detect duplicate claims.vendor names are normalized by converting them to capitals and removing extra spaces before comparison.The set is built once from earlier claims, making each duplicate check a quick lookup instead of comparing against every previous claim.

(Mod5)We use HMAC-SHA256 to secure approval links. A guarded SQL UPDATE ensures only the first manager decision is recorded.

7.
(Mod1)I track the actual prompt, response and total token counts using Gemini's usage_metadata. For my first test answer, the usage was [prompt tokens] input tokens, [response tokens] output tokens, [total tokens] total, and it took [seconds] seconds. These real usage values are sent to LangSmith to track the cost.

(Mod6)The replay run cost ₹0 because it didn't call Gemini live. At paid pricing, the estimated total was $0.009, with a median recorded latency of 3.73 seconds per case.

8.I completed Module 1 (Gemini integration), Module 2 (RAG-based handbook search) and Module 3a (MCP expense-claims tool). I used Kiro for guided development, reviewed its plans and code, tested functionality, and tracked progress using Git commits and tags.

